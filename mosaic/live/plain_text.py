"""Preview an initial byte range of a UTF-8 text file without inventing lines."""

from codecs import BOM_UTF8

from .catalog import live_preview, record, stopped
from .transport import range_size


def parse_lines(prefix: bytes) -> list[record]:
    if len(prefix) > range_size:
        raise stopped("The plain-text preview exceeds its byte limit.")
    rows: list[record] = []
    start: int = len(BOM_UTF8) if prefix.startswith(BOM_UTF8) else 0
    while len(rows) < 100:
        end: int = prefix.find(b"\n", start)
        if end == -1:
            break  # The range can end inside a character or between CR and LF.
        raw: bytes = prefix[start:end].removesuffix(b"\r")
        start = end + 1
        try:
            value: str = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise stopped(f"Line {len(rows) + 1} is not valid UTF-8. Choose a UTF-8 text file.") from exc
        if any((ord(char) < 32 and char != "\t") or 127 <= ord(char) <= 159 for char in value):
            raise stopped(f"Line {len(rows) + 1} contains unsupported control characters. "
                          "Choose a plain-text file with LF or CRLF line endings.")
        rows.append(record(index=len(rows), cells={"text": value}))
    if not rows:
        raise stopped("No complete line fit in the preview range. The preview needs UTF-8 text with LF or CRLF line endings.")
    return rows


def set_plain_sample(result: live_preview, prefix: bytes) -> None:
    result.rows = parse_lines(prefix)
    result.sample_bytes = len(prefix)
    result.notice = ("Plain text · First 64 KiB. Each record is a complete line, including blank lines. "
                     "Line breaks are excluded from character counts. The total line count is unknown.")
