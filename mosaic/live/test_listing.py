"""An unfamiliar link must pass access, edition, storage and display checks."""

import json
from time import monotonic
from unittest import TestCase

import httpx

from .catalog import dataset, hf_base, kaggle_base, live_preview, resolve_source, stopped
from .listing import read_listing
from .transport import transfer


class listing_access(TestCase):
    def test_only_exact_provider_paths_can_request_a_listing(self) -> None:
        url: str
        for url in (hf_base + "demo/name/tree/main", hf_base + "../demo", kaggle_base + "demo/../name",
                    hf_base + "user/name%2fother", hf_base + "user/name?token=test",
                    kaggle_base + "user/name/versions/0", kaggle_base + "user/name/files/raw.txt",
                    "https://www.kaggle.com@other.example/datasets/user/name",
                    hf_base + "roneneldan/TinyStories/commit/" + "0" * 40):
            with self.subTest(url=url):
                self.assertIsNone(resolve_source(url))
        self.assertEqual(resolve_source(hf_base + "demo/name-visual").slug, "demo/name-visual")

    def test_unverified_metadata_stops_before_any_file_request(self) -> None:
        calls: list[str] = []

        def reply(request: httpx.Request) -> httpx.Response:
            calls.append(request.url.path)
            return httpx.Response(200, stream=httpx.ByteStream(response))

        address: str
        response: bytes
        for address, response in (
            (hf_base + "demo/name", b'{"id":"demo/name","private":false,"gated":"auto","disabled":false}'),
            (kaggle_base + "demo/name", b'{"ref":"demo/name","isPrivate":true}'),
            (kaggle_base + "demo/name", b'{"ref":"other/name","isPrivate":false}'),
            (kaggle_base + "demo/name/versions/3",
             b'{"ref":"demo/name","isPrivate":false,"currentVersionNumber":4}'),
        ):
            calls.clear()
            with self.subTest(address=address), httpx.Client(transport=httpx.MockTransport(reply)) as client:
                item: dataset | None = resolve_source(address)
                assert item is not None
                with self.assertRaises(stopped):
                    read_listing(item, transfer(client, monotonic() + 3))
                self.assertEqual(len(calls), 1)

    def test_paginated_listing_cannot_turn_into_a_sample_or_complete_inventory(self) -> None:
        paths: list[str] = []

        def reply(request: httpx.Request) -> httpx.Response:
            paths.append(str(request.url))
            if len(paths) == 1:
                body: bytes = b'{"ref":"demo/name","isPrivate":false,"totalBytes":100,"currentVersionNumber":7}'
            else:
                body = b'{"datasetFiles":[{"name":"data.txt","totalBytes":"20"}],"nextPageToken":"next"}'
            return httpx.Response(200, stream=httpx.ByteStream(body))

        item: dataset | None = resolve_source(kaggle_base + "demo/name")
        assert item is not None
        with httpx.Client(transport=httpx.MockTransport(reply)) as client:
            result: live_preview = read_listing(item, transfer(client, monotonic() + 3))
        self.assertEqual(paths, ["https://www.kaggle.com/api/v1/datasets/view/demo/name",
                                 "https://www.kaggle.com/api/v1/datasets/list/demo/name?datasetVersionNumber=7"])
        self.assertTrue(result.listing.partial)
        self.assertEqual(result.listing.files[0].size, 20)
        self.assertEqual((result.rows, result.sample_bytes, result.parts), ([], 0, []))


class automatic_samples(TestCase):
    revision: str = "d" * 40

    def setUp(self) -> None:
        self.prefix: bytes = b'key\tvalue\tname\tday\topen\n007\t1.25\t"new\nline"\t2026-01-31\ttrue\n008\t0\t"tail\n'
        self.names: list[str] = ["data/sample.tsv", "README.txt", "../outside.csv", "config.py", "restricted.txt"]
        self.calls: list[httpx.URL] = []
        self.license: str = "cc0-1.0"
        self.description: str = ""
        self.redirect: str | None = None
        self.status: int = 206

    def reply(self, request: httpx.Request) -> httpx.Response:
        url: httpx.URL = request.url
        self.calls.append(url)
        size: int = len(self.prefix) * 2
        if url.path == "/api/datasets/demo/public":
            return httpx.Response(200, stream=httpx.ByteStream(json.dumps({
                "id": "demo/public", "private": False, "disabled": False, "gated": False,
                "sha": self.revision, "description": self.description, "cardData": {"license": self.license},
                "siblings": [{"rfilename": name, "size": size, "requiresConsent": name == "restricted.txt"}
                             for name in self.names],
            }).encode()))
        self.assertEqual(request.headers["range"], f"bytes=0-{len(self.prefix) - 1}")
        if "/resolve/" in url.path:
            self.assertIn(f"/resolve/{self.revision}/", url.path)
            return httpx.Response(307, headers={
                "x-repo-commit": self.revision, "x-linked-size": str(size),
                "location": self.redirect or "/api/resolve-cache" + url.path.replace("/resolve/", "/"),
            })
        return httpx.Response(self.status, stream=httpx.ByteStream(self.prefix), headers={
            "x-repo-commit": self.revision, "content-length": str(len(self.prefix)),
            "content-range": f"bytes 0-{len(self.prefix) - 1}/{size}",
        })

    def preview(self, part: str | None = None) -> live_preview:
        self.calls.clear()
        item: dataset | None = resolve_source(hf_base + "demo/public/tree/" + self.revision)
        assert item is not None
        with httpx.Client(transport=httpx.MockTransport(self.reply)) as client:
            return read_listing(item, transfer(client, monotonic() + 3), part)

    def test_one_data_file_automatically_reads_complete_quoted_rows_and_keeps_codes(self) -> None:
        result: live_preview = self.preview()
        self.assertEqual(result.part, "data/sample.tsv")
        self.assertEqual(result.parts, [result.part])
        self.assertEqual(len(result.rows), 1)
        self.assertEqual(result.rows[0].cells["name"], "new\nline")
        self.assertEqual(result.rows[0].cells["key"], "007")
        self.assertEqual(result.detected_fields, {
            "key": "text", "value": "number", "name": "text", "day": "date", "open": "boolean",
        })
        self.assertEqual(result.sample_bytes, len(self.prefix))
        self.assertLess(result.sample_bytes, result.file_bytes)

    def test_multiple_files_wait_and_each_choice_rechecks_terms_and_membership(self) -> None:
        self.names.append("train.ndjson")
        self.assertEqual(self.preview().rows, [])
        self.assertEqual(len(self.calls), 1)
        with self.assertRaises(stopped):
            self.preview("other.csv")
        self.assertEqual(len(self.calls), 1)
        self.prefix = b'{"count":2,"flag":true}\n{"count":null}\n{"count":'
        result: live_preview = self.preview("train.ndjson")
        self.assertEqual(result.detected_fields, {"count": "integer", "flag": "boolean"})
        self.assertEqual(len(result.rows), 2)
        self.assertTrue(self.calls[1].path.endswith("/train.ndjson"))
        for self.license, self.description in (("other", ""), ("cc0-1.0", "Contains medical data"),
                                                ("cc-by-4.0", "Research use only")):
            self.assertEqual(self.preview("train.ndjson").rows, [])
            self.assertEqual(len(self.calls), 1)

    def test_refusals_preserve_the_listing_without_disclosing_any_rows(self) -> None:
        self.names = ["train.jsonl"]
        self.redirect = "https://other.example/elsewhere"
        self.assertEqual(self.preview().rows, [])
        self.assertEqual(len(self.calls), 2)
        self.redirect = None
        self.status = 200
        self.assertEqual(self.preview().listing.attempted_bytes, 0)
        self.status = 206
        for self.prefix in (b'{"a":1}\n{"meta":{"apiKey":"hidden"}}\n', b'{"x":"hidden@example.org"}\n',
                            b'{"a":"hidden"}\ninvalid\n', b'{"a":"hidden\\u0000"}\n',
                            b'{"url":"https://example.org/file?token=hidden"}\n'):
            result: live_preview = self.preview()
            self.assertEqual((result.kind, result.sample_bytes, result.rows), ("listing", 0, []))
            self.assertEqual(result.listing.attempted_bytes, len(self.prefix))
            self.assertNotIn("hidden", result.model_dump_json())

    def test_kaggle_redirect_must_match_the_dataset_and_the_selected_filename(self) -> None:
        paths: list[str] = []

        def reply(request: httpx.Request) -> httpx.Response:
            paths.append(request.url.path)
            if "/view/" in paths[-1]:
                return httpx.Response(200, stream=httpx.ByteStream(
                    b'{"ref":"demo/public","id":123,"isPrivate":false,"licenseName":"CC0: Public Domain",'
                    b'"currentVersionNumber":2,"totalBytes":24}'))
            self.assertEqual(request.url.params["datasetVersionNumber"], "2")
            if "/list/" in paths[-1]:
                return httpx.Response(200, stream=httpx.ByteStream(
                    b'{"datasetFiles":[{"name":"lines.txt","totalBytes":24}]}'))
            self.assertEqual(len(paths), 3)
            return httpx.Response(302, headers={"location": "https://storage.googleapis.com/" + target})

        item: dataset | None = resolve_source(kaggle_base + "demo/public/versions/2")
        assert item is not None
        target: str
        for target in ("kagglesdsdata/datasets/99/42/lines.txt", "kagglesdsdata/datasets/123/42/other.txt",
                       "kaggle-data-sets/123/42/compressed/other.txt.zip", "kaggle-data-sets/999/42/compressed/lines.txt.zip"):
            paths.clear()
            with httpx.Client(transport=httpx.MockTransport(reply)) as client:
                result: live_preview = read_listing(item, transfer(client, monotonic() + 3))
            self.assertEqual(result.kind, "listing")
            self.assertEqual(result.listing.attempted_part, "lines.txt")
            self.assertEqual(len(paths), 3)
