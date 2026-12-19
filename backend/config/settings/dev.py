"""Development settings: DEBUG on, the cloud database from DATABASE_URL."""

from typing import Any

from config.env import parse_database_url, require
from config.settings.base import *  # noqa: F403

SECRET_KEY = require("DJANGO_SECRET_KEY")
DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]
# The Vite dev server proxies /api, so the browser's origin is the Vite address.
CSRF_TRUSTED_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]
DATABASES: dict[str, dict[str, Any]] = {"default": parse_database_url(require("DATABASE_URL"))}
