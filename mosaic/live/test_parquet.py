"""Exercise real Parquet encoding against an in-memory, range-only provider."""

from datetime import date
from io import BytesIO
from time import monotonic
from unittest import TestCase
from unittest.mock import patch

import httpx
import pyarrow as pa
import pyarrow.parquet as pq

from .catalog import live_preview, new_result, parquet_selection, reviewed, stopped
from .parquet import read_parquet
from .transport import max_bytes, transfer


class partial_parquet(TestCase):
    def setUp(self) -> None:
        table: pa.Table = pa.table({
            "route": ["B", "A", "C", None, "D", "E", "F", "G"],
            "unused": list(range(8)),
            "delay": [2.5, -1.5, 0., None, 14.25, -0.5, 3., 1.],
            "cancelled": [False, True] * 4,
            "day": [date(2026, 1, 1)] * 8,
        })
        output: BytesIO = BytesIO()
        pq.write_table(table, output, row_group_size=4, compression="zstd")
        self.file: bytes = output.getvalue()
        self.calls: list[tuple[int, int]] = []
        self.selection: parquet_selection = parquet_selection(
            columns=["delay", "route", "cancelled", "day"], start_row=3, row_count=3,
        )
        self.result: live_preview = new_result(next(x for x in reviewed if x.kind == "parquet"))
        self.result.part = "flights_weather_recent_24mo.parquet"
        self.result.file_bytes = len(self.file)
        self.wrong_offset: bool = False

    def reply(self, request: httpx.Request) -> httpx.Response:
        if request.url.host == "www.kaggle.com":
            return httpx.Response(302, headers={"Location": "https://storage.googleapis.com/demo"})
        start: int
        end: int
        start, end = map(int, request.headers["Range"].removeprefix("bytes=").split("-"))
        self.calls.append((start, end))
        body: bytes = self.file[start:end + 1]
        return httpx.Response(206, headers={
            "Content-Length": str(len(body)),
            "Content-Range": f"bytes {0 if self.wrong_offset else start}-{end}/{len(self.file)}",
        }, stream=httpx.ByteStream(body))

    def preview(self, prior: int = 0) -> None:
        with httpx.Client(transport=httpx.MockTransport(self.reply)) as client:
            traffic: transfer = transfer(client, monotonic() + 5)
            traffic.total = prior
            read_parquet(self.result, traffic, "https://www.kaggle.com/demo", self.selection, storage_path="/demo")
            self.assertEqual(traffic.total - prior, self.result.sample_bytes + self.result.parquet.index_bytes)

    def test_cross_group_projection_preserves_row_numbers_and_never_reads_unselected_bytes(self) -> None:
        self.preview()
        self.assertEqual([row.index for row in self.result.rows], [2, 3, 4])
        self.assertEqual([row.cells["delay"] for row in self.result.rows], ["0.0", None, "14.25"])
        self.assertEqual([row.cells["route"] for row in self.result.rows], ["C", None, "D"])
        self.assertEqual(self.result.rows[0].cells["cancelled"], "false")
        self.assertEqual(self.result.rows[0].cells["day"], "2026-01-01")
        self.assertEqual(self.result.parquet.fields["unused"], "integer")
        self.assertEqual(self.result.parquet.groups_read, [1, 2])
        self.assertEqual(self.result.publisher_total, 8)
        meta: pq.FileMetaData = pq.read_metadata(BytesIO(self.file))
        self.assertEqual(len(self.calls), 3 + 2 * len(self.selection.columns))
        i: int
        for i in (0, 1):
            chunk: pq.ColumnChunkMetaData = meta.row_group(i).column(1)
            begin: int = chunk.dictionary_page_offset
            self.assertTrue(all(end < begin or start >= begin + chunk.total_compressed_size
                                for start, end in self.calls))

    def test_reject_wrong_range_and_oversized_or_invalid_selection_before_column_reads(self) -> None:
        self.wrong_offset = True
        with self.assertRaisesRegex(stopped, "partial file"):
            self.preview()
        self.assertEqual(len(self.calls), 1)
        self.wrong_offset = False
        self.calls.clear()
        with patch("mosaic.live.parquet.expanded_limit", 16), self.assertRaisesRegex(stopped, "limits"):
            self.preview()
        self.assertEqual(len(self.calls), 3)
        self.calls.clear()
        with self.assertRaisesRegex(stopped, "byte limit"):
            self.preview(max_bytes - 12)
        self.assertEqual(len(self.calls), 2)
        self.calls.clear()
        self.selection.start_row = 8
        with self.assertRaisesRegex(stopped, "row range"):
            self.preview()
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(self.result.rows, [])
