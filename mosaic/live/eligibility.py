"""Conservative display policy for public files without an individual source review."""

from collections.abc import Iterable
import json
import re
from typing import Any

from .catalog import display_terms, file_format, listed_file, record, stopped

image_fields: frozenset[str] = frozenset({
    "image", "image path", "image file", "image filename", "image file name", "picture", "photo",
    "img", "img path", "img file", "file name", "filename", "filepath", "filepaths", "file path", "path", "file",
})
caption_fields: tuple[str, ...] = (
    "caption", "description", "title", "text", "prompt", "label", "labels", "class", "class name",
    "shape", "scene", "category", "name",
)
image_limit: int = 600 * 1024
image_formats: dict[str, str] = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG", "webp": "WEBP"}
formats: dict[str, file_format] = {
    **dict.fromkeys(image_formats, "image"),
    "zip": "zip", "gz": "gzip", "gzip": "gzip",
    "txt": "txt", "csv": "csv", "tsv": "tsv", "jsonl": "jsonl", "ndjson": "jsonl", "parquet": "parquet",
}
licenses: dict[str, display_terms] = {
    "cc0-1.0": "cc0-1.0", "cc0: public domain": "cc0-1.0",
    "cc-by-4.0": "cc-by-4.0", "attribution 4.0 international (cc by 4.0)": "cc-by-4.0",
    "cc by 4.0": "cc-by-4.0",
}
sensitive: re.Pattern[str] = re.compile(
    r"\b(?:personal data|personally identifiable|pii|sensitive|patients?|medical|clinical|"
    r"health records?|biometrics?|faces?|facial|portraits?|selfies?|minors?|children|phone numbers?|"
    r"e ?mails?|passwords?|secrets?|"
    r"credentials?|resumes?|private messages?|nsfw|adult content|confidential)\b", re.I
)
restrictions: re.Pattern[str] = re.compile(
    r"\b(?:non[ -]?commercial|research (?:use )?only|all rights reserved|no redistribution|"
    r"do not (?:share|redistribute)|restricted use|cc[ -]by[ -](?:nc|nd|sa)|additional terms)\b", re.I
)
private_field: re.Pattern[str] = re.compile(
    r"\b(?:first name|last name|full name|surname|username|user name|user id|user email|e ?mail|"
    r"phone|mobile|date of birth|birth ?date|dob|ssn|social security|passport|address|ip address|"
    r"latitude|longitude|lat|lon|lng|gps|zip code|credit card|account number|api ?key|access ?token|"
    r"secret|password|patient|auth token|private key|cookie)\b", re.I
)
private_value: re.Pattern[str] = re.compile(
    r"@[a-z0-9.-]+\.[a-z]{2,}|\b\d{3}-\d{2}-\d{4}\b|\b\d{3}[-. ]\d{3}[-. ]\d{4}\b|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY|(?:password|api[_ -]?key|access[_ -]?token|secret)\s*[:=]|"
    r"https?://[^/\s]+:[^/\s]+@|[?&](?:token|x-amz-signature|x-goog-signature|signature|sig)=|"
    r"\bBearer\s+\S{12,}|\b(?:hf_|ghp_|sk-)[\w-]{16,}", re.I
)
unsafe_control: re.Pattern[str] = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")
privacy_notice: str = "This sample may contain sensitive information. Record display needs review."


def words(value: str) -> str:
    return re.sub(r"[\W_]+", " ", re.sub(r"([a-z])([A-Z])", r"\1 \2", value))


def permission(metadata: dict[str, Any], label: str) -> tuple[display_terms | None, str]:
    terms: display_terms | None = licenses.get(label.strip().casefold())
    if not terms:
        return None, "The listed license does not establish automatic display permission. Check the source terms."
    if any(metadata.get(key) for key in ("requiresAuthentication", "requiresConsent", "isRestricted",
                                        "isGated", "isAccessRestricted", "isPrivate", "gated", "private")):
        return None, "The provider lists access conditions. Check permission at the source."
    card: dict[str, Any] = metadata.get("cardData") or {}
    tags: list[Any] = metadata.get("tags") or []
    signals: str = " ".join(str(metadata.get(key, "")) for key in
                            ("id", "ref", "title", "subtitle", "description", "tags", "cardData"))
    if (any(isinstance(tag, str) and tag.startswith("license:") and tag != f"license:{terms}" for tag in tags)
            or card.get("license_name") or card.get("license_link") or metadata.get("licenseOtherName")
            or restrictions.search(signals)):
        return None, "Additional or conflicting terms require review before showing records."
    if (sensitive.search(words(signals)) or metadata.get("isSensitive") or metadata.get("isAdult")
            or metadata.get("containsPersonalData")):
        return None, privacy_notice
    return terms, ""


def classify_file(file: listed_file, terms: display_terms | None, entry: dict[str, Any], *, inside_zip: bool = False) -> None:
    filename: str = file.name.rsplit("/", 1)[-1]
    file.format = formats.get(filename.rpartition(".")[2].lower()) if "." in filename else None
    if inside_zip and filename.lower().endswith(".dat"):
        file.format = "dat"
    if not file.format:
        file.reason = "Unsupported format"
    elif (len(file.name) > 160 or any(not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9 _.-]*", part)
            or part.endswith((" ", ".")) or ".." in part for part in file.name.split("/"))):
        file.reason = "Unsupported path"
    elif re.match(r"^(?:readme|licen[cs]e|notice|copying|changelog|requirements|credits|terms)\b", filename, re.I):
        file.reason = "Supporting file"
    elif file.format == "image" and not 1 <= file.size <= image_limit:
        file.reason = "Image outside the 600 KiB limit"
    elif file.format == "gzip" and formats.get(filename.rsplit(".", 1)[0].rpartition(".")[2].lower()) not in (
            "txt", "csv", "tsv", "jsonl"):
        file.reason = "Expected a text data file inside GZIP"
    elif file.size < {"parquet": 13, "gzip": 24, "zip": 104}.get(file.format, 4):
        file.reason = "Too small for a partial read"
    elif not terms or sensitive.search(words(file.name)) or private_field.search(words(file.name)):
        file.reason = "Needs review"
    else:
        # A file-specific restriction takes precedence over the dataset's general license.
        label: object = entry.get("licenseName", entry.get("license", terms))
        if not isinstance(label, str) or permission(entry, label)[0] != terms:
            file.reason = "Check file terms"


def image_paths(reference: str, part: str) -> set[str]:
    # Never search by basename, guess extensions, or resolve a URL from a record.
    value: str = reference.removeprefix("./")
    if (not value or len(value) > 160 or any(segment in ("", ".", "..") for segment in value.split("/"))
            or re.search(r"[:\\%?#]", value)):
        return set()
    folder: str = part.rpartition("/")[0]
    names: set[str] = {value}
    if folder:
        relative: str = f"{folder}/{value}"
        names = {relative} if reference.startswith("./") else {value, relative}
    return names


def check_fields(names: Iterable[str]) -> None:
    key: str
    for key in names:
        if (not key.strip() or len(key) > 160 or not key.isprintable() or key in
                {"__proto__", "constructor", "prototype", "Row", "Characters", "Image availability", "Text coverage"}):
            raise stopped("This sample has an empty or unsupported field name.")
        if private_field.search(words(key)) or private_value.search(key):
            raise stopped(privacy_notice)


def check_nested(value: object) -> None:
    if isinstance(value, dict):
        check_fields(value.keys())
        for child in value.values():
            check_nested(child)
    elif isinstance(value, list):
        for item in value:
            check_nested(item)
    elif isinstance(value, str):
        check_value(value)


def check_value(value: str) -> None:
    if unsafe_control.search(value):
        raise stopped("The sample contains unsupported control characters.")
    if private_value.search(value):
        raise stopped(privacy_notice)


def check_records(rows: list[record]) -> None:
    check_fields({name for row in rows for name in row.cells})
    row: record
    for row in rows:
        key: str
        value: str | None
        for key, value in row.cells.items():
            if value is None:
                continue
            if row.value_types and row.value_types[key] in ("array", "object"):
                check_nested(json.loads(value))
            else:
                check_value(value)
