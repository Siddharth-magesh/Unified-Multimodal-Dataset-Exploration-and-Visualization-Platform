"""Exercise archive selection, limits and refusal using invented in-memory files."""

import gzip
from io import BytesIO
import json
from time import monotonic
from unittest import TestCase
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

import httpx

from .catalog import bundle_part, dataset, hf_base, kaggle_base, live_preview, resolve_source, stopped, zip_selection
from .listing import read_listing
from .runner import valid_listing_result
from .transport import transfer


def bundle(name: str, body: bytes, *, other: bool = False, stored: bool = False) -> bytes:
    output: BytesIO = BytesIO()
    with ZipFile(output, "w", ZIP_STORED if stored else ZIP_DEFLATED) as archive:
        archive.writestr(name, body)
        if other:
            archive.writestr("second.txt", b"unselected")
    return output.getvalue()


class compressed_reads(TestCase):
    revision: str = "e" * 40
    table: bytes = b",category,value\n" + b"".join(f"{i},red,{i % 13}\n".encode() for i in range(3000))

    def setUp(self) -> None:
        self.ranges: list[tuple[int, int]] = []
        self.changed: bool = False
        self.terms: str = "cc0-1.0"

    def preview(self, name: str, data: bytes, *, wrapped: bool = False,
                member: zip_selection | None = None, files: dict[str, int] | None = None) -> live_preview:
        self.ranges.clear()
        kaggle: bool = wrapped or files is not None
        address: str = (kaggle_base if kaggle else hf_base) + "demo/readings"
        if member or files:
            address += ("/versions/7" if kaggle else "/tree/" + self.revision)
        item: dataset | None = resolve_source(address)
        assert item is not None

        def reply(request: httpx.Request) -> httpx.Response:
            path: str = request.url.path
            if path.startswith("/api/datasets/"):
                return httpx.Response(200, stream=httpx.ByteStream(json.dumps({
                    "id": item.slug, "private": False, "gated": False, "disabled": False,
                    "sha": self.revision, "cardData": {"license": self.terms},
                    "siblings": [{"rfilename": name, "size": len(data)}],
                }).encode()))
            if "/view/" in path:
                return httpx.Response(200, stream=httpx.ByteStream(json.dumps({
                    "ref": item.slug, "isPrivate": False, "id": 45, "currentVersionNumber": 7,
                    "totalBytes": len(self.table), "licenseName": "CC0: Public Domain",
                }).encode()))
            if "/list/" in path:
                return httpx.Response(200, stream=httpx.ByteStream(json.dumps({
                    "datasetFiles": [{"name": key, "totalBytes": size, "requiresConsent": key == "review.csv"}
                                     for key, size in (files or {name: len(self.table)}).items()],
                }).encode()))
            if "/download/" in path:
                self.assertEqual(request.url.params["datasetVersionNumber"], "7")
                storage: str = "bundle/archive.zip" if files else f"compressed/{name}.zip"
                return httpx.Response(302, headers={
                    "location": f"https://storage.googleapis.com/kaggle-data-sets/45/90/{storage}",
                })
            if "/resolve/" in path:
                return httpx.Response(307, headers={
                    "x-linked-size": str(len(data)), "x-repo-commit": self.revision,
                    "location": "/api/resolve-cache" + path.replace("/resolve/", "/"),
                })
            first: int
            last: int
            first, last = map(int, request.headers["range"].removeprefix("bytes=").split("-"))
            self.assertTrue(0 <= first <= last < len(data))
            self.assertFalse(any(a <= last and b >= first for a, b in self.ranges))
            self.ranges.append((first, last))
            self.assertLess(sum(b - a + 1 for a, b in self.ranges), len(data))
            return httpx.Response(206, headers={
                "content-length": str(last - first + 1), "content-range": f"bytes {first}-{last}/{len(data)}",
                "x-repo-commit": self.revision, "etag": "changed" if self.changed and len(self.ranges) > 1 else "stable",
            }, stream=httpx.ByteStream(data[first:last + 1]))

        with httpx.Client(transport=httpx.MockTransport(reply)) as client:
            traffic: transfer = transfer(client, monotonic() + 4)
            part: str | None = name if member or files else None
            result: live_preview = read_listing(item, traffic, part, member=member)
            result.read_bytes = traffic.total
            self.assertTrue(valid_listing_result(result, part, None, member))
            return result

    def test_kaggle_wrapper_matches_direct_zip_and_checks_the_selected_member(self) -> None:
        archive: bytes = bundle("data.csv", self.table)
        direct: live_preview = self.preview("observations.zip", archive)
        wrapped: live_preview = self.preview("data.csv", archive, wrapped=True)
        self.assertEqual(len(direct.rows), 100)
        self.assertEqual(direct.rows, wrapped.rows)
        self.assertEqual(wrapped.rows[0].cells, {"Unnamed column 1": "0", "category": "red", "value": "0"})
        self.assertEqual(wrapped.archive_bytes, len(archive))
        self.assertEqual(wrapped.file_bytes, len(self.table))
        self.assertEqual(wrapped.compression.index_bytes + wrapped.sample_bytes,
                         sum(b - a + 1 for a, b in self.ranges))
        for wrong in (bundle("other.csv", self.table), bundle("data.csv", self.table[:-1])):
            result: live_preview = self.preview("data.csv", wrong, wrapped=True)
            self.assertEqual(result.rows, [])
            self.assertEqual(result.listing.attempted_part, "data.csv")

    def test_kaggle_bundle_must_match_the_complete_listing_and_keep_file_permissions(self) -> None:
        raw: BytesIO = BytesIO()
        files: dict[str, int] = {"first.csv": len(self.table), "review.csv": len(self.table), "last.csv": len(self.table)}
        with ZipFile(raw, "w", ZIP_DEFLATED) as archive:
            for name in files:
                archive.writestr(name, self.table)
        data: bytes = raw.getvalue()
        result: live_preview = self.preview(bundle_part, data, files=files)
        self.assertEqual(result.kind, "archive")
        self.assertIsNone(result.archive.members[1].format)
        choice: zip_selection = zip_selection(directory_id=result.archive.directory_id, name="review.csv")
        with self.assertRaises(stopped):
            self.preview(bundle_part, data, files=files, member=choice)
        self.assertEqual(len(self.ranges), 3)
        choice.name = "last.csv"
        self.assertEqual(len(self.preview(bundle_part, data, files=files, member=choice).rows), 100)
        for mismatch in (files | {"first.csv": 999}, files | {"missing.csv": 999}):
            self.assertEqual(self.preview(bundle_part, data, files=mismatch).kind, "listing")
            self.assertEqual(len(self.ranges), 3)

    def test_stored_tsv_excludes_an_interrupted_row_and_keeps_field_types(self) -> None:
        prefix: bytes = b"code\tamount\n007\t3.75\n008\t"
        result: live_preview = self.preview("data.zip", bundle("train.tsv", prefix + b"x" * len(prefix), stored=True))
        self.assertEqual([row.cells for row in result.rows], [{"code": "007", "amount": "3.75"}])
        self.assertEqual(result.detected_fields, {"code": "text", "amount": "number"})

    def test_gzip_limits_expansion_and_never_displays_a_cut_record(self) -> None:
        data: bytes = b'{"value":0}\n{"value":"' + b"x" * 1_000_000 + b'"}\n'
        result: live_preview = self.preview("data.jsonl.gz", gzip.compress(data))
        self.assertEqual(result.compression.expanded_bytes, 256 * 1024)
        self.assertEqual([row.cells for row in result.rows], [{"value": "0"}])
        self.assertEqual(result.compression.index_bytes, 0)
        text: live_preview = self.preview("lines.txt.gzip", gzip.compress(b"one\ntwo\n" * 100_000))
        self.assertEqual((text.kind, len(text.rows)), ("plain_text", 100))
        self.assertEqual(text.compression.expanded_bytes, 65536)

    def test_unsafe_or_inconsistent_archives_return_only_a_file_overview(self) -> None:
        original: bytes = bundle("data.csv", self.table)
        encrypted: bytes = original[:6] + b"\x01" + original[7:]
        for archive in (encrypted, bundle("../data.csv", self.table), bundle("inner.zip", original),
                        bundle("data.csv", self.table, other=True).replace(b"second.txt", b"../bad.txt"),
                        original.replace(b"data.csv", b"fake.csv", 1),
                        bundle("data.txt", original), original[:-10]):
            with self.subTest(length=len(archive)):
                result: live_preview = self.preview("observations.zip", archive)
                self.assertEqual((result.kind, result.rows, result.compression), ("listing", [], None))
                self.assertEqual(result.listing.attempted_bytes, sum(b - a + 1 for a, b in self.ranges))
        self.changed = True
        self.assertEqual(self.preview("data.zip", original).kind, "listing")
        self.assertEqual(len(self.ranges), 2)

    def test_directory_only_then_the_exact_second_member_and_no_unselected_payload(self) -> None:
        raw: BytesIO = BytesIO()
        with ZipFile(raw, "w", ZIP_DEFLATED) as archive:
            archive.writestr("notes/", b"")
            archive.writestr("notes/data.csv", self.table)
            archive.writestr("table.dat", b"code|value\n" + b"001|12\n" * 4000)
            archive.writestr("nested.zip", bundle("other.csv", self.table))
            selected: ZipInfo = archive.getinfo("table.dat")
        data: bytes = raw.getvalue()
        overview: live_preview = self.preview("tables.zip", data)
        self.assertEqual((overview.kind, overview.sample_bytes, overview.rows), ("archive", 0, []))
        self.assertEqual(len(self.ranges), 2)
        self.assertEqual(min(start for start, _ in self.ranges), data.index(b"PK\x01\x02"))
        self.assertEqual(overview.archive.members[-1].reason, "Nested archive")
        member: zip_selection = zip_selection(name=selected.filename, directory_id=overview.archive.directory_id)
        sample: live_preview = self.preview("tables.zip", data, member=member)
        self.assertEqual(sample.rows[0].cells, {"code": "001", "value": "12"})
        self.assertEqual(sample.compression.member, member.name)
        self.assertEqual(sample.compression.index_bytes + sample.sample_bytes,
                         sum(b - a + 1 for a, b in self.ranges))
        self.assertEqual(self.ranges[-1][0], selected.header_offset + 30 + len(selected.filename))
        self.assertLessEqual(sample.sample_bytes, selected.compress_size // 2)
        self.assertTrue(all(start >= selected.header_offset for start, _ in self.ranges))
        for wrong in ("nested.zip", "absent.csv"):
            with self.assertRaises(stopped):
                self.preview("tables.zip", data, member=member.model_copy(update={"name": wrong}))
            self.assertEqual(len(self.ranges), 2)
        with self.assertRaises(stopped):
            self.preview("tables.zip", data.replace(b"notes/data.csv", b"other/data.csv"), member=member)
        self.assertEqual(len(self.ranges), 2)

    def test_unsafe_member_keeps_directory_and_omits_untrusted_rows(self) -> None:
        data: bytes = bundle("records.txt", b"hidden@example.org\n" * 20000, other=True)
        directory: live_preview = self.preview("data.zip", data)
        member: zip_selection = zip_selection(name="records.txt", directory_id=directory.archive.directory_id)
        refused: live_preview = self.preview("data.zip", data, member=member)
        self.assertEqual((refused.kind, refused.rows, refused.archive.attempted_member), ("archive", [], member.name))
        self.assertNotIn("hidden", refused.model_dump_json())
        self.assertEqual(refused.archive.index_bytes + refused.archive.attempted_bytes,
                         sum(b - a + 1 for a, b in self.ranges))
        self.assertFalse(valid_listing_result(refused, "data.zip", None, member.model_copy(update={"name": "second.txt"})))

    def test_duplicate_paths_oversized_directory_and_overlapping_offsets_stop_before_any_sample(self) -> None:
        data: bytes = bundle("firstx.txt", self.table, other=True)
        second: int = data.rindex(b"PK\x01\x02") + 42
        for invalid in (data.replace(b"second.txt", b"FIRSTX.txt"),
                        data[:second] + bytes(4) + data[second + 4:],
                        data[:-14] + b"\x01\x08" * 2 + data[-10:]):
            self.assertEqual(self.preview("data.zip", invalid).kind, "listing")
            self.assertLessEqual(len(self.ranges), 2)
        self.assertEqual(len(self.ranges), 1)

    def test_gzip_header_content_and_permissions_fail_closed(self) -> None:
        source: BytesIO = BytesIO()
        with gzip.GzipFile(filename="other.txt", fileobj=source, mode="wb") as stream:
            stream.write(self.table)
        for archive in (source.getvalue(), b"bad data" * 500, gzip.compress(b"hidden@example.org\n" * 3000),
                        gzip.compress(bundle("inner.csv", self.table)), gzip.compress(b"first\n") * 100):
            result: live_preview = self.preview("sample.txt.gz", archive)
            self.assertEqual((result.rows, result.sample_bytes), ([], 0))
            self.assertNotIn("hidden", result.model_dump_json())
        self.terms = "unknown"
        self.assertEqual(self.preview("sample.txt.gz", gzip.compress(self.table)).rows, [])
        self.assertEqual(self.ranges, [])
