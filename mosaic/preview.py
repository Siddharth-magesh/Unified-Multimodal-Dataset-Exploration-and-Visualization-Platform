"""Input and response contracts for preview requests and the local example."""

from typing import Literal

from ninja import Schema
from pydantic import ConfigDict, Field

from .live.catalog import parquet_selection, zip_selection

type provider = Literal["Hugging Face", "Kaggle"]
type split_name = Literal["training", "test"]
type topic = Literal["Billing", "Delivery"]
type image_name = Literal["receipt", "payment", "parcel"]


class selection(Schema):
    model_config = ConfigDict(extra="forbid", strict=True)
    source_url: str = Field(min_length=1, max_length=512)
    split: split_name | None = None
    part: str | None = Field(default=None, min_length=1, max_length=160)
    parquet: parquet_selection | None = None
    member: zip_selection | None = None
    request_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$")


class attachment(Schema):
    caption: str
    image: image_name | None


class message(Schema):
    request_id: str
    submitted_on: str
    text: str
    topic: topic | None
    attachments: list[attachment]


class preview(Schema):
    provider: provider
    source_url: str
    split: split_name | None
    revision: int
    publisher_total: int | None
    rows: list[message] = Field(max_length=100)
    example: Literal[True] = True


class failure(Schema):
    category: Literal["unsupported_link", "invalid_selection", "unavailable"]
    operation: Literal["preview"] = "preview"
    detail: str
    retryable: bool = False


example_urls: dict[str, provider] = {
    "https://huggingface.co/datasets/mosaic-demo/support-topics": "Hugging Face",
    "https://www.kaggle.com/datasets/mosaic-demo/support-topics": "Kaggle",
}


def resolve_example(source_url: str) -> tuple[str, provider] | None:
    """Match full local identifiers only, without accepting extra URL components."""
    canonical: str = source_url.strip(" ").removesuffix("/")
    source: provider | None = example_urls.get(canonical)
    return (canonical, source) if source is not None else None
