"""Check a bounded ZIP directory and each selected local header before reading any payload."""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
import stat
import struct

from .catalog import (bundle_part, directory_limit, entry_limit, listed_file, live_preview,
                      stopped, zip_listing, zip_member)
from .eligibility import classify_file, private_value

type fetch_bytes = Callable[[int, int], bytes]
max_header: int = 4096
zip64_marker: int = 0xFFFFFFFF


@dataclass(frozen=True)
class entry:
    name: str
    header: bytes
    offset: int
    packed: int
    unpacked: int
    folder: bool


def zip_sizes(header: bytes, offset: int, extra: bytes) -> tuple[int, int]:
    """Kaggle commonly uses ZIP64 size fields even when the archive is small."""
    packed: int
    unpacked: int
    packed, unpacked = struct.unpack_from("<II", header, offset)
    sizes: bytes | None = None
    while extra:
        if len(extra) < 4:
            raise stopped("Incomplete ZIP extra field.")
        tag: int
        length: int
        tag, length = struct.unpack_from("<HH", extra)
        if 4 + length > len(extra) or tag in (0x7075, 0x9901):
            raise stopped("Unsupported ZIP name override, encryption or extra field.")
        if tag == 1:
            if sizes is not None:
                raise stopped("Ambiguous ZIP64 sizes.")
            sizes = extra[4:4 + length]
        extra = extra[4 + length:]
    expected: int = 8 * ((unpacked == zip64_marker) + (packed == zip64_marker))
    if len(sizes or b"") != expected:
        raise stopped("The ZIP64 sizes could not be verified.")
    if sizes:
        if unpacked == zip64_marker:
            unpacked = int.from_bytes(sizes[:8], "little")
        if packed == zip64_marker:
            packed = int.from_bytes(sizes[-8:], "little")
    if max(packed, unpacked) >= 2**53:
        raise stopped("The ZIP member size is outside the supported range.")
    return packed, unpacked


def parse_entry(raw: bytes) -> entry:
    flags: int
    method: int
    flags, method = struct.unpack_from("<HH", raw, 8)
    if flags & ~0x0806 or (method == 0 and flags & 6):
        raise stopped("Encrypted or streamed ZIP entries are unsupported.")
    name_length: int = int.from_bytes(raw[28:30], "little")
    name: str = raw[46:46 + name_length].decode("utf-8" if flags & 0x800 else "ascii")
    folder: bool = name.endswith("/")
    attributes: int = int.from_bytes(raw[38:42], "little")
    if (not name.isprintable() or private_value.search(name) or any(mark in name for mark in "\\:%?#")
            or any(part in ("", ".", "..") or part.endswith((" ", ".")) for part in name.removesuffix("/").split("/"))
            or (attributes & 0x10 and not folder)
            or stat.S_IFMT(attributes >> 16) not in (0, stat.S_IFDIR if folder else stat.S_IFREG)):
        raise stopped("The ZIP contains an unsafe path, link or special file.")
    packed: int
    unpacked: int
    packed, unpacked = zip_sizes(raw, 20, raw[46 + name_length:])
    if (folder and unpacked) or (method == 0 and packed != unpacked):
        raise stopped("Inconsistent ZIP entry sizes.")
    return entry(name, raw, int.from_bytes(raw[42:46], "little"), packed, unpacked, folder)


def read_directory(fetch: fetch_bytes, size: int, *, wrapped: bool) -> tuple[list[entry], int, str]:
    if size < 104:
        raise stopped("This ZIP is too small for a partial preview.")
    end: bytes = fetch(size - 22, 22)
    count: int
    length: int
    start: int
    count, length, start = struct.unpack_from("<HII", end, 10)
    if (end[:8] != b"PK\x05\x06" + bytes(4) or end[20:] != bytes(2)
            or count != int.from_bytes(end[8:10], "little") or (wrapped and count != 1)):
        raise stopped("The ZIP end record, volume count or file count is unsupported.")
    if not 1 <= count <= entry_limit or not 47 * count <= length <= directory_limit:
        raise stopped("The ZIP directory must fit 256 KiB and contain 1 to 2,048 entries.")
    if start <= 30 or start + length != size - 22:
        raise stopped("The ZIP directory location is invalid.")
    directory: bytes = fetch(start, length)
    entries: list[entry] = []
    names: set[str] = set()
    cursor: int = 0
    for _ in range(count):
        head: bytes = directory[cursor:cursor + 46]
        if len(head) != 46 or head[:4] != b"PK\x01\x02" or head[32:36] != bytes(4):
            raise stopped("The ZIP directory is incomplete or contains comments or split volumes.")
        name_length: int
        extra_length: int
        name_length, extra_length = struct.unpack_from("<HH", head, 28)
        width: int = 46 + name_length + extra_length
        if not 0 < name_length <= 160 or width > max_header or cursor + width > length:
            raise stopped("A ZIP directory entry is too large or incomplete.")
        item: entry = parse_entry(directory[cursor:cursor + width])
        normalized: str = item.name.removesuffix("/").casefold()
        if normalized in names:
            raise stopped("Duplicate ZIP paths make the selection ambiguous.")
        names.add(normalized)
        entries.append(item)
        cursor += width
    entries.sort(key=lambda value: value.offset)
    if cursor != length or entries[0].offset != 0:
        raise stopped("Unexpected data around the ZIP directory.")
    # A supported entry is exactly one header followed by its declared payload.
    index: int
    for index, item in enumerate(entries):
        boundary: int = entries[index + 1].offset if index + 1 < count else start
        header_bytes: int = boundary - item.offset - item.packed
        if not 30 + int.from_bytes(item.header[28:30], "little") <= header_bytes <= max_header:
            raise stopped("The ZIP entry positions overlap or leave an unsupported gap.")
    return entries, start, sha256(directory + end).hexdigest()


def describe_archive(result: live_preview, entries: list[entry], directory_id: str, index_bytes: int) -> zip_listing:
    if not result.listing or not result.listing.terms:
        raise stopped("The ZIP requires verified display terms.")
    original: dict[str, listed_file] = {f.name: f for f in result.listing.files} if result.part == bundle_part else {}
    members: list[zip_member] = []
    item: entry
    for item in entries:
        if item.folder:
            continue
        file: listed_file = listed_file(name=item.name, size=item.unpacked)
        classify_file(file, result.listing.terms, {}, inside_zip=True)
        if result.part == bundle_part:
            source: listed_file | None = original.pop(item.name, None)
            if source is None or file.size != source.size:
                raise stopped("The Kaggle ZIP differs from this edition’s public file list.")
            file.reason = source.reason or file.reason
        if file.format in ("zip", "gzip"):
            file.reason = "Nested archive"
        elif file.format not in ("csv", "tsv", "jsonl", "txt", "dat"):
            file.reason = file.reason or "Unsupported inside ZIP"
        elif item.header[10:12] not in (b"\x00\x00", b"\x08\x00"):
            file.reason = "Unsupported compression"
        elif item.packed < 4 or item.unpacked < 4:
            file.reason = "Too small for a partial read"
        members.append(zip_member(name=file.name, size=file.size, packed_bytes=item.packed,
                                  format=None if file.reason else file.format, reason=file.reason))
    if original or not members:
        raise stopped("The ZIP has no files or its listing is incomplete.")
    return zip_listing(members=members, directory_id=directory_id, index_bytes=index_bytes)


def payload_offset(fetch: fetch_bytes, item: entry, boundary: int, first: bytes | None) -> int:
    local: bytes = first if first and item.offset == 0 else fetch(item.offset, 30)
    name_length: int
    extra_length: int
    name_length, extra_length = struct.unpack_from("<HH", local, 26)
    length: int = 30 + name_length + extra_length
    if (local[:4] != b"PK\x03\x04" or item.header[8:20] != local[6:18]
            or local[26:28] != item.header[28:30] or length > max_header
            or item.offset + length + item.packed != boundary):
        raise stopped("The ZIP headers disagree about the selected file or its position.")
    rest: bytes = fetch(item.offset + 30, length - 30)
    if (rest[:name_length] != item.header[46:46 + name_length]
            or zip_sizes(local, 18, rest[name_length:]) != (item.packed, item.unpacked)):
        raise stopped("The ZIP name or sizes changed between headers.")
    return item.offset + length
