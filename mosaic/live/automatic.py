"""Open just one permitted member of a verified listing and examine its sample."""

import csv
from datetime import date, datetime
import math
import re
from urllib.parse import quote

import httpx

from .catalog import (bundle_part, dataset, detected_kind, file_listing, gallery_part, json_kind, listed_file,
                      live_preview, parquet_selection, record, stopped, zip_selection)
from .compressed import gzip_prefix, read_zip
from .eligibility import check_records, words
from .jsonl import jsonl_range, parse_jsonl
from .kaggle import api_root, csv_prefix, parse_csv
from .linked_images import attach_pictures, image_gallery
from .plain_text import parse_lines
from .transport import range_size, transfer, wrapped_file

decimal: re.Pattern[str] = re.compile(r"[+-]?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?")
identifier: re.Pattern[str] = re.compile(r"\b(?:id|identifier|code|sku|barcode|index)\b", re.I)


def value_kind(value: str, kind: json_kind | None) -> detected_kind:
    if kind in ("boolean", "array", "object"):
        return kind
    if kind is None and value.casefold() in ("true", "false"):
        return "boolean"
    if kind != "string" and len(value) <= 64 and decimal.fullmatch(value):
        number: float = float(value)
        if math.isfinite(number) and abs(number) <= 2**53 - 1:
            return "number" if "." in value or "e" in value.lower() else "integer"
    if re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}(?:$|[T ])", value):
        try:
            if len(value) == 10:
                date.fromisoformat(value)
                return "date"
            datetime.fromisoformat(value)
            return "timestamp"
        except ValueError:
            pass  # The original value remains visible as text.
    return "text"


def infer_fields(rows: list[record]) -> dict[str, detected_kind]:
    observations: dict[str, set[detected_kind]] = {}
    row: record
    for row in rows:
        key: str
        value: str | None
        for key, value in row.cells.items():
            kinds: set[detected_kind] = observations.setdefault(key, set())
            if value is not None and value != "":
                kinds.add(value_kind(value, row.value_types[key] if row.value_types else None))
    if not observations:
        raise stopped("This sample has no fields to display.")
    result: dict[str, detected_kind] = {}
    for key, kinds in observations.items():
        if not kinds:
            result[key] = "empty"
        elif kinds <= {"integer", "number"}:
            result[key] = ("text" if identifier.search(words(key)) else
                           "number" if "number" in kinds else "integer")
        else:
            result[key] = next(iter(kinds)) if len(kinds) == 1 else "mixed"
    return result


def read_member(item: dataset, result: live_preview, file: listed_file, traffic: transfer,
                kaggle_id: int | None, selection: parquet_selection | None,
                member: zip_selection | None) -> None:
    result.part = file.name
    result.file_bytes = file.size
    path: str
    if item.provider == "Hugging Face":
        path = f"{item.address}/resolve/{result.revision}/{quote(file.name)}"
    else:
        if not kaggle_id:
            raise stopped("The Kaggle dataset ID could not be verified.")
        suffix: str = "" if file.name == bundle_part else "/" + quote(file.name, safe="")
        path = f"{api_root}download/{item.slug}{suffix}?datasetVersionNumber={result.revision}"
    if file.format == "parquet":
        from .parquet import read_parquet

        result.kind = "parquet"
        read_parquet(result, traffic, path, selection, kaggle_id=kaggle_id)
        check_records(result.rows)
        return

    prefix: bytes | None
    if file.format == "zip":
        prefix = read_zip(result, traffic, path, kaggle_id, wrapped=False, member=member)
    else:
        limit: int = jsonl_range if file.format == "jsonl" else range_size
        try:
            prefix = traffic.fetch(path, min(limit, file.size // 2), range_total=file.size,
                                   revision=None if kaggle_id else result.revision, kaggle_id=kaggle_id)
        except wrapped_file:
            if file.format == "gzip":
                raise stopped("A ZIP containing GZIP is a nested archive and cannot be previewed.")
            prefix = read_zip(result, traffic, path, kaggle_id, wrapped=True)
        else:
            result.sample_bytes = len(prefix)
            if file.format == "gzip":
                prefix = gzip_prefix(result, prefix)
    if prefix is None:
        return
    kind: str = result.compression.format if result.compression else file.format or ""
    if kind == "txt":
        result.kind = "plain_text"
        result.text_field = "text"
        result.rows = parse_lines(prefix)
        result.notice = "Plain text · Each complete line counts once, including blank lines."
    elif kind == "jsonl":
        result.kind = "jsonl"
        result.rows = parse_jsonl(prefix)
    else:
        # A range can end mid-character or inside a quoted multiline field.
        text: str = csv_prefix(prefix)
        result.kind = "table"
        delimiter: str = {"tsv": "\t", "dat": "|"}.get(kind, ",")
        result.rows = parse_csv(text, False, delimiter=delimiter, automatic=True)
    check_records(result.rows)
    if kind != "txt":
        result.detected_fields = infer_fields(result.rows)
        result.notice = (f"{kind.upper()} · Types and charts use up to 100 complete records "
                         "from the start of this file. Open a row to see all fields.")
    if result.compression:
        result.notice = f"Partial {result.compression.method.upper()} · {result.compression.member} · {result.notice}"


def preview_member(item: dataset, overview: live_preview, traffic: transfer, kaggle_id: int | None,
                   requested: str | None, selection: parquet_selection | None,
                   inventory: dict[str, listed_file], member: zip_selection | None = None) -> live_preview:
    listing: file_listing | None = overview.listing
    if listing is None:
        raise stopped("No verified file list is available.")
    eligible: dict[str, listed_file] = {
        file.name: file for file in listing.files
        if listing.terms and file.format and file.format != "image" and not file.reason
    }
    if requested is None:
        if selection:
            raise stopped("Choose a listed Parquet file before selecting columns.")
        if not eligible and not listing.gallery:
            return overview
        if listing.partial or len(eligible) > 1:
            overview.notice = "Choose a file to preview. MOSAIC will check its storage and read a limited sample."
            return overview
        requested = next(iter(eligible), gallery_part)
    if requested == bundle_part and listing.bundle and item.provider == "Kaggle":
        eligible = {bundle_part: listed_file(name=bundle_part, format="zip", size=0)}
    if member and (requested not in eligible or eligible[requested].format != "zip"):
        raise stopped("Choose a verified ZIP file to preview its contents.")
    if requested == gallery_part and listing.terms and listing.gallery and not selection:
        gallery: live_preview = overview.model_copy(update={"rows": []})
        image_gallery(item, gallery, inventory, kaggle_id, traffic)
        return gallery
    file: listed_file | None = eligible.get(requested)
    if not file:
        if not any(entry.name == requested for entry in listing.files):
            raise stopped("Choose a file from this edition’s public list.")
        listing.attempted_part = requested
        return overview
    if selection and file.format != "parquet":
        raise stopped("Column selection requires a Parquet file.")

    # Keep the overview intact until the entire sample has passed display checks.
    candidate: live_preview = overview.model_copy(update={"parts": list(eligible)})
    before: int = traffic.total
    try:
        read_member(item, candidate, file, traffic, kaggle_id, selection, member)
        if not candidate.archive and candidate.kind in ("table", "jsonl", "parquet"):
            attach_pictures(item, candidate, inventory, kaggle_id, traffic)
        return candidate
    except stopped as exc:
        overview.notice = str(exc)
    except (httpx.HTTPError, httpx.InvalidURL):
        overview.notice = "The provider connection failed while checking the file. Try again."
    except (csv.Error, ValueError, RecursionError):
        overview.notice = "The sample could not be decoded safely. Check the file encoding and format."
    if member:
        if (not candidate.archive or member.directory_id != candidate.archive.directory_id
                or not any(m.name == member.name and m.format and not m.reason for m in candidate.archive.members)):
            raise stopped(overview.notice or "Reopen this archive to refresh the file list.")
        candidate.archive.attempted_member = member.name
        candidate.archive.attempted_bytes = traffic.total - before - candidate.archive.index_bytes
        # A failed sample must not expose any decoded rows or inferred fields.
        return overview.model_copy(update={
            "kind": "archive", "archive": candidate.archive, "part": file.name, "parts": list(eligible),
            "archive_bytes": candidate.archive_bytes, "file_bytes": candidate.file_bytes,
        })
    listing.attempted_part = file.name
    listing.attempted_bytes = traffic.total - before
    return overview
