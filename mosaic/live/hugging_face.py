"""Read bounded viewer responses or an exact range of reviewed text, JSONL and Parquet files."""

from typing import Any
from urllib.parse import quote, urlencode

import httpx
from PIL import Image

from .catalog import choose, dataset, live_preview, new_result, parquet_selection, record, stopped
from .images import from_viewer, labels, shape_preview
from .jsonl import jsonl_range, set_jsonl_sample
from .plain_text import set_plain_sample
from .transport import range_size, transfer

viewer: str = "https://datasets-server.huggingface.co"


def viewer_row(item: dataset, part: str, raw: dict[str, Any], traffic: transfer) -> record:
    index: int = int(raw["row_idx"])
    fields: dict[str, Any] = raw["row"]
    shortened: list[str] = list(raw["truncated_cells"])
    result: record = record(index=index, cells={}, shortened=shortened)
    if item.kind in {"table", "text"}:
        columns: tuple[str, ...] = (
            ("species", "island", "bill_length_mm", "bill_depth_mm", "flipper_length_mm",
             "body_mass_g", "sex", "year") if item.kind == "table"
            else ("text", "format", "audience", "text_token_length")
        )
        if item.kind == "table" and not set(columns).issubset(fields):
            raise stopped("The table format changed. This dataset needs review.")
        field: str
        for field in columns:
            value: object = fields.get(field)
            if not isinstance(value, (str, int, float, type(None))):
                raise stopped("Unexpected field in the preview.")
            result.cells[field] = str(value) if value is not None else None
        return result

    if item.kind == "paired":
        caption: object = fields["text"]
        if caption is not None and not isinstance(caption, str):
            raise stopped("The caption format changed.")
        result.cells = {"text": caption}
    else:
        label: int = int(fields["label"])
        if not 0 <= label < len(labels) or "label" in shortened:
            raise stopped("The image label could not be verified.")
        result.cells = {"label": str(label), "class": labels[label]}
    if index >= 12:
        result.image_note = "Not loaded · thumbnail limit"
    elif "image" in shortened or not isinstance(fields.get("image"), dict):
        result.image_note = "Picture unavailable"
    elif traffic.remaining() < 1.0:
        result.image_note = "Not loaded · time limit"
    else:
        url: str = fields["image"].get("src", "")
        expected: str = f"/assets/{item.slug}/--/{item.version}/--/{part}/{index}/image/"
        try:
            actual: str = httpx.URL(url).path if isinstance(url, str) else ""
            if (not actual.startswith(expected) or not actual[len(expected):]
                    or "/" in actual[len(expected):] or actual[len(expected):] in {".", ".."}):
                raise stopped("The image does not belong to the selected record.")
            body: bytes = traffic.fetch(url, 64 * 1024, image=True)
            if item.kind == "paired":
                result.thumbnail = shape_preview(body)
                result.width = result.height = 224
            else:
                result.thumbnail = from_viewer(body)
                result.width = result.height = 28
        except (stopped, httpx.HTTPError, OSError, ValueError, Image.DecompressionBombError):
            result.image_note = "Picture unavailable"
    return result


def read_hugging_face(item: dataset, part: str | None, traffic: transfer,
                      selection: parquet_selection | None = None) -> live_preview:
    result: live_preview = new_result(item)
    raw_file: bool = item.kind in ("jsonl", "parquet", "plain_text")
    suffix: str = "?blobs=true" if raw_file else ""
    card: dict[str, Any] = traffic.metadata(f"https://huggingface.co/api/datasets/{item.slug}{suffix}")
    license_id: str | list[str] = card["cardData"]["license"]
    if (card.get("private") is not False or card.get("gated") is not False or card.get("disabled")
            or card.get("id") != item.slug or card.get("sha") != item.version
            or license_id not in (item.license, [item.license])):
        raise stopped("Hugging Face access, revision or license changed. This dataset needs review.")
    if raw_file:
        files: dict[str, int] = {entry["rfilename"]: int(entry["size"]) for entry in card["siblings"]}
        if len(files) != len(card["siblings"]) or any(size < 0 for size in files.values()):
            raise stopped("The file list could not be verified.")
        result.dataset_bytes = sum(files.values())
        result.parts = [name for name in item.files if name in files]
        if result.parts != list(item.files):
            raise stopped("A reviewed file is unavailable.")
        if not choose(result, part) or not result.part:
            return result
        result.file_bytes = files[result.part]
        path: str = f"{item.address}/resolve/{item.version}/{quote(result.part, safe='/')}"
        if item.kind == "parquet":
            from .parquet import read_parquet

            read_parquet(result, traffic, path, selection)
            return result
        length: int = range_size if item.kind == "plain_text" else jsonl_range
        prefix: bytes = traffic.fetch(path, length, range_total=result.file_bytes, revision=item.version)
        if item.kind == "plain_text":
            set_plain_sample(result, prefix)
        else:
            set_jsonl_sample(result, prefix)
        return result

    sizes = traffic.metadata(f"{viewer}/size?dataset={item.slug}", revision=item.version)
    if sizes["size"]["dataset"]["dataset"] != item.slug:
        raise stopped("The provider returned a different dataset.")
    if item.kind == "metadata":
        result.dataset_bytes = int(card["usedStorage"])
        result.notice = ("Repository storage only. The publisher limits use to noncommercial research "
                         "and reserves third-party image rights. MOSAIC did not read any images or archives.")
        return result

    if not sizes.get("partial", True):
        result.dataset_bytes = int(sizes["size"]["dataset"]["num_bytes_original_files"])
    splits: dict[str, dict[str, Any]] = {
        f"{entry['config']}/{entry['split']}": entry for entry in sizes["size"]["splits"]
        if entry["dataset"] == item.slug
    }
    result.parts = list(splits)
    if not result.parts:
        result.notice = "The viewer has no available splits. No source files were downloaded."
        return result
    if not choose(result, part) or not result.part:
        return result
    info: dict[str, Any] = splits[result.part]
    result.publisher_total = int(info["num_rows"]) if not sizes.get("partial", True) else None
    query: str = urlencode({"dataset": item.slug, "config": info["config"], "split": info["split"]},
                           safe="/")
    before: int = traffic.total
    response = traffic.metadata(f"{viewer}/first-rows?{query}", revision=item.version,
                                limit=1280 * 1024)
    if (response.get("dataset") != item.slug or response.get("config") != info["config"]
            or response.get("split") != info["split"] or len(response["rows"]) > 100):
        raise stopped("The returned sample does not match this selection.")
    raw: dict[str, Any]
    for raw in response["rows"]:
        if raw["row_idx"] != len(result.rows):
            raise stopped("The viewer returned an unexpected row order.")
        result.rows.append(viewer_row(item, result.part, raw, traffic))
    result.sample_bytes = traffic.total - before
    if response.get("truncated"):
        result.notice = "Hugging Face limited this preview. Shortened values are excluded from length measurements."
    return result
