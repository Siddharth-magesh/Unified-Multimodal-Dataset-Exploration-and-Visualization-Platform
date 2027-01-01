"""Bound traffic across metadata, sample data and image requests in one preview."""

import json
import re
from time import monotonic
from typing import Any

import httpx

from .catalog import stopped
from .eligibility import image_limit

max_bytes: int = 10 * 1024 * 1024
range_size: int = 64 * 1024
allowed_hosts: frozenset[str] = frozenset({
    "www.kaggle.com", "storage.googleapis.com", "huggingface.co", "datasets-server.huggingface.co",
})


def hub_file_redirect(response: httpx.Response, version: str | None, size: int | None) -> httpx.URL:
    """Bind the single storage redirect to the requested Hub revision and object."""
    target: httpx.URL = httpx.URL(response.headers.get("location", ""))
    # Small Git files use a same-site cache with a URL-encoded path.
    source: str = response.request.url.path
    prefix: str
    marker: str
    filename: str
    prefix, marker, filename = source.partition(f"/resolve/{version}/")
    if (version and marker and filename and target.path == f"/api/resolve-cache{prefix}/{version}/{filename}"
            and target.host in ("", "huggingface.co") and target.scheme in ("", "https")
            and target.port is None and not target.userinfo and not target.fragment
            and response.headers.get("x-repo-commit") == version
            and response.headers.get("x-linked-size") == str(size)):
        return httpx.URL("https://huggingface.co").copy_with(raw_path=target.raw_path)
    object_id: str = response.headers.get("x-xet-hash", "")
    if (not version or response.headers.get("x-repo-commit") != version
            or response.headers.get("x-linked-size") != str(size)
            or not re.fullmatch(r"[a-f0-9]{64}", object_id)
            or target.scheme != "https" or target.host != "us.aws.cdn.hf.co"
            or target.port is not None or target.userinfo or target.fragment
            or not re.fullmatch(rf"/xet-bridge-us/[a-f0-9]{{24}}/{object_id}", target.path)):
        raise stopped("The Hub file destination, size or revision could not be verified.")
    return target


class wrapped_file(stopped):
    """The pinned download offers a specific ZIP instead of the listed file."""


def kaggle_destination(target: httpx.URL, source: httpx.URL, dataset_id: int, archive: bool) -> bool:
    """Kaggle provides the internal version ID only in its pinned download redirect."""
    if re.fullmatch(r"/api/v1/datasets/download/[\w.-]+/[\w.-]+", source.path):
        return archive and bool(re.fullmatch(
            rf"/kaggle-data-sets/{dataset_id}/[1-9][0-9]*/bundle/archive\.zip", target.path
        ))
    filename: str = source.path.split("/download/", 1)[-1].split("/", 2)[-1]
    wrapper: str = rf"/kaggle-data-sets/{dataset_id}/[1-9][0-9]*/compressed/{re.escape(filename)}\.zip"
    if re.fullmatch(wrapper, target.path):
        if not archive:
            raise wrapped_file("Kaggle wrapped this file in a ZIP that cannot be previewed in this format.")
        return True
    return not archive and bool(re.fullmatch(
        rf"/kagglesdsdata/datasets/{dataset_id}/[1-9][0-9]*/{re.escape(filename)}", target.path
    ))


class transfer:
    def __init__(self, client: httpx.Client, deadline: float) -> None:
        self.client: httpx.Client = client
        self.deadline: float = deadline
        self.total: int = 0
        self.archive_bytes: int | None = None
        self.file_identity: tuple[str, str, str] | None = None

    def remaining(self) -> float:
        left: float = self.deadline - monotonic()
        if left <= 0:
            raise stopped("The preview reached its time limit.", retryable=True)
        return left

    def fetch(self, url: str, limit: int, *, archive: bool = False,
              revision: str | None = None, image: bool = False,
              storage_path: str | None = None, range_total: int | None = None,
              start: int = 0, kaggle_id: int | None = None,
              listed_image: bool = False) -> bytes:
        target: httpx.URL = httpx.URL(url)
        if (target.scheme != "https" or target.host not in allowed_hosts
                or target.port is not None or target.userinfo or target.fragment):
            raise stopped("The provider returned an unsupported destination.")
        if image and (target.host != "datasets-server.huggingface.co"
                      or not target.path.startswith("/assets/")):
            raise stopped("Image destination unavailable.")
        headers: dict[str, str] = {"Accept-Encoding": "identity", "User-Agent": "MOSAIC/0.1"}
        partial: bool = archive or range_total is not None
        hub_file: bool = target.host == "huggingface.co" and (range_total is not None or listed_image)
        if listed_image and (partial or storage_path or image or start or limit > image_limit
                             or not ((hub_file and revision and not kaggle_id) or (kaggle_id and not revision))):
            raise stopped("The listed image source or size could not be verified.")
        kaggle_file: bool = kaggle_id is not None
        if archive and not kaggle_file:
            raise stopped("A provider ZIP requires a verified Kaggle dataset ID.")
        if kaggle_file and (target.host != "www.kaggle.com" or not (range_total or archive or listed_image)):
            raise stopped("The Kaggle file request could not be verified.")
        if limit <= 0 or ((partial or listed_image) and limit > max_bytes - self.total):
            raise stopped("The request exceeds the preview byte limit.")
        if start < 0 or (start and (range_total is None or start + limit > range_total)):
            raise stopped("The requested byte range is outside the file.")
        if range_total is not None and range_total <= limit:
            raise stopped("Full file downloads are disabled. The file must exceed the preview range.")
        if partial:
            headers["Range"] = f"bytes={start}-{start + limit - 1}"
        # Indexes and ZIPs must be partial. Only an exact, listed image can be read whole.
        redirects: int
        for redirects in range(2):
            self.client.cookies.clear()
            # Leave time to return the records when a thumbnail is slow.
            timeout: float = self.remaining()
            if listed_image:
                if timeout < 1:
                    raise stopped("Not loaded · time limit")
                timeout = min(2.0, timeout - 0.8)
            with self.client.stream("GET", target, headers=headers, follow_redirects=False,
                                    timeout=timeout) as response:
                status: int = response.status_code
                if hub_file and response.is_redirect and redirects == 0:
                    target = hub_file_redirect(response, revision, limit if listed_image else range_total)
                    continue
                if (storage_path or kaggle_file) and response.is_redirect and redirects == 0:
                    source: httpx.URL = target
                    target = httpx.URL(response.headers.get("location", ""))
                    if (target.scheme != "https" or target.host != "storage.googleapis.com"
                            or target.port is not None or target.userinfo or target.fragment
                            or (not kaggle_destination(target, source, kaggle_id, archive) if kaggle_id is not None else
                                target.path != storage_path)):
                        if kaggle_file:
                            raise stopped("Kaggle did not confirm the destination for this dataset and file.")
                        raise stopped("The download destination is outside Kaggle storage.")
                    continue
                if status in (401, 403):
                    raise stopped("The provider requires permission. Use the source page for access.")
                if status == 429 or status >= 500:
                    raise stopped("The provider is busy. Try again later.", retryable=True)
                if response.headers.get("content-encoding", "identity").lower() != "identity":
                    raise stopped("Unexpected transfer encoding. The preview stopped safely.")
                if (storage_path or hub_file or kaggle_file) and redirects != 1:
                    raise stopped("The provider did not confirm the selected file.")
                if hub_file and target.host == "huggingface.co" and response.headers.get("x-repo-commit") != revision:
                    raise stopped("The Hub cache returned a different revision.")
                if partial:
                    total: int = self.check_range(response, limit, start)
                    if range_total is not None and total != range_total:
                        raise stopped("The size of the selected file changed.")
                    if archive and (total >= 2**53 or self.archive_bytes not in (None, total)):
                        raise stopped("The ZIP archive size could not be verified.")
                    if range_total is not None or archive:
                        # The storage path identifies the reviewed object. Never retain signed query parameters.
                        identity: tuple[str, str, str] = (target.host, target.path, response.headers.get("etag", ""))
                        if self.file_identity is not None and self.file_identity != identity:
                            raise stopped("The provider changed files during the preview.")
                        self.file_identity = identity
                    if archive:
                        self.archive_bytes = total
                elif status != 200:
                    raise stopped("This public preview is currently unavailable.")
                if revision and not hub_file and response.headers.get("x-revision") != revision:
                    raise stopped("The viewer revision changed. No rows from another version were used.")
                allowed: int = min(limit, max_bytes - self.total)
                size: str | None = response.headers.get("content-length")
                if listed_image and (response.headers.get("content-range") or
                                     (size is not None and size != str(limit))):
                    raise stopped("The listed image size changed.")
                if allowed <= 0 or (size is not None and (not size.isdigit() or int(size) > allowed)):
                    raise stopped("The response exceeds the preview byte limit.")
                body: bytearray = bytearray()
                chunk: bytes
                for chunk in response.iter_raw():
                    self.total += len(chunk)
                    if self.remaining() < 0.75 and listed_image:
                        raise stopped("Not loaded · time limit")
                    if len(body) + len(chunk) > allowed:
                        raise stopped("The stream exceeded its preview limit.")
                    body.extend(chunk)
                if (partial or storage_path or listed_image) and len(body) != limit:
                    raise stopped("The provider returned an incomplete file or byte range.")
                return bytes(body)
        raise stopped("Too many redirects.")

    @staticmethod
    def check_range(response: httpx.Response, length: int, start: int = 0) -> int:
        match: re.Match[str] | None = re.fullmatch(
            rf"bytes {start}-{start + length - 1}/([0-9]+)", response.headers.get("content-range", "")
        )
        if (response.status_code != 206 or not match or int(match[1]) <= length
                or response.headers.get("content-length") != str(length)):
            raise stopped("The provider did not confirm a partial file. No full download was accepted.")
        return int(match[1])

    def metadata(self, url: str, *, revision: str | None = None,
                 limit: int = 512 * 1024) -> dict[str, Any]:
        raw: bytes = self.fetch(url, limit, revision=revision)
        value: object = json.loads(raw)
        if not isinstance(value, dict):
            raise stopped("The provider returned an invalid response.")
        return value
