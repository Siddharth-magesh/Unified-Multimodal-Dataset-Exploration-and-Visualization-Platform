"""Bound the whole operation, including slow DNS, parser work and worker startup."""

import json
from pathlib import Path
import subprocess
import sys
from threading import BoundedSemaphore, Lock
from uuid import UUID
from time import monotonic

from .catalog import (bundle_part, compression_details, dataset, file_listing, gallery_part, listed_file,
                      live_preview, parquet_selection, record, resolve_source, stopped, zip_listing, zip_member, zip_selection)
from .eligibility import image_paths

reader_slot: BoundedSemaphore = BoundedSemaphore(1)


active: dict[UUID, subprocess.Popen[bytes]] = {}
guard: Lock = Lock()


def cancel_preview(request_id: UUID) -> None:
    with guard:
        worker: subprocess.Popen[bytes] | None = active.get(request_id)
        if worker is not None and worker.poll() is None:
            worker.kill()


def valid_pictures(result: live_preview) -> bool:
    if not result.images:
        return all(not (row.thumbnail or row.image_path or row.width or row.height or row.image_note)
                   for row in result.rows)
    if (result.images.read_bytes > result.read_bytes or result.kind not in ("table", "parquet", "jsonl")
            or not any(result.images.field in row.cells for row in result.rows)):
        return False
    position: int
    row: record
    for position, row in enumerate(result.rows):
        if row.image_path and row.image_path not in image_paths(row.cells.get(result.images.field) or "", result.part or ""):
            return False
        if row.thumbnail:
            if (position >= 12 or not result.images.read_bytes or row.image_note or not row.image_path
                    or not row.cells.get(result.images.field) or not row.width or not row.height
                    or row.width < 1 or row.height < 1 or row.width * row.height > 1_048_576):
                return False
        elif row.width or row.height or not row.image_note:
            return False
    return True


def valid_archive(result: live_preview, file: listed_file, member: zip_selection | None) -> bool:
    archive: zip_listing | None = result.archive
    if (not archive or file.format != "zip" or not file.size or file.size != result.archive_bytes
            or result.file_bytes != file.size or result.images or result.parquet or result.publisher_total is not None
            or len({m.name.casefold() for m in archive.members}) != len(archive.members)
            or not archive.index_bytes <= result.read_bytes or archive.index_bytes >= file.size):
        return False
    selected: zip_member | None = None
    if member:
        selected = next((m for m in archive.members if m.name == member.name), None)
        if not selected or not selected.format or selected.reason or archive.directory_id != member.directory_id:
            return False
    if result.kind == "archive":
        checked: int = archive.index_bytes + archive.attempted_bytes
        return (not result.rows and not result.compression and not result.sample_bytes and not result.detected_fields
                and not result.text_field and checked <= result.read_bytes and checked < file.size
                and (archive.attempted_member == selected.name if selected else
                     not archive.attempted_member and not archive.attempted_bytes))
    info: compression_details | None = result.compression
    return bool(selected and not archive.attempted_member and not archive.attempted_bytes
                and info and info.member == selected.name and info.format == selected.format
                and info.method == "zip" and info.index_bytes > archive.index_bytes
                and info.expanded_bytes <= selected.size // 2 and result.sample_bytes <= selected.packed_bytes // 2)


def valid_listing_result(result: live_preview, part: str | None, parquet: parquet_selection | None,
                         member: zip_selection | None = None) -> bool:
    listing: file_listing | None = result.listing
    if not listing or not result.revision or not valid_pictures(result):
        return False
    pictures: list[listed_file] = [f for f in listing.files if f.format == "image" and not f.reason]
    if listing.gallery != bool(pictures) or (listing.gallery and not listing.terms):
        return False
    if result.kind == "listing":
        return (not member and not result.archive and not result.images and not result.compression and not result.archive_bytes and not result.rows
                and not result.sample_bytes and not result.parquet and not result.part
                and not result.parts and not result.file_bytes and listing.attempted_bytes <= result.read_bytes
                and (part is None or listing.attempted_part == part))
    eligible: list[str] = [f.name for f in listing.files if f.format and f.format != "image" and not f.reason]
    if member and (not part or not result.archive or parquet):
        return False
    if part == bundle_part:
        if result.provider != "Kaggle" or not listing.bundle or listing.partial or not result.archive:
            return False
        eligible = [bundle_part]
    if result.images and result.images.mode == "files" and not result.archive:
        return (listing.gallery and not listing.attempted_part and not listing.attempted_bytes
                and (part == gallery_part or (not part and not eligible and not listing.partial))
                and result.kind == "table" and result.part == gallery_part and result.parts == [gallery_part]
                and result.images.field == "File" and not result.sample_bytes and not result.file_bytes
                and not result.archive_bytes and not result.parquet and not result.compression and not parquet
                and len(result.rows) == len(pictures)
                and all(row.index == i and row.image_path == row.cells.get("File") == pictures[i].name
                        and row.cells.get("Bytes") == str(pictures[i].size) for i, row in enumerate(result.rows)))
    available: int = result.read_bytes - (result.images.read_bytes if result.images else 0)
    if (not listing.terms or listing.attempted_part or listing.attempted_bytes
            or (not result.rows and result.kind != "archive") or result.parts != eligible
            or not result.part or result.part not in eligible or (part and part != result.part)
            or (part is None and (listing.partial or len(eligible) != 1))):
        return False
    file: listed_file = (listed_file(name=bundle_part, format="zip", size=result.file_bytes or 0)
                         if part == bundle_part else next(f for f in listing.files if f.name == result.part))
    if result.archive:
        if parquet or not valid_archive(result, file, member):
            return False
        if result.kind == "archive":
            return True
    kinds: dict[str, str] = {"txt": "plain_text", "jsonl": "jsonl", "parquet": "parquet",
                             "csv": "table", "tsv": "table", "dat": "table"}
    info: compression_details | None = result.compression
    if info:
        direct: bool = file.format in ("zip", "gzip")
        if direct:
            if info.method != file.format or result.archive_bytes != file.size:
                return False
        elif (result.provider != "Kaggle" or info.method != "zip" or info.member != file.name
              or info.format != file.format or info.expanded_bytes >= file.size):
            return False
        file_read: int = result.sample_bytes + info.index_bytes
        return (result.kind == kinds[info.format] and result.file_bytes == file.size
                and not result.parquet and not parquet and bool(result.archive_bytes)
                and 0 < result.sample_bytes <= 65536 and file_read <= available
                and file_read < (result.archive_bytes or 0)
                and info.expanded_bytes <= (262144 if info.format == "jsonl" else 65536))
    file_read = result.sample_bytes + (result.parquet.index_bytes if result.parquet else 0)
    return (not result.archive_bytes and result.kind == kinds.get(file.format or "") and result.file_bytes == file.size
            and 0 < result.sample_bytes <= file_read <= available and file_read < file.size
            and (not parquet or bool(result.parquet and result.parquet.selection == parquet)))


def load_preview(address: str, part: str | None, request_id: UUID | None = None,
                 *, parquet: parquet_selection | None = None, member: zip_selection | None = None) -> live_preview:
    item: dataset | None = resolve_source(address)
    if item is None:
        raise stopped("The requested dataset or edition is unsupported.")
    if item.kind == "listing" and part is not None and not item.version:
        raise stopped("Choose a file from a verified dataset edition.")
    if member and (item.kind != "listing" or not item.version or not part or parquet):
        raise stopped("Choose an archive from a verified dataset edition.")
    if parquet and item.kind != "parquet" and not (item.kind == "listing" and part):
        raise stopped("Column selection requires a Parquet file.")
    if not reader_slot.acquire(blocking=False):
        raise stopped("Another preview is loading. Try again shortly.", retryable=True)
    start: float = monotonic()
    try:
        with subprocess.Popen(
            [sys.executable, "-B", "-m", "mosaic.live.worker"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            cwd=Path(__file__).resolve().parents[2],
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        ) as process:
            if request_id is not None:
                with guard:
                    active[request_id] = process
            try:
                output: bytes
                output, _ = process.communicate(
                    json.dumps([address, part, parquet.model_dump() if parquet else None,
                                member.model_dump() if member else None]).encode("utf-8"), timeout=9.6,
                )
            except subprocess.TimeoutExpired:
                process.kill()
                process.communicate()
                raise
            finally:
                if request_id is not None:
                    with guard:
                        active.pop(request_id, None)
        payload: dict[str, object] = json.loads(output)
        if "detail" in payload:
            raise stopped(str(payload["detail"]), retryable=bool(payload["retryable"]))
        result: live_preview = live_preview.model_validate(payload)
        if (result.source_url != item.address or result.provider != item.provider
                or (item.version and result.revision != item.version)
                or (item.kind == "listing" and not valid_listing_result(result, part, parquet, member))
                or (item.kind != "listing" and (result.kind != item.kind or result.listing or result.images or result.archive
                    or (part is not None and result.part != part)
                    or (parquet and (not result.parquet or result.parquet.selection != parquet))))):
            raise stopped("The preview did not match the requested edition or selection.")
        result.elapsed_ms = round((monotonic() - start) * 1000)
        return result
    except subprocess.TimeoutExpired as exc:
        raise stopped("The preview reached the time limit.", retryable=True) from exc
    except (OSError, ValueError) as exc:
        raise stopped("The preview reader stopped before it could verify the result.", retryable=True) from exc
    finally:
        reader_slot.release()
