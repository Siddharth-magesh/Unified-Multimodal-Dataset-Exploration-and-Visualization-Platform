"""Exercise denial paths with invented responses. These tests use no providers."""

from collections.abc import Iterator
from io import BytesIO
import json
from time import monotonic
from unittest import TestCase

import httpx
from PIL import Image

from .catalog import dataset, live_preview, new_result, record, reviewed, stopped
from .hugging_face import read_hugging_face, viewer_row
from .images import from_viewer
from .kaggle import csv_prefix, parse_csv, prompt_range, prompt_storage, read_prompts
from .transport import max_bytes, range_size, transfer


class read_boundaries(TestCase):
    url: str = "https://www.kaggle.com/api/v1/datasets/download/example/item/data.csv"

    def test_ignored_or_misleading_ranges_never_start_a_full_body(self) -> None:
        class unexpected_body(httpx.SyncByteStream):
            def __iter__(self) -> Iterator[bytes]:
                raise AssertionError("Read from a rejected response")

        def reply(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.headers["Range"], "bytes=0-65535")
            if request.url.host == "www.kaggle.com":
                return httpx.Response(302, headers={
                    "Location": "https://storage.googleapis.com/kaggle-data-sets/3/7/compressed/data.csv.zip",
                })
            return httpx.Response(status, headers={
                "Content-Length": str(range_size), "Content-Range": content_range,
            }, stream=unexpected_body())

        for status, content_range in [(200, ""), (206, "bytes 0-65535/65536"),
                                      (206, "bytes 1-65536/99999"), (403, "")]:
            with self.subTest(status=status, content_range=content_range):
                with httpx.Client(transport=httpx.MockTransport(reply)) as client:
                    traffic: transfer = transfer(client, monotonic() + 2)
                    with self.assertRaises(stopped):
                        traffic.fetch(self.url, range_size, archive=True, kaggle_id=3)
                    self.assertEqual(traffic.total, 0)

    def test_budget_applies_across_requests_and_deadline(self) -> None:
        def reply(request: httpx.Request) -> httpx.Response:
            return httpx.Response(200, headers={"Content-Length": "30"}, content=b"x" * 30)

        with httpx.Client(transport=httpx.MockTransport(reply)) as client:
            traffic: transfer = transfer(client, monotonic() + 2)
            traffic.total = max_bytes - 20
            with self.assertRaisesRegex(stopped, "byte limit"):
                traffic.fetch(self.url, 50)
            traffic.deadline = monotonic() - 1
            with self.assertRaisesRegex(stopped, "time limit"):
                traffic.fetch(self.url, 50)

    def test_incomplete_multiline_record_is_left_out(self) -> None:
        text: str = csv_prefix(b'id,note\n1,"line one\nline two"\n2,"unknown\nnext')
        self.assertEqual([r.cells for r in parse_csv(text, False)],
                         [{"id": "1", "note": "line one\nline two"}])

    def test_untrusted_redirect_and_changed_revision_stop_the_read(self) -> None:
        calls: list[str] = []

        def reply(request: httpx.Request) -> httpx.Response:
            calls.append(request.url.host)
            if "Range" in request.headers:
                return httpx.Response(302, headers={"Location": "https://example.org/file"})
            return httpx.Response(200, headers={"X-Revision": "another"})

        with httpx.Client(transport=httpx.MockTransport(reply)) as client:
            traffic: transfer = transfer(client, monotonic() + 2)
            with self.assertRaisesRegex(stopped, "destination"):
                traffic.fetch(self.url, range_size, archive=True, kaggle_id=3)
            with self.assertRaisesRegex(stopped, "revision"):
                traffic.fetch("https://datasets-server.huggingface.co/first-rows", 500, revision="selected")
            self.assertEqual(calls, ["www.kaggle.com", "datasets-server.huggingface.co"])

    def test_viewer_shortening_and_mispaired_images_stay_with_their_rows(self) -> None:
        def reject(request: httpx.Request) -> httpx.Response:
            raise AssertionError("Wrong revision or record requested")

        with httpx.Client(transport=httpx.MockTransport(reject)) as client:
            traffic: transfer = transfer(client, monotonic() + 2)
            text_row: record = viewer_row(reviewed[0], "example/train", {
                "row_idx": 2, "truncated_cells": ["text"], "row": {"text": "Part of a document"},
            }, traffic)
            self.assertEqual(text_row.shortened, ["text"])
            image_row: record = viewer_row(reviewed[2], "fashion_mnist/train", {
                "row_idx": 1, "truncated_cells": [],
                "row": {"label": 7, "image": {"src": "https://datasets-server.huggingface.co/assets/wrong"}},
            }, traffic)
            self.assertEqual((image_row.index, image_row.cells["label"]), (1, "7"))
            self.assertIsNone(image_row.thumbnail)
            self.assertEqual(image_row.image_note, "Picture unavailable")

            paired: dataset = next(item for item in reviewed if item.kind == "paired")
            other_row: str = (f"https://datasets-server.huggingface.co/assets/{paired.slug}/--/"
                              f"{paired.version}/--/default/train/0/image/example.jpg")
            captioned: record = viewer_row(paired, "default/train", {
                "row_idx": 1, "truncated_cells": [],
                "row": {"text": "Second description", "image": {"src": other_row}},
            }, traffic)
            self.assertEqual(captioned.cells["text"], "Second description")
            self.assertIsNone(captioned.thumbnail)
            self.assertEqual(captioned.image_note, "Picture unavailable")

    def test_gated_and_oversized_viewers_stop_before_content(self) -> None:
        item: dataset = next(entry for entry in reviewed if entry.kind == "paired")
        calls: list[str] = []

        def reply(request: httpx.Request) -> httpx.Response:
            calls.append(request.url.path)
            if request.url.host == "huggingface.co":
                return httpx.Response(200, stream=httpx.ByteStream(json.dumps({
                    "id": item.slug, "sha": item.version, "private": False, "gated": gated,
                    "cardData": {"license": item.license},
                }).encode()))
            if request.url.path == "/size":
                return httpx.Response(200, headers={"X-Revision": item.version},
                    stream=httpx.ByteStream(json.dumps({"size": {
                        "dataset": {"dataset": item.slug},
                        "splits": [{"dataset": item.slug, "config": "default", "split": "train"}],
                    }}).encode()))
            return httpx.Response(200, headers={
                "X-Revision": item.version, "Content-Length": str(1280 * 1024 + 1),
            }, stream=httpx.ByteStream(b""))

        for gated, reason in [("manual", "access"), (False, "byte limit")]:
            calls.clear()
            with httpx.Client(transport=httpx.MockTransport(reply)) as client:
                with self.assertRaisesRegex(stopped, reason):
                    read_hugging_face(item, None, transfer(client, monotonic() + 2))
            self.assertEqual(calls[1:], [] if gated else ["/size", "/first-rows"])

    def test_ambiguous_picture_and_misdirected_file_preserve_prompt_ids(self) -> None:
        item: dataset = next(entry for entry in reviewed if entry.slug == "ihelon/prompt2image")
        result: live_preview = new_result(item)
        result.file_bytes = 947
        listing: dict[str, int] = {"images/000001.png": 54, "images/000001.jpg": 78,
                                   "images/000002.png": 63}
        prefix: bytes = b"imgId,prompt\n000001,First\n000002,Second\n".ljust(prompt_range, b"x")
        calls: list[str] = []

        def reply(request: httpx.Request) -> httpx.Response:
            calls.append(request.url.path)
            if request.url.host == "www.kaggle.com":
                name: str = "prompts.csv" if request.url.path.endswith("prompts.csv") else "images/000001.png"
                return httpx.Response(302, headers={"Location": f"https://storage.googleapis.com{prompt_storage}{name}"})
            self.assertEqual(request.headers["Range"], "bytes=0-511")
            return httpx.Response(206, headers={
                "Content-Length": "512", "Content-Range": "bytes 0-511/947",
            }, stream=httpx.ByteStream(prefix))

        with httpx.Client(transport=httpx.MockTransport(reply)) as client:
            read_prompts(result, listing, self.url + "/", "?datasetVersionNumber=3",
                         transfer(client, monotonic() + 2))
        self.assertEqual(len(calls), 3)
        self.assertTrue(calls[-1].endswith("images/000002.png"))
        self.assertEqual([row.cells["prompt"] for row in result.rows], ["First", "Second"])
        self.assertTrue(all(row.image_note and row.thumbnail is None for row in result.rows))
        self.assertEqual(result.sample_bytes, prompt_range)

    def test_wrong_image_dimensions_are_rejected(self) -> None:
        raw: BytesIO = BytesIO()
        Image.new("L", (28, 29)).save(raw, "PNG")
        with self.assertRaises(stopped):
            from_viewer(raw.getvalue())
