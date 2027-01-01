"""Serve the local interface and bounded preview operations on one origin."""

import logging
from collections.abc import Callable
from pathlib import Path
from uuid import UUID, uuid4

from django.conf import settings
from django.http import FileResponse, HttpRequest, HttpResponse, JsonResponse
from django.urls import URLPattern, URLResolver, path, re_path
from django.utils.cache import add_never_cache_headers
from django.views.static import serve
from ninja import NinjaAPI, Status
from ninja.errors import ValidationError

from .examples import make_preview
from .live.catalog import dataset, live_preview, resolve_source, reviewed, stopped, unsupported_link
from .live.runner import cancel_preview, load_preview
from .preview import failure, preview, provider, resolve_example, selection

api: NinjaAPI = NinjaAPI(title="MOSAIC", version="0.1", docs_url=None)
logger: logging.Logger = logging.getLogger(__name__)


@api.exception_handler(ValidationError)
def invalid_selection(request: HttpRequest, exc: ValidationError) -> JsonResponse:
    problem: failure = failure(
        category="invalid_selection",
        detail="Choose a supported dataset and selection.",
    )
    return JsonResponse(problem.model_dump(), status=422)


@api.exception_handler(Exception)
def preview_error(request: HttpRequest, exc: Exception) -> JsonResponse:
    reference: str = uuid4().hex[:12]
    logger.error("Preview stopped. Reference %s (%s)", reference, type(exc).__name__)
    problem: failure = failure(
        category="unavailable",
        detail=f"Unable to load the preview. Try again. Reference {reference}.",
        retryable=True,
    )
    return JsonResponse(problem.model_dump(), status=500)


@api.get("/sources")
def list_sources(request: HttpRequest) -> list[dict[str, str]]:
    return [{"title": item.title, "provider": item.provider, "kind": item.kind,
             "source_url": item.address} for item in reviewed]


@api.post("/preview/{request_id}/cancel")
def cancel(request: HttpRequest, request_id: UUID) -> dict[str, bool]:
    cancel_preview(request_id)
    return {"cancelled": True}


@api.post("/preview", response={200: preview | live_preview, 400: failure, 422: failure,
                                500: failure, 503: failure})
def read_preview(request: HttpRequest, payload: selection) -> preview | live_preview | Status[failure]:
    resolved: tuple[str, provider] | None = resolve_example(payload.source_url)
    if resolved is not None and payload.part is None and payload.parquet is None and payload.member is None:
        return make_preview(resolved[0], resolved[1], payload.split)
    address: str = payload.source_url.strip(" ").removesuffix("/")
    item: dataset | None = resolve_source(address)
    if item is None:
        return Status(400, failure(
            category="unsupported_link",
            detail=unsupported_link(address),
        ))
    if item.kind == "listing" and payload.part is not None and not item.version:
        return Status(400, failure(category="invalid_selection", detail="Choose a file from a verified edition."))
    if payload.member and (item.kind != "listing" or not item.version or not payload.part or payload.parquet):
        return Status(400, failure(category="invalid_selection", detail="Choose a ZIP file from a verified edition."))
    if payload.parquet is not None and item.kind != "parquet" and not (item.kind == "listing" and payload.part):
        return Status(400, failure(category="invalid_selection", detail="Choose a Parquet file for this selection."))
    if payload.split is not None:
        return Status(400, failure(
            category="invalid_selection", detail="Choose a file or split listed for this dataset.",
        ))
    if request.content_type != "application/json" or request.headers.get("Sec-Fetch-Site") == "cross-site":
        return Status(400, failure(category="invalid_selection", detail="Open this link in MOSAIC."))
    try:
        return load_preview(address, payload.part, UUID(payload.request_id) if payload.request_id else None,
                            parquet=payload.parquet, member=payload.member)
    except stopped as exc:
        return Status(503 if exc.retryable else 400, failure(
            category="unavailable", detail=str(exc), retryable=exc.retryable,
        ))


def private_responses(
    get_response: Callable[[HttpRequest], HttpResponse],
) -> Callable[[HttpRequest], HttpResponse]:
    def protect(request: HttpRequest) -> HttpResponse:
        response: HttpResponse = get_response(request)
        add_never_cache_headers(response)
        return response

    return protect


def interface(request: HttpRequest) -> HttpResponse:
    index: Path = settings.WEB_ROOT / "index.html"
    if not index.is_file():
        return HttpResponse("Build the web interface first. See README.md.", status=503)
    response: FileResponse = FileResponse(index.open("rb"), content_type="text/html")
    response["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
        "base-uri 'none'; object-src 'none'; frame-ancestors 'none'; form-action 'self'"
    )
    return response


urlpatterns: list[URLPattern | URLResolver] = [
    path("api/", api.urls),
    path("assets/<path:path>", serve, {"document_root": settings.WEB_ROOT / "assets"}),
    re_path(r"^(?!api/).*$", interface),
]
