"""One disposable, time-limited reader per request. No provider content is written to disk."""

import json
import os
import sys
from time import monotonic

from .catalog import dataset, live_preview, parquet_selection, resolve_source, stopped, zip_selection
from .limits import restrict_memory


def execute(item: dataset, part: str | None, deadline: float,
            parquet: parquet_selection | None = None, member: zip_selection | None = None) -> live_preview:
    import httpx
    from .hugging_face import read_hugging_face
    from .kaggle import read_kaggle
    from .listing import read_listing
    from .transport import transfer

    with httpx.Client(trust_env=False, follow_redirects=False) as client:
        traffic: transfer = transfer(client, deadline)
        try:
            result: live_preview
            if item.kind == "listing":
                result = read_listing(item, traffic, part, parquet, member)
            elif item.provider == "Kaggle":
                result = read_kaggle(item, part, traffic, parquet)
            else:
                result = read_hugging_face(item, part, traffic, parquet)
        except httpx.HTTPError as exc:
            raise stopped("The provider connection failed. Try again later.", retryable=True) from exc
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
            raise stopped("The provider response changed or could not be verified.") from exc
        traffic.remaining()
        result.read_bytes = traffic.total
        return result


def main() -> None:
    try:
        restrict_memory()
        address, part, raw, selected = json.load(sys.stdin)
        item: dataset | None = resolve_source(address)
        if not item:
            raise stopped("Unsupported dataset link.")
        if item.kind in ("parquet", "listing"):
            os.environ["ARROW_DEFAULT_MEMORY_POOL"] = "system"
            os.environ["OPENBLAS_NUM_THREADS"] = "1"
        parquet: parquet_selection | None = parquet_selection.model_validate(raw) if raw is not None else None
        member: zip_selection | None = zip_selection.model_validate(selected) if selected is not None else None
        result: live_preview = execute(item, part, monotonic() + 8.8, parquet, member)
        sys.stdout.buffer.write(result.model_dump_json().encode("utf-8"))
    except stopped as exc:
        print(json.dumps({"detail": str(exc), "retryable": exc.retryable}))


if __name__ == "__main__":
    main()
