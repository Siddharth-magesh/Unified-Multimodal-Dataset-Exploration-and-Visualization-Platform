"""Resolve explicit image fields against this edition's verified file inventory."""

from dataclasses import dataclass
from struct import error as binary_error
from urllib.parse import quote

import httpx
from PIL import Image

from .catalog import dataset, gallery_part, image_details, listed_file, live_preview, record, stopped
from .eligibility import caption_fields, image_fields, image_formats, image_paths, words
from .images import image_rejected, listed_thumbnail
from .kaggle import api_root
from .transport import max_bytes, transfer

thumbnail_limit: int = 12


@dataclass(frozen=True)
class picture:
    thumbnail: str
    width: int
    height: int


def image_column(result: live_preview) -> image_details | None:
    columns: dict[str, str] = {key: words(key).strip().lower() for row in result.rows for key in row.cells}
    matches: list[str] = []
    key: str
    label: str
    for key, label in columns.items():
        if label not in image_fields:
            continue
        if any((row.cells.get(key) or "").rpartition(".")[2].lower() in image_formats
               and "." in (row.cells.get(key) or "") for row in result.rows):
            matches.append(key)
    if len(matches) > 1:
        result.notice = f"{result.notice or ''} Several fields name images. No picture was chosen."
    if len(matches) != 1:
        return None
    caption: str | None = next((key for field in caption_fields for key in columns if columns[key] == field), None)
    return image_details(mode="linked", field=matches[0], caption_field=caption)


def resolve_picture(reference: str, part: str, files: dict[str, listed_file]) -> listed_file | None:
    names: set[str] = image_paths(reference, part)
    matches: list[listed_file] = [files[name] for name in names if name in files]
    if len(matches) != 1 or matches[0].format != "image" or matches[0].reason:
        return None
    return matches[0]


def fetch_picture(item: dataset, revision: str, file: listed_file, kaggle_id: int | None,
                  traffic: transfer) -> picture:
    path: str
    if item.provider == "Hugging Face":
        path = f"{item.address}/resolve/{revision}/{quote(file.name)}"
    else:
        if not kaggle_id:
            raise stopped("No verified dataset ID.")
        path = f"{api_root}download/{item.slug}/{quote(file.name, safe='')}?datasetVersionNumber={revision}"
    body: bytes = traffic.fetch(path, file.size, listed_image=True, kaggle_id=kaggle_id,
                                revision=None if kaggle_id else revision)
    return picture(*listed_thumbnail(body, file.name))


def attach_pictures(item: dataset, result: live_preview, files: dict[str, listed_file],
                    kaggle_id: int | None, traffic: transfer) -> None:
    if not result.listing or not result.listing.terms or not result.part:
        return
    details: image_details | None = result.images or image_column(result)
    if not details:
        return
    result.images = details
    start: int = traffic.total
    cache: dict[str, picture | str] = {}
    image_count: int = sum(file.format == "image" for file in files.values())
    keep_one: bool = details.mode == "files" and not any(
        file.format not in (None, "image") and not file.reason for file in files.values()
    )
    position: int
    row: record
    for position, row in enumerate(result.rows):
        reference: str | None = row.cells.get(details.field)
        if not reference:
            row.image_note = "No image reference"
            continue
        file: listed_file | None = resolve_picture(reference, result.part, files)
        if file and result.listing.partial and item.provider == "Kaggle" and len(image_paths(reference, result.part)) > 1:
            # A later page could contain the other interpretation of a relative path.
            row.image_note = "Picture unavailable · ambiguous path"
            continue
        if not file:
            row.image_note = "Picture unavailable · no verified file"
            continue
        row.image_path = file.name
        if position >= thumbnail_limit:
            row.image_note = "Not loaded · thumbnail limit"
            continue
        if file.name not in cache:
            # Leave at least one original file unread in an image-only collection.
            if keep_one and len(cache) + 1 >= image_count:
                row.image_note = "Not loaded · partial preview"
                continue
            if traffic.remaining() < 1.25 or file.size > max_bytes - traffic.total:
                row.image_note = "Not loaded · preview limit"
                continue
            try:
                cache[file.name] = fetch_picture(item, result.revision, file, kaggle_id, traffic)
            except image_rejected as exc:
                cache[file.name] = str(exc)
            except (stopped, httpx.HTTPError, httpx.InvalidURL):
                if traffic.total > max_bytes:
                    raise stopped("The response exceeded the preview byte limit.")
                cache[file.name] = "Picture unavailable · file not confirmed"
            except (OSError, ValueError, SyntaxError, OverflowError, binary_error, Image.DecompressionBombError):
                cache[file.name] = "Picture unavailable · invalid image"
        loaded: picture | str = cache[file.name]
        if isinstance(loaded, str):
            row.image_note = loaded
            continue
        row.thumbnail = loaded.thumbnail
        row.width = loaded.width
        row.height = loaded.height
    details.read_bytes = traffic.total - start
    if details.mode == "linked":
        result.notice = f"{result.notice or ''} Image references come from {details.field}."


def image_gallery(item: dataset, result: live_preview, files: dict[str, listed_file],
                  kaggle_id: int | None, traffic: transfer) -> None:
    if not result.listing or not result.listing.gallery:
        raise stopped("Choose an available image collection.")
    result.part = gallery_part
    result.parts = [gallery_part]
    result.kind = "table"
    result.images = image_details(mode="files", field="File", caption_field="File")
    result.detected_fields = {"Format": "text", "File": "text", "Bytes": "integer"}
    file: listed_file
    for file in result.listing.files:
        if file.format == "image" and not file.reason:
            result.rows.append(record(index=len(result.rows), cells={
                "File": file.name, "Format": image_formats[file.name.rsplit(".", 1)[1].lower()],
                "Bytes": str(file.size),
            }))
    result.notice = ("Image files in listing order. Charts use the file format and listed size in bytes. "
                     "Dimensions are available only for loaded pictures.")
    attach_pictures(item, result, files, kaggle_id, traffic)
