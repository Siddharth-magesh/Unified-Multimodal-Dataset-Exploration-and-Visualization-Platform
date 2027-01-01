"""Read one text member through disjoint ranges. No archive or extracted file reaches disk."""

import zlib

from .catalog import (bundle_part, compression_details, listed_file, live_preview, stopped,
                      text_format, zip_member, zip_selection)
from .eligibility import classify_file
from .jsonl import jsonl_range
from .transport import range_size, transfer
from .zip_index import describe_archive, entry, max_header, payload_offset, read_directory


def member_format(result: live_preview, name: str, size: int, wrapped: bool) -> text_format:
    if not name or len(name) > 160:
        raise stopped("The archive member name is unavailable or too long.")
    if wrapped and (name != result.part or size != result.file_bytes):
        raise stopped("The ZIP member does not match the selected file name and size.")
    if not result.listing:
        # Only reviewed Kaggle CSV files can enter without a public listing.
        if wrapped and name.endswith(".csv"):
            return "csv"
        raise stopped("The compressed file needs a source review.")
    member: listed_file = listed_file(name=name, size=size)
    classify_file(member, result.listing.terms, {})
    if member.reason or member.format not in ("csv", "tsv", "txt", "jsonl"):
        raise stopped("Choose a single eligible CSV, TSV, JSONL or text file. Nested archives are unsupported.")
    return member.format


def output_limit(result: live_preview, kind: text_format) -> int:
    if not result.listing:
        return 1024 * 1024  # The reviewed pixel tables need more bytes per row.
    return jsonl_range if kind == "jsonl" else range_size


def expand(data: bytes, limit: int, *, gzip: bool = False, stored: bool = False) -> bytes:
    if stored:
        prefix: bytes = data[:limit]
    else:
        try:
            decoder = zlib.decompressobj(16 + zlib.MAX_WBITS if gzip else -zlib.MAX_WBITS)
            # Never flush or ask the decoder to process the remainder of a large output.
            prefix = decoder.decompress(data, limit)
        except zlib.error as exc:
            raise stopped("The compressed data is invalid or unsupported.") from exc
        if decoder.eof:
            raise stopped("The compressed stream ended inside a partial read. Check the archive layout.")
    if not prefix:
        raise stopped("No text fit inside the compressed preview.")
    if (prefix.startswith((b"PK\x03\x04", b"PK\x05\x06", b"\x1f\x8b", b"BZh", b"\xfd7zXZ\x00"))
            or prefix[257:262] == b"ustar"):
        raise stopped("Nested archives cannot be previewed.")
    return prefix


def gzip_prefix(result: live_preview, data: bytes) -> bytes:
    if not result.part or not result.file_bytes or len(data) < 10 or data[:3] != b"\x1f\x8b\x08":
        raise stopped("The selected file has no valid GZIP header.")
    member: str = result.part.rsplit(".", 1)[0].rsplit("/", 1)[-1]
    kind: text_format = member_format(result, member, result.file_bytes, False)
    flags: int = data[3]
    if flags & 0xe0:
        raise stopped("Unsupported GZIP header flags.")
    # If the stream carries a name, it must confirm the listed data file.
    if flags & 8:
        start: int = 10
        if flags & 4:
            start = 12 + int.from_bytes(data[10:12], "little")
        end: int = data.find(b"\0", start, max_header)
        if end < 0 or data[start:end] != member.encode("utf-8"):
            raise stopped("The GZIP name does not match the listed file.")
    prefix: bytes = expand(data, output_limit(result, kind), gzip=True)
    result.archive_bytes = result.file_bytes
    result.sample_bytes = len(data)
    result.compression = compression_details(method="gzip", member=member, format=kind,
                                             index_bytes=0, expanded_bytes=len(prefix))
    return prefix


def read_zip(result: live_preview, traffic: transfer, path: str, kaggle_id: int | None,
             *, wrapped: bool, member: zip_selection | None = None) -> bytes | None:
    bundle: bool = result.part == bundle_part
    provider_zip: bool = wrapped or bundle
    size: int | None = None if provider_zip else result.file_bytes
    if (provider_zip and not kaggle_id) or (not provider_zip and not size) or (wrapped and member):
        raise stopped("The ZIP source could not be verified.")

    def fetch(offset: int, length: int) -> bytes:
        return traffic.fetch(path, length, archive=provider_zip, range_total=size, start=offset,
                             kaggle_id=kaggle_id, revision=None if kaggle_id else result.revision)

    before: int = traffic.total
    # Provider-generated ZIPs do not publish a size before the first range.
    first: bytes | None = fetch(0, 30) if provider_zip else None
    if provider_zip:
        size = traffic.archive_bytes
    if not size or (first and first[:4] != b"PK\x03\x04"):
        raise stopped("The provider did not confirm a ZIP header and size.")
    entries: list[entry]
    start: int
    directory_id: str
    entries, start, directory_id = read_directory(fetch, size, wrapped=wrapped)
    result.archive_bytes = size
    if bundle:
        result.file_bytes = size
    index: int = 0
    kind: text_format
    if len(entries) > 1 or bundle:
        result.archive = describe_archive(result, entries, directory_id, traffic.total - before)
        if member is None:
            result.kind = "archive"
            result.notice = ("Choose a file inside the ZIP. Only the directory and required headers were read."
                             if any(m.format for m in result.archive.members)
                             else "No file in this ZIP can be previewed. See the reasons in the list.")
            return None
        if member.directory_id != directory_id:
            raise stopped("The ZIP directory changed. Reopen the archive to review its contents.")
        selected: zip_member | None = next((m for m in result.archive.members if m.name == member.name), None)
        if not selected or not selected.format or selected.reason:
            raise stopped("Choose a supported file from this ZIP directory.")
        kind = selected.format
        index = next(i for i, item in enumerate(entries) if item.name == selected.name)
    else:
        if member or entries[0].folder or entries[0].packed < 4 or entries[0].unpacked < 4:
            raise stopped("The requested ZIP file is no longer available for partial reading.")
        kind = member_format(result, entries[0].name, entries[0].unpacked, wrapped)

    item: entry = entries[index]
    if item.header[10:12] not in (b"\x00\x00", b"\x08\x00"):
        raise stopped("Unsupported ZIP compression.")
    boundary: int = entries[index + 1].offset if index + 1 < len(entries) else start
    offset: int = payload_offset(fetch, item, boundary, first)
    index_bytes: int = traffic.total - before
    data: bytes = fetch(offset, min(range_size, item.packed // 2))
    prefix: bytes = expand(data, min(output_limit(result, kind), item.unpacked // 2),
                           stored=item.header[10:12] == b"\x00\x00")
    result.sample_bytes = len(data)
    result.compression = compression_details(method="zip", member=item.name, format=kind,
                                             index_bytes=index_bytes, expanded_bytes=len(prefix))
    return prefix
