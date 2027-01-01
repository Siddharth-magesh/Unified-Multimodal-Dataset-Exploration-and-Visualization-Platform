"""Verify identity and display terms before offering a public file sample."""

import re
from typing import Any
from urllib.parse import quote

from .automatic import preview_member
from .catalog import (dataset, display_terms, file_listing, listed_file, live_preview,
                      new_result, parquet_selection, stopped, zip_selection)
from .eligibility import classify_file, image_formats, permission
from .kaggle import api_root
from .transport import transfer


def license_label(value: object) -> str:
    if isinstance(value, list) and all(isinstance(label, str) for label in value):
        value = ", ".join(value)
    if isinstance(value, str) and value.strip() and len(value) <= 160 and value.isprintable():
        return value
    return "Unspecified"


def size_in_bytes(value: object) -> int:
    if isinstance(value, str) and re.fullmatch(r"[0-9]{1,16}", value):
        value = int(value)
    if type(value) is not int or not 0 <= value < 2**53:
        raise stopped("A file size could not be verified.")
    return value


def verify_version(item: dataset, revision: str) -> None:
    pattern: str = r"[a-f0-9]{40}" if item.provider == "Hugging Face" else r"[1-9][0-9]{0,9}"
    if not re.fullmatch(pattern, revision) or (item.version and item.version != revision):
        raise stopped("That edition is unavailable. Open the public dataset page to inspect its current listing.")


def kaggle_entries(traffic: transfer, item: dataset, revision: str,
                   inspect_images: bool) -> tuple[list[dict[str, Any]], bool]:
    # A table can follow several hundred images in provider order.
    base: str = f"{api_root}list/{item.slug}?datasetVersionNumber={revision}"
    if inspect_images:
        base += "&pageSize=200"
    url: str = base
    before: int = traffic.total
    entries: list[dict[str, Any]] = []
    tokens: set[str] = set()
    for _ in range(5):
        available: int = 512 * 1024 - (traffic.total - before)
        if tokens and (available < 100 * 1024 or traffic.remaining() < 4):
            break
        page: dict[str, Any] = traffic.metadata(url, limit=available)
        batch: object = page.get("datasetFiles")
        if (page.get("errorMessage") or page.get("hasErrorMessage")
                or not isinstance(batch, list) or len(batch) > 200):
            raise stopped("The provider could not confirm this file list.")
        entries.extend(batch)
        token: object = page.get("nextPageToken")
        if not token and not page.get("hasNextPageToken"):
            return entries, False
        if (not inspect_images or not isinstance(token, str) or not 0 < len(token) <= 2048
                or token in tokens or not token.isascii() or not batch
                or not any(entry["name"].rpartition(".")[2].lower() in image_formats for entry in entries)):
            break
        tokens.add(token)
        url = f"{base}&pageToken={quote(token, safe='')}"
    return entries, True


def read_listing(item: dataset, traffic: transfer, part: str | None = None,
                 selection: parquet_selection | None = None, member: zip_selection | None = None) -> live_preview:
    if member and (not part or not item.version or selection):
        raise stopped("Select a ZIP from a verified edition before choosing its contents.")
    if (part is not None or selection) and not item.version:
        raise stopped("Choose a file from a verified dataset edition.")
    kaggle_id: int | None = None
    result: live_preview = new_result(item)
    metadata: dict[str, Any]
    entries: list[dict[str, Any]]
    more: bool = False
    hub: bool = item.provider == "Hugging Face"
    if hub:
        metadata = traffic.metadata(f"https://huggingface.co/api/datasets/{item.slug}?blobs=true")
        if (metadata.get("id") != item.slug or metadata.get("private") is not False
                or metadata.get("gated") is not False or metadata.get("disabled") is not False):
            raise stopped("The public Hugging Face listing could not be verified. Check access at the source.")
        result.revision = str(metadata.get("sha", ""))
        verify_version(item, result.revision)
        result.license = license_label((metadata.get("cardData") or {}).get("license"))
        entries = metadata["siblings"]
    else:
        metadata = traffic.metadata(f"{api_root}view/{item.slug}")
        if (metadata.get("ref") != item.slug or metadata.get("isPrivate") is not False
                or metadata.get("isRestricted") or metadata.get("requiresConsent")):
            raise stopped("The public Kaggle listing could not be verified. Check access at the source.")
        result.revision = str(metadata.get("currentVersionNumber", ""))
        verify_version(item, result.revision)
        result.license = license_label(metadata.get("licenseName"))
        if type(metadata.get("id")) is int and 0 < metadata["id"] < 2**53:
            kaggle_id = metadata["id"]
        result.dataset_bytes = size_in_bytes(metadata.get("totalBytes"))
        entries, more = kaggle_entries(traffic, item, result.revision,
                                       bool(kaggle_id and permission(metadata, result.license)[0]))

    if not isinstance(entries, list):
        raise stopped("The public file list could not be verified.")
    terms: display_terms | None
    reason: str
    terms, reason = permission(metadata, result.license)
    if not hub and not kaggle_id and terms:
        terms, reason = None, "The Kaggle dataset ID could not be verified."
    inventory: dict[str, listed_file] = {}
    total: int = 0
    entry: dict[str, Any]
    for entry in entries:
        name: str = entry["rfilename" if hub else "name"]
        if (not isinstance(name, str) or not name.isprintable() or not name.strip() or name in inventory
                or any(mark in name for mark in ("?", "#", "://"))):
            raise stopped("The public file names could not be verified.")
        size: int = size_in_bytes(entry["size" if hub else "totalBytes"])
        total += size
        file: listed_file = listed_file(name=name, size=size)
        classify_file(file, terms, entry)
        inventory[name] = file
    if hub:
        result.dataset_bytes = size_in_bytes(total)
    files: list[listed_file] = list(inventory.values())
    if len(files) > 100 and any(f.format == "image" for f in files):
        # Retain record choices ahead of images, preserving order within each group.
        files.sort(key=lambda f: (bool(f.reason), f.format == "image"))
    visible: list[listed_file] = files[:100]
    gallery: bool = any(f.format == "image" and not f.reason for f in visible)
    partial: bool = more or len(files) > 100
    bundle: bool = (not hub and bool(terms) and not partial
                    and sum(f.format in ("csv", "tsv", "txt", "jsonl") and not f.reason for f in files) >= 2)
    result.listing = file_listing(files=visible, partial=partial, terms=terms, gallery=gallery, bundle=bundle)
    result.notice = reason or "No eligible file found. Look for CSV, TSV, JSONL, TXT, Parquet, ZIP, GZIP or images."
    return preview_member(item, result, traffic, kaggle_id, part, selection, inventory, member)
