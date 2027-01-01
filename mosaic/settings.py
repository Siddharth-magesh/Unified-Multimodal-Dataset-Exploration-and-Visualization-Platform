"""Local settings for the anonymous, read-only example."""

from pathlib import Path
from secrets import token_urlsafe

BASE_DIR: Path = Path(__file__).resolve().parent.parent
WEB_ROOT: Path = BASE_DIR / "web" / "dist"
SECRET_KEY: str = token_urlsafe(48)
DEBUG: bool = False
ALLOWED_HOSTS: list[str] = ["localhost", "127.0.0.1", "[::1]"]
ROOT_URLCONF: str = "mosaic.urls"
INSTALLED_APPS: list[str] = []
MIDDLEWARE: list[str] = [
    "mosaic.urls.private_responses",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
SECURE_REFERRER_POLICY: str = "no-referrer"
DATA_UPLOAD_MAX_MEMORY_SIZE: int = 8192
# Prefix paths can contain pasted links. Omit access logs, including error paths.
LOGGING: dict[str, object] = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"discard": {"class": "logging.NullHandler"}},
    "loggers": {
        name: {"handlers": ["discard"], "propagate": False}
        for name in ("django.server", "django.request", "django.security")
    },
}
