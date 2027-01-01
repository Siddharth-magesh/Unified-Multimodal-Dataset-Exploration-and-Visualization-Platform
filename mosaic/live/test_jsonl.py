"""Check the JSONL boundary and provider handoff with invented data."""

from time import monotonic
from unittest import TestCase

import httpx

from .catalog import record, stopped
from .jsonl import jsonl_range, parse_jsonl
from .transport import transfer


class jsonl_boundaries(TestCase):
    def test_only_complete_lines_keep_their_types_and_positions(self) -> None:
        prefix: bytes = (b'{"text":"","value":0,"flag":false,"extra":null}\r\n'
                         b'{"text":"first\\nsecond","flag":"false","items":[0,{"key":true}]}\n'
                         b'{"text":"cut inside UTF-8 \xe2\x82')
        rows: list[record] = parse_jsonl(prefix)
        self.assertEqual([row.index for row in rows], [0, 1])
        self.assertEqual(rows[0].cells, {"text": "", "value": "0", "flag": "false", "extra": None})
        self.assertEqual(rows[0].value_types, {"text": "string", "value": "number",
                                               "flag": "boolean", "extra": "null"})
        self.assertNotIn("extra", rows[1].cells)
        self.assertEqual(rows[1].cells["text"], "first\nsecond")
        self.assertEqual(rows[1].cells["items"], '[0,{"key":true}]')
        self.assertEqual(rows[1].value_types, {"text": "string", "flag": "string", "items": "array"})
        self.assertEqual(len(parse_jsonl(b'{"a":1}\n' * 100 + b'invalid\n')), 100)
        with self.assertRaisesRegex(stopped, "No complete"):
            parse_jsonl(b'{"looks_complete":true}')

    def test_bad_complete_lines_are_never_silently_skipped_or_echoed(self) -> None:
        invalid: bytes
        for invalid in (b'{"private":1,"private":2}', b'{"private":NaN}', b'{"a":"\xff"}',
                        b'{"a":"\\ud800"}', b'{"private":', b'[]', b''):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(stopped, "line 2") as failure:
                parse_jsonl(b'{"ok":1}\n' + invalid + b'\n{"ok":2}\n')
            self.assertNotIn("private", str(failure.exception))
        with self.assertRaisesRegex(stopped, "byte limit"):
            parse_jsonl(b"x" * (jsonl_range + 1))

    def test_hub_redirect_must_match_object_revision_and_partial_size(self) -> None:
        url: str = "https://huggingface.co/datasets/demo/sample/resolve/rev/data.jsonl"
        object_id: str = "b" * 64
        path: str = f"/xet-bridge-us/{'a' * 24}/{object_id}"
        host: str = "us.aws.cdn.hf.co"
        calls: list[str] = []

        def reply(request: httpx.Request) -> httpx.Response:
            calls.append(request.url.host)
            self.assertEqual(request.headers["Range"], "bytes=0-15")
            if len(calls) == 1:
                return httpx.Response(302, headers={
                    "location": f"https://{destination}{path}", "x-repo-commit": revision,
                    "x-xet-hash": digest, "x-linked-size": "12345",
                })
            return httpx.Response(status, headers={
                "Content-Length": "16", "Content-Range": f"bytes 0-15/{total}",
            }, stream=httpx.ByteStream(b"x" * 16))

        for destination, revision, digest, status, total, hops in (
            ("example.org", "rev", object_id, 206, 12345, 1),
            (host, "other", object_id, 206, 12345, 1),
            (host, "rev", "c" * 64, 206, 12345, 1),
            (host, "rev", object_id, 200, 12345, 2),
            (host, "rev", object_id, 206, 99999, 2),
        ):
            calls.clear()
            with self.subTest(destination=destination, status=status, total=total):
                with httpx.Client(transport=httpx.MockTransport(reply)) as client:
                    traffic: transfer = transfer(client, monotonic() + 2)
                    with self.assertRaises(stopped):
                        traffic.fetch(url, 16, revision="rev", range_total=12345)
                    self.assertEqual(len(calls), hops)
                    self.assertEqual(traffic.total, 0)
