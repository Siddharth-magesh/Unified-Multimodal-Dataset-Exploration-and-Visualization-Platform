"""Public image previews keep explicit row matches and the shared transfer budget."""

import base64
from io import BytesIO
import json
from time import monotonic
from unittest import TestCase

import httpx
from PIL import Image, PngImagePlugin

from .catalog import dataset, gallery_part, hf_base, kaggle_base, live_preview, resolve_source, stopped
from .images import listed_thumbnail
from .listing import read_listing
from .runner import valid_listing_result
from .transport import max_bytes, transfer


def png() -> bytes:
    raw: BytesIO = BytesIO()
    metadata: PngImagePlugin.PngInfo = PngImagePlugin.PngInfo()
    metadata.add_text("Description", "Discard this")
    with Image.new("RGB", (500, 250), "teal") as pixels:
        pixels.save(raw, "PNG", pnginfo=metadata)
    return raw.getvalue()


class automatic_images(TestCase):
    def setUp(self) -> None:
        self.revision: str = "a" * 40
        self.original: bytes = png()
        self.files: dict[str, bytes] = {"pictures/a.png": self.original}
        self.prefix: bytes = b"image,caption\npictures/a.png,Oak\n"
        self.opened: list[str] = []
        self.license: str = "cc0-1.0"

    def reply(self, request: httpx.Request) -> httpx.Response:
        url: httpx.URL = request.url
        self.assertEqual(url.host, "huggingface.co")
        if url.path.startswith("/api/datasets/"):
            entries: list[dict[str, object]] = [
                {"rfilename": name, "size": len(value), "requiresConsent": name == "restricted.png"}
                for name, value in self.files.items()
            ]
            if self.prefix:
                entries.append({"rfilename": "data/sample.csv", "size": 2 * len(self.prefix)})
            return httpx.Response(200, stream=httpx.ByteStream(json.dumps({
                "id": "demo/pictures", "private": False, "disabled": False, "gated": False,
                "sha": self.revision, "cardData": {"license": self.license}, "siblings": entries,
            }).encode()))
        name: str = url.path.split(self.revision + "/")[1]
        table: bool = name == "data/sample.csv"
        content: bytes = self.prefix if table else self.files[name]
        size: int = len(content) * (2 if table else 1)
        if "/resolve/" in url.path:
            self.opened.append(name)
            return httpx.Response(307, headers={
                "x-repo-commit": self.revision, "x-linked-size": str(size),
                "location": "/api/resolve-cache" + url.path.replace("/resolve/", "/"),
            })
        headers: dict[str, str] = {"x-repo-commit": self.revision, "content-length": str(len(content))}
        if table:
            headers["content-range"] = f"bytes 0-{len(content)-1}/{size}"
        else:
            self.assertNotIn("range", request.headers)
        return httpx.Response(206 if table else 200, headers=headers, stream=httpx.ByteStream(content))

    def preview(self, *, consumed: int = 0) -> live_preview:
        self.opened.clear()
        item: dataset | None = resolve_source(hf_base + "demo/pictures/tree/" + self.revision)
        assert item is not None
        with httpx.Client(transport=httpx.MockTransport(self.reply)) as client:
            traffic: transfer = transfer(client, monotonic() + 4)
            traffic.total = consumed
            result: live_preview = read_listing(item, traffic)
            result.read_bytes = traffic.total
            self.assertTrue(valid_listing_result(result, None, None))
            return result

    def test_exact_links_survive_missing_restricted_ambiguous_and_broken_pictures(self) -> None:
        self.files.update({"restricted.png": self.original, "data/oak.png": self.original,
                           "oak.png": self.original, "bad.png": b"broken"})
        self.prefix += (b"restricted.png,Elm\nhttps://example.org/r.png,Fir\n../oak.png,Pine\n"
                        b"oak.png,Birch\na.png,No basename matching\nbad.png,Broken\n,Empty\n"
                        b"pictures/a.png,Another oak\n./oak.png,Relative\n")
        sample: live_preview = self.preview()
        self.assertEqual(self.opened, ["data/sample.csv", "pictures/a.png", "bad.png", "data/oak.png"])
        self.assertEqual(sample.images.caption_field, "caption")
        self.assertEqual(sample.images.read_bytes, 2 * len(self.original) + len(b"broken"))
        self.assertEqual([(r.index, r.cells["caption"]) for r in sample.rows if r.thumbnail],
                         [(0, "Oak"), (8, "Another oak"), (9, "Relative")])
        self.assertEqual(sample.rows[7].image_note, "No image reference")
        with Image.open(BytesIO(base64.b64decode(sample.rows[0].thumbnail))) as thumbnail:
            self.assertEqual(thumbnail.size, (320, 160))
            self.assertFalse(thumbnail.info)
        sample.rows[0].image_path = "data/oak.png"
        self.assertFalse(valid_listing_result(sample, None, None))
        sample.rows[0].image_path = "pictures/a.png"
        sample.read_bytes = sample.images.read_bytes
        self.assertFalse(valid_listing_result(sample, None, None))

    def test_ambiguous_columns_and_restricted_terms_never_trigger_image_reads(self) -> None:
        self.prefix = b"image,photo\npictures/a.png,pictures/a.png\n"
        self.assertIsNone(self.preview().images)
        self.assertEqual(self.opened, ["data/sample.csv"])
        self.prefix = b"image,email\npictures/a.png,contact\n"
        self.assertFalse(self.preview().rows)
        self.assertEqual(self.opened, ["data/sample.csv"])
        self.license = "other"
        self.assertFalse(self.preview().listing.gallery)
        self.assertFalse(self.opened)

    def test_gallery_never_consumes_the_entire_collection_or_exceeds_the_budget(self) -> None:
        self.prefix = b""
        self.files = {f"{i}.png": self.original for i in range(15)}
        result: live_preview = self.preview()
        self.assertEqual((result.part, len(result.rows), len(self.opened)), (gallery_part, 15, 12))
        self.assertEqual(result.images.read_bytes, 12 * len(self.original))
        self.assertTrue(result.rows[12].image_note.startswith("Not loaded"))
        metadata: int = result.read_bytes - result.images.read_bytes
        result = self.preview(consumed=max_bytes - metadata - len(self.original))
        self.assertEqual((result.read_bytes, len(self.opened)), (max_bytes, 1))
        self.files = {"one.png": self.original, "two.png": self.original}
        self.assertEqual(self.preview().images.read_bytes, len(self.original))

    def test_decode_rejects_disguised_images_animation_and_excess_pixels(self) -> None:
        with self.assertRaises(OSError):
            listed_thumbnail(self.original, "mislabelled.jpg")
        raw: BytesIO = BytesIO()
        with Image.new("L", (1025, 1024)) as pixels:
            pixels.save(raw, "PNG")
        with self.assertRaises(stopped):
            listed_thumbnail(raw.getvalue(), "large.png")
        raw = BytesIO()
        with Image.new("RGB", (12, 12)) as a, Image.new("RGB", (12, 12), "blue") as b:
            a.save(raw, "PNG", save_all=True, append_images=[b])
        with self.assertRaises(stopped):
            listed_thumbnail(raw.getvalue(), "motion.png")

    def test_kaggle_paging_prioritizes_the_manifest_and_rejects_a_different_picture(self) -> None:
        item: dataset | None = resolve_source(kaggle_base + "demo/shapes/versions/3")
        assert item is not None
        calls: list[str] = []

        def reply(request: httpx.Request) -> httpx.Response:
            calls.append(request.url.path)
            body: dict[str, object]
            if "/view/" in request.url.path:
                body = {"ref": item.slug, "currentVersionNumber": 3, "isPrivate": False,
                        "id": 12, "totalBytes": 200000, "licenseName": "CC0: Public Domain"}
            elif "/list/" in request.url.path:
                self.assertEqual(request.url.params["datasetVersionNumber"], "3")
                if "pageToken" in request.url.params:
                    self.assertEqual(request.url.params["pageToken"], "next+&abc")
                    body = {"datasetFiles": [{"name": "manifest.csv", "totalBytes": 1000}]}
                else:
                    body = {"datasetFiles": [{"name": f"{i}.png", "totalBytes": 123} for i in range(110)],
                            "nextPageToken": "next+&abc"}
            else:
                self.assertTrue(request.url.path.endswith("/0.png"))
                return httpx.Response(302, headers={
                    "location": "https://storage.googleapis.com/kagglesdsdata/datasets/12/111/1.png"})
            return httpx.Response(200, stream=httpx.ByteStream(json.dumps(body).encode()))

        with httpx.Client(transport=httpx.MockTransport(reply)) as client:
            traffic: transfer = transfer(client, monotonic() + 4)
            listing: live_preview = read_listing(item, traffic)
            self.assertTrue(listing.listing.partial)
            self.assertEqual(listing.listing.files[0].name, "manifest.csv")
            self.assertEqual(len(calls), 3)
            with self.assertRaises(stopped):
                traffic.fetch("https://www.kaggle.com/api/v1/datasets/download/demo/shapes/0.png?datasetVersionNumber=3",
                              123, listed_image=True, kaggle_id=12)
            self.assertEqual(len(calls), 4)
