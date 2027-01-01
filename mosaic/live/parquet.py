"""Read a verified footer and just the column chunks intersecting the requested rows."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from io import BytesIO, RawIOBase
import math

import pyarrow as pa
import pyarrow.parquet as pq

from .catalog import (field_kind, live_preview, parquet_details, parquet_files, parquet_selection,
                      record, stopped)
from .eligibility import caption_fields, check_fields, image_fields, words
from .transport import max_bytes, transfer

type fetch_bytes = Callable[[int, int], bytes]
footer_limit: int = 4 * 1024 * 1024
expanded_limit: int = 32 * 1024 * 1024
default_columns: dict[str, list[str]] = {
    parquet_files[0]: ["operating_carrier", "origin_iata", "dep_delay_min", "distance_miles"],
    parquet_files[1]: ["flight_category", "temp_c", "wind_speed_ms", "wx_rain"],
}


@dataclass(frozen=True)
class file_index:
    metadata: pq.FileMetaData
    fields: dict[str, field_kind]
    footer_start: int
    size: int


@dataclass(frozen=True)
class window:
    group: int
    offset: int
    count: int


def classify(dtype: pa.DataType) -> field_kind:
    if pa.types.is_dictionary(dtype) and pa.types.is_integer(dtype.index_type):
        dtype = dtype.value_type
    if pa.types.is_string(dtype) or pa.types.is_large_string(dtype):
        return "text"
    if pa.types.is_boolean(dtype):
        return "boolean"
    if pa.types.is_integer(dtype):
        return "integer"
    if pa.types.is_floating(dtype):
        return "number"
    if pa.types.is_date(dtype):
        return "date"
    if pa.types.is_timestamp(dtype):
        return "timestamp"
    raise stopped("This Parquet field type is unsupported. Choose another file.")


def read_index(fetch: fetch_bytes, size: int) -> file_index:
    if size <= 12:
        raise stopped("The file is too small for a partial Parquet preview.")
    trailer: bytes = fetch(size - 8, 8)
    length: int = int.from_bytes(trailer[:4], "little")
    if trailer[4:] != b"PAR1" or not 0 < length <= footer_limit or length + 12 >= size:
        raise stopped("The Parquet footer is missing, encrypted or too large.")
    header: bytes = fetch(0, 4)
    if header != b"PAR1":
        raise stopped("The selected file has no Parquet header.")
    start: int = size - length - 8
    footer: bytes = fetch(start, length)
    # Parse metadata in memory so Arrow cannot prefetch the last 64 KiB of column data.
    with pq.ParquetFile(BytesIO(header + footer + trailer), thrift_string_size_limit=footer_limit,
                        thrift_container_size_limit=50_000, arrow_extensions_enabled=False) as reader:
        meta: pq.FileMetaData = reader.metadata
        schema: pa.Schema = reader.schema_arrow
    if (not 0 < meta.num_columns <= 512 or meta.num_columns != len(schema)
            or not 0 < meta.num_row_groups <= 4096 or not 0 < meta.num_rows < 2**53
            or sum(meta.row_group(i).num_rows for i in range(meta.num_row_groups)) != meta.num_rows):
        raise stopped("Parquet row counts or column layout could not be verified.")
    fields: dict[str, field_kind] = {}
    column: pa.Field
    for column in schema:
        name: str = column.name
        if (not name.strip() or not name.isprintable() or len(name) > 160 or "." in name
                or name in fields or name in {"__proto__", "Row", "Characters"}):
            raise stopped("Parquet needs distinct, flat column names for this preview.")
        fields[name] = classify(column.type)
    return file_index(meta, fields, start, size)


def plan(index: file_index, selection: parquet_selection, remaining: int) -> tuple[list[window], dict[int, int], int]:
    meta: pq.FileMetaData = index.metadata
    start: int = selection.start_row - 1
    end: int = start + selection.row_count
    if end > meta.num_rows or not set(selection.columns).issubset(index.fields):
        raise stopped("Choose existing Parquet columns and a row range within the selected file.")
    windows: list[window] = []
    ranges: dict[int, int] = {}
    expanded: int = 0
    position: int = 0
    number: int
    for number in range(meta.num_row_groups):
        group: pq.RowGroupMetaData = meta.row_group(number)
        first: int = position
        position += group.num_rows
        if position <= start:
            continue
        if first >= end:
            break
        if group.num_rows <= 0 or group.num_rows > 1_000_000 or len(windows) >= 2:
            raise stopped("This selection spans too much data. Choose fewer rows.")
        offset: int = max(first, start)
        windows.append(window(number, offset - first, min(position, end) - offset))
        name: str
        for name in selection.columns:
            chunk: pq.ColumnChunkMetaData = group.column(meta.schema.names.index(name))
            origin: int = chunk.dictionary_page_offset if chunk.has_dictionary_page else chunk.data_page_offset
            length: int = chunk.total_compressed_size
            if (chunk.file_path or chunk.path_in_schema != name or chunk.num_values != group.num_rows
                    or not 4 <= origin <= chunk.data_page_offset < origin + length <= index.footer_start
                    or origin in ranges or chunk.total_uncompressed_size <= 0):
                raise stopped("The Parquet column locations could not be verified.")
            ranges[origin] = length
            expanded += chunk.total_uncompressed_size
    previous: int = 4
    address: int
    for address in sorted(ranges):
        if address < previous:
            raise stopped("The selected Parquet columns overlap.")
        previous = address + ranges[address]
    total: int = sum(ranges.values())
    if (total > remaining or total >= index.footer_start - 4 or expanded > expanded_limit
            or sum(item.count for item in windows) != selection.row_count):
        raise stopped("The selection exceeds the partial preview limits. Choose fewer columns or rows.")
    return windows, ranges, expanded


class selected_file(RawIOBase):
    """A seekable view over selected in-memory chunks. There is no remote file handle."""

    def __init__(self, size: int, chunks: dict[int, bytes]) -> None:
        super().__init__()
        self.size: int = size
        self.position: int = 0
        self.chunks: dict[int, bytes] = chunks

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.position

    def seek(self, offset: int, whence: int = 0) -> int:
        if whence not in (0, 1, 2):
            raise OSError("Unknown Parquet seek mode.")
        position: int = (0, self.position, self.size)[whence] + offset
        if not 0 <= position <= self.size:
            raise OSError("Parquet access outside the file.")
        self.position = position
        return position

    def read(self, size: int = -1) -> bytes:
        block: bytes | None = self.chunks.get(self.position)
        if block is None or len(block) != size:
            raise OSError("Parquet access outside selected columns.")
        self.position += size
        return block


def display_value(value: object) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, float) and not math.isfinite(value):
        raise stopped("A selected Parquet value is not finite. Choose another column.")
    if isinstance(value, str) and len(value) > 4096:
        raise stopped("A selected value exceeds the text limit. Try another column.")
    return str(value)


def decode(index: file_index, selection: parquet_selection, windows: list[window],
           chunks: dict[int, bytes]) -> list[record]:
    rows: list[record] = []
    decoded: int = 0
    with selected_file(index.size, chunks) as source, pq.ParquetFile(
        source, metadata=index.metadata, pre_buffer=False, page_checksum_verification=True,
        arrow_extensions_enabled=False,
    ) as reader:
        item: window
        for item in windows:
            skip: int = item.offset
            needed: int = item.count
            batch: pa.RecordBatch
            for batch in reader.iter_batches(batch_size=min(4096, item.offset + item.count),
                                             row_groups=[item.group], columns=selection.columns,
                                             use_threads=False):
                decoded += batch.nbytes
                if decoded > expanded_limit:
                    raise stopped("Decoded columns exceed the memory allowance. Select fewer columns.")
                if skip >= batch.num_rows:
                    skip -= batch.num_rows
                    continue
                values: list[dict[str, object]] = batch.slice(skip, needed).to_pylist()
                raw: dict[str, object]
                for raw in values:
                    cells: dict[str, str | None] = {key: display_value(raw[key]) for key in selection.columns}
                    rows.append(record(index=selection.start_row - 1 + len(rows), cells=cells))
                needed -= len(values)
                skip = 0
                if not needed:
                    break
            if needed:
                raise stopped("The selected Parquet rows are incomplete.")
    return rows


def initial_selection(index: file_index, remaining: int, *, images: bool = False) -> parquet_selection:
    """Prefer a label and a measurement, skipping chunks that cannot fit in the preview."""
    group: pq.RowGroupMetaData = index.metadata.row_group(0)
    count: int = min(100, group.num_rows)
    if count < 1:
        raise stopped("The first Parquet row group is empty.")
    names: list[str] = list(index.fields)
    numeric: list[str] = [key for key in names if index.fields[key] in ("integer", "number")]
    labels: list[str] = [key for key in names if key not in numeric]
    ordered: list[str] = labels[:1] + numeric[:1] + labels[1:] + numeric[1:]
    if images:
        paths: list[str] = [key for key in labels if words(key).strip().lower() in image_fields]
        if len(paths) == 1:
            captions: list[str] = [key for key in labels if words(key).strip().lower() in caption_fields]
            ordered = list(dict.fromkeys(paths + captions[:1] + ordered))
    chosen: list[str] = []
    expanded: int = 0
    # Leave at least one byte of the file unread, even for a single small row group.
    budget: int = min(remaining, index.footer_start - 5)
    key: str
    for key in ordered:
        chunk: pq.ColumnChunkMetaData = group.column(names.index(key))
        if (0 < chunk.total_compressed_size <= budget
                and 0 < chunk.total_uncompressed_size <= expanded_limit - expanded):
            chosen.append(key)
            budget -= chunk.total_compressed_size
            expanded += chunk.total_uncompressed_size
            if len(chosen) == 4:
                break
    if not chosen:
        raise stopped("No column in the first Parquet group fits the partial preview limits.")
    return parquet_selection(columns=chosen, start_row=1, row_count=count)


def read_parquet(result: live_preview, traffic: transfer, path: str, selection: parquet_selection | None,
                 *, storage_path: str | None = None, kaggle_id: int | None = None) -> None:
    size: int | None = result.file_bytes
    if not size or not result.part or (not result.listing and result.part not in default_columns):
        raise stopped("The reviewed Parquet file is unavailable.")
    if not result.listing and selection is None:
        selection = parquet_selection(columns=default_columns[result.part], start_row=1, row_count=100)

    def fetch(offset: int, length: int) -> bytes:
        return traffic.fetch(path, length, range_total=size, start=offset, storage_path=storage_path,
                             kaggle_id=kaggle_id, revision=None if storage_path or kaggle_id else result.revision)

    try:
        before: int = traffic.total
        index: file_index = read_index(fetch, size)
        index_bytes: int = traffic.total - before
        if result.listing:
            check_fields(index.fields)
        if selection is None:
            selection = initial_selection(index, max_bytes - traffic.total, images=bool(result.listing and result.listing.gallery))
        windows: list[window]
        ranges: dict[int, int]
        expanded: int
        windows, ranges, expanded = plan(index, selection, max_bytes - traffic.total)
        chunks: dict[int, bytes] = {offset: fetch(offset, length) for offset, length in ranges.items()}
        result.rows = decode(index, selection, windows, chunks)
        result.sample_bytes = sum(ranges.values())
        result.publisher_total = index.metadata.num_rows
        result.parquet = parquet_details(fields=index.fields, selection=selection,
                                         group_count=index.metadata.num_row_groups,
                                         groups_read=[item.group + 1 for item in windows],
                                         index_bytes=index_bytes, expanded_bytes=expanded)
        result.notice = ("Parquet stores rows in groups. MOSAIC read only the selected columns in the "
                         "groups containing these rows. Charts describe the displayed sample.")
    except (pa.ArrowException, OSError, ValueError, OverflowError, KeyError, IndexError) as exc:
        raise stopped("Could not verify the selected Parquet data. Try another file or selection.") from exc
    except MemoryError as exc:
        raise stopped("The Parquet reader reached its memory limit. Select fewer columns.") from exc
