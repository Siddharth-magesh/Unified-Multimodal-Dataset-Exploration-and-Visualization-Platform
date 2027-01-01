"""Parse a bounded, uncompressed JSON Lines prefix. Only LF proves a line ended."""

import json
from typing import NoReturn

from .catalog import json_kind, live_preview, record, stopped

jsonl_range: int = 256 * 1024
field_limit: int = 128
row_limit: int = 100


def unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields: dict[str, object] = {}
    name: str
    value: object
    for name, value in pairs:
        if name in fields:
            raise ValueError("Duplicate JSON field.")
        fields[name] = value
    return fields


def reject_constant(value: str) -> NoReturn:
    raise ValueError("Non-finite numbers are invalid in JSON.")


def cell(value: object) -> tuple[str | None, json_kind]:
    if value is None:
        return None, "null"
    if isinstance(value, str):
        return value, "string"
    # The table searches display strings. Preserve the JSON type separately.
    rendered: str = json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    if isinstance(value, bool):
        return rendered, "boolean"
    if isinstance(value, list):
        return rendered, "array"
    if isinstance(value, dict):
        return rendered, "object"
    return rendered, "number"


def parse_jsonl(prefix: bytes) -> list[record]:
    if len(prefix) > jsonl_range:
        raise stopped("The JSONL sample exceeds the byte limit.")
    rows: list[record] = []
    names: set[str] = set()
    offset: int = 0
    while len(rows) < row_limit:
        end: int = prefix.find(b"\n", offset)
        if end < 0:
            break  # The range may end inside a value or even a UTF-8 character.
        line: bytes = prefix[offset:end]
        offset = end + 1
        try:
            raw: object = json.loads(line.decode("utf-8"), object_pairs_hook=unique_fields,
                                     parse_constant=reject_constant)
            if not isinstance(raw, dict):
                raise ValueError("A JSONL record must be an object.")
            names.update(raw)
            if len(names) > field_limit:
                raise stopped("This preview exceeds the limit of 128 distinct JSONL fields.")
            fields: dict[str, str | None] = {}
            kinds: dict[str, json_kind] = {}
            key: str
            value: object
            for key, value in raw.items():
                if not key.strip() or len(key) > 160 or key == "__proto__" or not key.isprintable():
                    raise ValueError("Unsupported JSON field name.")
                display: str | None
                kind: json_kind
                display, kind = cell(value)
                if display is not None:
                    display.encode("utf-8")  # Reject unpaired escaped surrogates before serialization.
                fields[key] = display
                kinds[key] = kind
        except (ValueError, RecursionError) as exc:
            raise stopped(f"JSONL line {len(rows) + 1} is invalid or unsupported. "
                          "Each line must contain one UTF-8 object with unique field names.") from exc
        rows.append(record(index=len(rows), cells=fields, value_types=kinds))
    if not rows:
        raise stopped("No complete JSONL record fit in the preview. No further bytes were requested.")
    return rows


def set_jsonl_sample(result: live_preview, prefix: bytes) -> None:
    rows: list[record] = parse_jsonl(prefix)
    if not result.text_field or not any(
        row.value_types and row.value_types.get(result.text_field) == "string" for row in rows
    ):
        raise stopped("The reviewed JSONL text field is unavailable. The source needs review.")
    result.sample_bytes = len(prefix)
    result.rows = rows
    result.notice = ("JSONL · First 256 KiB of the file. Only complete lines are shown, "
                     "up to 100 records. The whole file was not checked.")
