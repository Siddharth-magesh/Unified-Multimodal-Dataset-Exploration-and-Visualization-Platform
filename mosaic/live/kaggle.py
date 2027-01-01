"""Read reviewed ranges of Kaggle CSV archives, text, JSONL, Parquet columns and prompt indexes."""

import csv
from io import StringIO
import re
from urllib.parse import quote

import httpx
from PIL import Image

from .catalog import choose, dataset, live_preview, new_result, parquet_selection, record, stopped
from .compressed import read_zip
from .images import labels, prompt_preview, thumbnail
from .jsonl import jsonl_range, set_jsonl_sample
from .plain_text import set_plain_sample
from .transport import range_size, transfer

prompt_range: int = 512
jsonl_storage: str = "/kagglesdsdata/datasets/11287718/18225461/"
prompt_storage: str = "/kagglesdsdata/datasets/2896761/5090396/"
api_root: str = "https://www.kaggle.com/api/v1/datasets/"


def csv_prefix(data: bytes) -> str:
    end: int = data.rfind(b"\n")
    if end < 0:
        raise stopped("No complete delimited lines fit inside the preview.")
    return data[:end + 1].decode("utf-8-sig")


def parse_csv(data: str, fashion: bool, *, delimiter: str = ",", automatic: bool = False) -> list[record]:
    reader = csv.reader(StringIO(data, newline=""), delimiter=delimiter, strict=True)
    fields: list[str] = next(reader, [])
    if not fields or len(fields) > 800 or len(set(fields)) != len(fields):
        raise stopped("Unsupported or duplicate column names.")
    if automatic and not 2 <= len(fields) <= 128:
        raise stopped("Expected a header with 2 to 128 columns. Check the file delimiter.")
    if automatic and fields[0] == "":
        # Some CSV writers include an unnamed first column. Preserve its values.
        if "Unnamed column 1" in fields:
            raise stopped("The empty heading would duplicate another column name.")
        fields[0] = "Unnamed column 1"
    if fashion and fields != ["label"] + [f"pixel{i}" for i in range(1, 785)]:
        raise stopped("The Fashion-MNIST pixel layout has changed.")
    rows: list[record] = []
    while len(rows) < 100:
        try:
            values: list[str] | None = next(reader, None)
        except csv.Error as exc:
            if rows and str(exc) == "unexpected end of data":
                break  # A quoted multiline record crosses the end of the range.
            raise stopped("The delimited file format could not be verified.") from exc
        if values is None:
            break
        if len(values) != len(fields):
            raise stopped("The selected file has an inconsistent number of fields.")
        index: int = len(rows)
        if fashion:
            label: int = int(values[0])
            if not 0 <= label < len(labels):
                raise stopped("Unexpected Fashion-MNIST label.")
            rows.append(record(
                index=index, cells={"label": values[0], "class": labels[label]},
                thumbnail=thumbnail(bytes(map(int, values[1:]))) if index < 12 else None,
                image_note=None if index < 12 else "Not loaded · thumbnail limit",
            ))
        else:
            rows.append(record(index=index, cells=dict(zip(fields, values, strict=True))))
    if not rows:
        raise stopped("No complete records were available inside the preview range.")
    return rows


def read_prompts(result: live_preview, listing: dict[str, int], base: str,
                 version: str, traffic: transfer) -> None:
    if result.file_bytes != 947:
        raise stopped("The reviewed prompt index changed.")
    before: int = traffic.total
    raw: bytes = traffic.fetch(
        f"{base}prompts.csv{version}", prompt_range,
        storage_path=prompt_storage + "prompts.csv", range_total=result.file_bytes,
    )
    end: int = raw.rfind(b"\n")
    if end < 0:
        raise stopped("No complete lines were available in the prompt index.")
    rows: list[record] = parse_csv(raw[:end + 1].decode("utf-8-sig"), False)
    row: record
    for row in rows:
        if set(row.cells) != {"imgId", "prompt"}:
            raise stopped("The prompt index format changed.")
        image_id: str = row.cells["imgId"] or ""
        filename: str = f"images/{image_id}.png"
        size: int = listing.get(filename, 0)
        if row.index >= 12:
            row.image_note = "Not loaded · thumbnail limit"
        elif (not re.fullmatch(r"[0-9]{6}", image_id) or not 0 < size <= 600 * 1024
              or sum(name.startswith(f"images/{image_id}.") for name in listing) != 1):
            row.image_note = "Picture unavailable · no unique, supported image"
        elif traffic.remaining() < 1:
            row.image_note = "Not loaded · time limit"
        else:
            try:
                body: bytes = traffic.fetch(
                    f"{base}{quote(filename, safe='')}{version}", size,
                    storage_path=prompt_storage + filename,
                )
                row.thumbnail, row.width, row.height = prompt_preview(body)
            except (stopped, httpx.HTTPError, OSError, ValueError, Image.DecompressionBombError):
                row.image_note = "Picture unavailable"
    result.rows = rows
    result.sample_bytes = traffic.total - before
    result.notice = ("These are generation prompts. Each picture is linked by its image ID. "
                     "MOSAIC read the first 512 bytes of the index and individual image files.")


def read_kaggle(item: dataset, part: str | None, traffic: transfer,
                selection: parquet_selection | None = None) -> live_preview:
    result: live_preview = new_result(item)
    meta = traffic.metadata(f"{api_root}view/{item.slug}")
    if (meta.get("isPrivate") is not False or meta.get("ref") != item.slug
            or str(meta.get("currentVersionNumber")) != item.version
            or meta.get("licenseName") != item.license):
        raise stopped("Kaggle access, version or license changed. This dataset needs review.")
    if item.kind == "fashion" and "The MIT License (MIT)" not in meta.get("description", ""):
        raise stopped("The image license could not be verified.")
    result.dataset_bytes = int(meta["totalBytes"])
    version: str = f"?datasetVersionNumber={item.version}"
    listing = traffic.metadata(f"{api_root}list/{item.slug}{version}")
    files: dict[str, int] = {file["name"]: int(file["totalBytes"])
                             for file in listing["datasetFiles"]}
    result.parts = [file for file in item.files if file in files]
    if not result.parts:
        raise stopped("No reviewed files were found in this version.")
    if not choose(result, part) or not result.part:
        return result
    result.file_bytes = files[result.part]
    if item.kind == "paired":
        if (meta.get("id") != 2896761 or listing.get("nextPageToken")
                or len(files) != len(listing["datasetFiles"])):
            raise stopped("The image list could not be verified.")
        read_prompts(result, files, f"{api_root}download/{item.slug}/", version, traffic)
        return result
    if result.file_bytes <= range_size:
        raise stopped("This file is smaller than the preview range. Full downloads are disabled.")
    filename: str = quote(result.part, safe="")
    path: str = f"{api_root}download/{item.slug}/{filename}{version}"
    if item.kind == "parquet":
        from .parquet import read_parquet

        if (meta.get("id") != 11280656 or len(files) != len(listing["datasetFiles"])
                or result.parts != list(item.files)):
            raise stopped("The reviewed Parquet listing changed.")
        storage: str = "/kagglesdsdata/datasets/11280656/18285581/" + result.part
        read_parquet(result, traffic, path, selection, storage_path=storage)
        return result
    if item.kind == "plain_text":
        if meta.get("id") != 4706096 or len(files) != len(listing["datasetFiles"]):
            raise stopped("The reviewed plain-text listing changed.")
        destination: str = "/kagglesdsdata/datasets/4706096/22024569/" + result.part
        data: bytes = traffic.fetch(path, range_size, storage_path=destination, range_total=result.file_bytes)
        set_plain_sample(result, data)
        return result
    if item.kind == "jsonl":
        if meta.get("id") != 11287718 or len(files) != len(listing["datasetFiles"]):
            raise stopped("The reviewed JSONL listing changed.")
        prefix: bytes = traffic.fetch(path, jsonl_range, storage_path=jsonl_storage + result.part,
                                      range_total=result.file_bytes)
        set_jsonl_sample(result, prefix)
        return result
    dataset_id: int = meta["id"]
    if type(dataset_id) is not int or not 0 < dataset_id < 2**53:
        raise stopped("The Kaggle dataset ID could not be verified.")
    archive_prefix: bytes | None = read_zip(result, traffic, path, dataset_id, wrapped=True)
    if archive_prefix is None:
        raise stopped("Kaggle did not confirm the selected CSV file.")
    result.rows = parse_csv(csv_prefix(archive_prefix), item.kind == "fashion")
    result.notice = "First complete CSV records from a partial ZIP. The full archive was not validated."
    return result
