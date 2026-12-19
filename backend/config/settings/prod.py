"""Production settings. Every value comes from the environment; nothing has a default.

Still to do for production (milestones M12 and M14): HSTS and the SSL-redirect/proxy-header
settings that depend on the chosen host, a Content-Security-Policy header, static-file serving
and a production WSGI server. ``manage.py check --deploy`` lists what is missing.
"""

from typing import Any

from config.env import get_list, parse_database_url, require
from config.settings.base import *  # noqa: F403

SECRET_KEY = require("DJANGO_SECRET_KEY")
DEBUG = False
require("DJANGO_ALLOWED_HOSTS")  # Fail fast with a clear message if it is missing or blank.
ALLOWED_HOSTS = get_list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = get_list("CSRF_TRUSTED_ORIGINS")


def _database_url() -> str:
    """The cloud URL, with ``sslmode=require`` added when the host did not include it."""
    url = require("DATABASE_URL")
    if "sslmode=" not in url:
        url += ("&" if "?" in url else "?") + "sslmode=require"
    return url


DATABASES: dict[str, dict[str, Any]] = {"default": parse_database_url(_database_url())}

# The host terminates TLS and tells us so; this lets Django see the request as secure.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
