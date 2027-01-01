"""Source identifiers and reviewed uses. Never request a user-supplied URL."""

from dataclasses import dataclass
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

type source = Literal["Hugging Face", "Kaggle"]
type view = Literal["table", "text", "fashion", "paired", "metadata", "jsonl", "parquet", "plain_text", "listing", "archive"]
type json_kind = Literal["string", "number", "boolean", "array", "object", "null"]

hf_base: str = "https://huggingface.co/datasets/"
kaggle_base: str = "https://www.kaggle.com/datasets/"


@dataclass(frozen=True)
class dataset:
    provider: source
    slug: str
    title: str
    license: str
    kind: view
    version: str
    files: tuple[str, ...] = ()
    text_field: str | None = None

    @property
    def address(self) -> str:
        return (hf_base if self.provider == "Hugging Face" else kaggle_base) + self.slug

    @property
    def edition_links(self) -> tuple[str, ...]:
        if self.provider == "Kaggle":
            return (f"{self.address}/versions/{self.version}",)
        return (f"{self.address}/tree/{self.version}", f"{self.address}/commit/{self.version}")


parquet_files: tuple[str, str] = ("flights_weather_recent_24mo.parquet", "airport_hourly_weather.parquet")

reviewed: tuple[dataset, ...] = (
    dataset("Hugging Face", "HuggingFaceTB/cosmopedia", "Cosmopedia", "apache-2.0",
            "text", "0ae6ec63f91742bd2d1eaef4f02232c55d719385", text_field="text"),
    dataset("Kaggle", "usdot/flight-delays", "2015 Flight Delays and Cancellations",
            "CC0: Public Domain", "table", "1", ("flights.csv",)),
    dataset("Hugging Face", "zalando-datasets/fashion_mnist", "Fashion-MNIST",
            "mit", "fashion", "531be5e2ccc9dba0c201ad3ae567a4f3d16ecdd2"),
    dataset("Kaggle", "zalando-research/fashionmnist", "Fashion-MNIST",
            "Other (specified in description)", "fashion", "4",
            ("fashion-mnist_train.csv", "fashion-mnist_test.csv")),
    dataset("Kaggle", "nicapotato/womens-ecommerce-clothing-reviews",
            "Women's E-Commerce Clothing Reviews", "CC0: Public Domain", "text",
            "1", ("Womens Clothing E-Commerce Reviews.csv",), "Review Text"),
    dataset("Hugging Face", "habibCSEBRUR/retail-product-vision-200gb", "Retail Product Vision",
            "cc-by-nc-4.0", "metadata", "305b05a56d87dadfc9741d9bb8ece50840e53508"),
    dataset("Hugging Face", "SIH/palmer-penguins", "Palmer Penguins", "cc0-1.0", "table",
            "e13dbb8b1feeec1416b0a3d949e2fa38ab74975a"),
    dataset("Hugging Face", "amirali1985/synthetic-shapes-3x6x7", "Synthetic Shapes", "mit", "paired",
            "647fb3e960bb51968464dc68694a35dfa467506b", text_field="text"),
    dataset("Kaggle", "ihelon/prompt2image", "Prompt2Image", "CC0: Public Domain", "paired", "3",
            ("prompts.csv",), "prompt"),
    dataset("Hugging Face", "nvidia/Nemotron-Math-Proofs-v1", "Nemotron Math Proofs", "cc-by-sa-4.0",
            "jsonl", "3b328da00f8d4884d350fb13ef55750426e990d1", ("data/lean.jsonl",), "problem"),
    dataset("Kaggle", "archlegend/udm-l3-mss", "UltraData Math L3 MSS", "Apache 2.0",
            "jsonl", "1", ("UDM-MSS.jsonl",), "text"),
    dataset("Hugging Face", "Arimancy/bts-flights-weather", "US Flights and Airport Weather", "cc-by-4.0",
            "parquet", "b6888c82f0036d6927687f8fabe492af11e3d49f", parquet_files),
    dataset("Kaggle", "arimancy/observed-weather-us-flights", "US Flights and Airport Weather",
            "Attribution 4.0 International (CC BY 4.0)", "parquet", "2", parquet_files),
    dataset("Hugging Face", "roneneldan/TinyStories", "TinyStories V2", "cdla-sharing-1.0",
            "plain_text", "f54c09fd23315a6f9c86f9dc80f725de7d8f9c64", ("TinyStoriesV2-GPT4-train.txt",), "text"),
    dataset("Kaggle", "ffatty/plain-text-wikipedia-simpleenglish", "Simple English Wikipedia", "CC BY-SA 4.0",
            "plain_text", "5", ("simplewiki_01_of_08.txt",), "text"),
)
# Reviewed editions have dedicated readers. Other links start with verified public metadata.
sources: dict[str, dataset] = {
    link: item for item in reviewed for link in (item.address, *item.edition_links)
}


def resolve_source(address: str) -> dataset | None:
    reviewed_item: dataset | None = sources.get(address)
    if reviewed_item:
        return reviewed_item

    # Extract identifiers only. Requests use a fixed provider API, never the input URL.
    provider: source
    base: str
    suffix: str
    if address.startswith(hf_base):
        provider, base, suffix = "Hugging Face", hf_base, r"(?:/(?:tree|commit)/([a-f0-9]{40}))?"
    elif address.startswith(kaggle_base):
        provider, base, suffix = "Kaggle", kaggle_base, r"(?:/versions/([1-9][0-9]{0,9}))?"
    else:
        return None
    component: str = r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,95}"
    match: re.Match[str] | None = re.fullmatch(rf"({component}/{component}){suffix}", address[len(base):])
    if not match:
        return None
    slug: str = match[1]
    if (".." in slug or "--" in slug or slug.lower().startswith("mosaic-demo/")
            or any(part.lower().endswith((".git", ".")) for part in slug.split("/"))
            or any(item.provider == provider and item.slug.lower() == slug.lower() for item in reviewed)):
        return None
    return dataset(provider, slug, slug.split("/")[1], "Unspecified", "listing", match[2] or "")


def unsupported_link(address: str) -> str:
    item: dataset
    for item in reviewed:
        prefixes: tuple[str, ...] = tuple(link.rsplit("/", 1)[0] + "/" for link in item.edition_links)
        if address.startswith(prefixes):
            edition: str = (f"version {item.version}" if item.provider == "Kaggle"
                            else f"revision {item.version[:8]}…")
            return (f"This edition is unavailable in MOSAIC. No data was loaded. "
                    f"To open the reviewed {edition}, select {item.title} under {item.provider} in Datasets.")
    return "Use a public Hugging Face or Kaggle dataset page, or choose a reviewed public dataset from Datasets."


class stopped(Exception):
    def __init__(self, reason: str, *, retryable: bool = False) -> None:
        super().__init__(reason)
        self.retryable: bool = retryable


class record(BaseModel):
    index: int
    cells: dict[str, str | None]
    value_types: dict[str, json_kind] | None = None
    shortened: list[str] = Field(default_factory=list)
    image_path: str | None = None
    thumbnail: str | None = None
    image_note: str | None = None
    width: int | None = None
    height: int | None = None


class parquet_selection(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    columns: list[Annotated[str, Field(min_length=1, max_length=160)]] = Field(min_length=1, max_length=4)
    start_row: int = Field(ge=1, le=2**53 - 1)
    row_count: int = Field(ge=1, le=100)

    @field_validator("columns")
    @classmethod
    def unique_names(cls, columns: list[str]) -> list[str]:
        if len(set(columns)) != len(columns):
            raise ValueError("Choose each column once.")
        return columns


type field_kind = Literal["text", "integer", "number", "boolean", "date", "timestamp"]


class parquet_details(BaseModel):
    fields: dict[str, field_kind]
    selection: parquet_selection
    group_count: int
    groups_read: list[int]
    index_bytes: int
    expanded_bytes: int


type text_format = Literal["csv", "tsv", "txt", "jsonl", "dat"]
type file_format = Literal[text_format, "parquet", "zip", "gzip", "image"]
type display_terms = Literal["cc0-1.0", "cc-by-4.0"]
type detected_kind = Literal[field_kind, "array", "object", "mixed", "empty"]


class listed_file(BaseModel):
    format: file_format | None = None
    reason: str | None = None
    name: str = Field(min_length=1, max_length=512)
    size: int = Field(ge=0, le=2**53 - 1, strict=True)


class file_listing(BaseModel):
    files: list[listed_file] = Field(max_length=100)
    partial: bool
    gallery: bool = False
    bundle: bool = False
    terms: display_terms | None = None
    attempted_part: str | None = None
    attempted_bytes: int = Field(default=0, ge=0)


bundle_part: str = "@bundle"
directory_limit: int = 256 * 1024
entry_limit: int = 2048


class zip_selection(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    name: str = Field(min_length=1, max_length=160)
    directory_id: str = Field(pattern=r"^[0-9a-f]{64}$")


class zip_member(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    size: int = Field(ge=0, lt=2**53)
    packed_bytes: int = Field(ge=0, lt=2**53)
    format: text_format | None = None
    reason: str | None = None


class zip_listing(BaseModel):
    directory_id: str = Field(pattern=r"^[0-9a-f]{64}$")
    members: list[zip_member] = Field(min_length=1, max_length=entry_limit)
    index_bytes: int = Field(gt=0, le=directory_limit + 52)
    attempted_member: str | None = None
    attempted_bytes: int = Field(default=0, ge=0)


class compression_details(BaseModel):
    method: Literal["zip", "gzip"]
    member: str = Field(min_length=1, max_length=160)
    format: text_format
    index_bytes: int = Field(ge=0, le=directory_limit + 8192)
    expanded_bytes: int = Field(gt=0, le=1024 * 1024)


gallery_part: str = "@images"


class image_details(BaseModel):
    mode: Literal["linked", "files"]
    field: str = Field(min_length=1, max_length=160)
    caption_field: str | None = None
    read_bytes: int = Field(default=0, ge=0, le=10 * 1024 * 1024)


class live_preview(BaseModel):
    example: Literal[False] = False
    source_url: str
    provider: source
    title: str
    license: str
    revision: str
    kind: view
    parts: list[str] = Field(default_factory=list)
    part: str | None = None
    text_field: str | None = None
    dataset_bytes: int | None = None
    file_bytes: int | None = None
    archive_bytes: int | None = None
    images: image_details | None = None
    archive: zip_listing | None = None
    compression: compression_details | None = None
    publisher_total: int | None = None
    read_bytes: int = Field(default=0, ge=0, le=10 * 1024 * 1024)
    sample_bytes: int = 0
    elapsed_ms: int = 0
    rows: list[record] = Field(default_factory=list, max_length=100)
    notice: str | None = None
    parquet: parquet_details | None = None
    listing: file_listing | None = None
    detected_fields: dict[str, detected_kind] | None = None


def new_result(item: dataset) -> live_preview:
    return live_preview(
        source_url=item.address, provider=item.provider, title=item.title,
        license="MIT · © 2017 Zalando SE" if item.kind == "fashion" else item.license,
        revision=item.version, kind=item.kind, text_field=item.text_field,
    )


def choose(result: live_preview, requested: str | None) -> bool:
    if requested is not None and requested not in result.parts:
        raise stopped("That selection is unavailable. Reopen the dataset to see current choices.")
    if requested is None and result.kind == "parquet" and parquet_files[0] in result.parts:
        requested = parquet_files[0]
    if requested is None and len(result.parts) == 1:
        requested = result.parts[0]
    result.part = requested
    return requested is not None
