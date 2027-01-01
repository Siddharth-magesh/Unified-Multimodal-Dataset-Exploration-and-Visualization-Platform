"""Checks for errors that could silently misrepresent the local example."""

from unittest.mock import patch

from django.http import HttpResponse
from django.test import SimpleTestCase

from .preview import message, preview


class preview_contract(SimpleTestCase):
    example: str = "https://huggingface.co/datasets/mosaic-demo/support-topics"

    def preview_request(self, url: str, split: str | None) -> HttpResponse:
        return self.client.post("/api/preview", {"source_url": url, "split": split},
                                content_type="application/json")

    def test_unknown_addresses_never_receive_the_example(self) -> None:
        url: str
        for url in (self.example + "-visual", self.example + "?token=private",
                    self.example.replace("https://", "https://private@"),
                    self.example.replace(".co/", ".co.example.com/")):
            with self.subTest(url=url):
                response: HttpResponse = self.preview_request(url, "training")
                self.assertEqual(response.status_code, 400)
                self.assertNotIn(b"private", response.content)
                self.assertNotIn(b"rows", response.content)
        self.assertEqual(self.preview_request(self.example, "unknown").status_code, 422)

    def test_unreviewed_editions_never_fall_back_to_current_data(self) -> None:
        hub: str = "https://huggingface.co/datasets/zalando-datasets/fashion_mnist"
        kaggle: str = "https://www.kaggle.com/datasets/zalando-research/fashionmnist"
        url: str
        with patch("mosaic.urls.load_preview") as reader:
            for url in (hub + "/tree/main", hub + "/tree/531be5e2", hub + "/commit/" + "0" * 40,
                        kaggle + "/versions/3", kaggle + "/versions/4/extra",
                        kaggle + "/versions/4?token=private"):
                with self.subTest(url=url):
                    response: HttpResponse = self.preview_request(url, None)
                    self.assertEqual(response.status_code, 400)
                    self.assertIn(b"edition is unavailable", response.content)
                    self.assertNotIn(b"private", response.content)
                    self.assertNotIn(b"rows", response.content)
            reader.assert_not_called()

    def test_selection_and_evidence_stay_separate(self) -> None:
        unselected: preview = preview.model_validate_json(
            self.preview_request(self.example, None).content,
        )
        self.assertEqual(unselected.rows, [])
        self.assertIsNone(unselected.publisher_total)
        response: HttpResponse = self.preview_request(self.example, "training")
        self.assertIn("no-store", response.headers["Cache-Control"])
        data: preview = preview.model_validate_json(response.content)
        self.assertEqual(data.publisher_total, 100_000)
        rows: list[message] = data.rows
        self.assertEqual(len(rows), 100)
        self.assertEqual(len({row.request_id for row in rows}), 100)
        self.assertEqual(sum(row.topic == "Billing" for row in rows), 51)
        self.assertEqual(sum(row.topic == "Delivery" for row in rows), 42)
        self.assertEqual([row.request_id for row in rows if row.topic is None],
                         list("ABCDEFG"))
        self.assertLessEqual(sum(len(row.attachments) for row in rows), 12)
        self.assertLess(len(response.content), 10 * 1024**2)
