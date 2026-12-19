"""Environment loading and DATABASE_URL parsing, without extra dependencies.

Error messages name the variable but never print its value, so a bad secret or
connection string cannot leak into a log.
"""

import os
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, unquote, urlsplit

from django.core.exceptions import ImproperlyConfigured

LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
STRONG_SSL_MODES = frozenset({"require", "verify-ca", "verify-full"})
ALLOWED_URL_OPTIONS = frozenset({"sslmode", "channel_binding"})
DEFAULT_PORT = "5432"
CONNECT_TIMEOUT_SECONDS = 10


def load_dotenv(path: Path) -> None:
    """Read KEY=VALUE lines from ``path`` into os.environ without overriding real variables.

    Supported: blank lines, ``#`` comment lines, an optional ``export `` prefix and one pair of
    surrounding quotes. Not supported: inline comments or multi-line values.
    """
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip().removeprefix("export ").strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


def require(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"Environment variable {name} is required but is not set.")
    return value


def get_list(name: str) -> list[str]:
    return [item.strip() for item in os.environ.get(name, "").split(",") if item.strip()]


def _split_database_url(url: str, var_name: str) -> tuple[Any, dict[str, str]]:
    try:
        parts = urlsplit(url)
        _ = parts.port  # raises ValueError for an invalid port
    except ValueError as exc:
        raise ImproperlyConfigured(f"{var_name} is not a valid URL.") from exc
    if parts.scheme not in {"postgres", "postgresql"}:
        raise ImproperlyConfigured(f"{var_name} must start with postgres:// or postgresql://.")
    if not parts.hostname:
        raise ImproperlyConfigured(f"{var_name} has no host name.")
    if not parts.path.lstrip("/"):
        raise ImproperlyConfigured(f"{var_name} has no database name.")
    options = dict(parse_qsl(parts.query, keep_blank_values=True))
    for key in options:
        if key not in ALLOWED_URL_OPTIONS:
            raise ImproperlyConfigured(f"{var_name} has an unsupported option: {key}.")
    return parts, options


def parse_database_url(url: str, *, var_name: str = "DATABASE_URL") -> dict[str, Any]:
    """Turn a postgres:// URL into a Django DATABASES entry.

    A host that is not local must use ``sslmode=require`` or stronger. Server-side cursors are off
    and connections are not kept alive, which is safe behind a connection pooler.
    """
    parts, options = _split_database_url(url, var_name)
    host = parts.hostname or ""
    if host not in LOCAL_HOSTS and options.get("sslmode") not in STRONG_SSL_MODES:
        raise ImproperlyConfigured(
            f"{var_name} must include sslmode=require (or stronger) for a non-local host."
        )
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": unquote(parts.path.lstrip("/")),
        "USER": unquote(parts.username or ""),
        "PASSWORD": unquote(parts.password or ""),
        "HOST": host,
        "PORT": str(parts.port) if parts.port else "",
        "CONN_MAX_AGE": 0,
        "DISABLE_SERVER_SIDE_CURSORS": True,
        "OPTIONS": {**options, "connect_timeout": CONNECT_TIMEOUT_SECONDS},
    }


def assert_safe_test_database(test_url: str, main_url: str | None) -> dict[str, Any]:
    """Return the test database config, or refuse if it could touch real data.

    The test database must be on this machine and must not be the application database.
    """
    test_parts, _ = _split_database_url(test_url, "TEST_DATABASE_URL")
    if (test_parts.hostname or "") not in LOCAL_HOSTS:
        raise ImproperlyConfigured(
            "TEST_DATABASE_URL must point to localhost or 127.0.0.1. "
            "Tests never run against a remote database."
        )
    if main_url and main_url.strip():
        try:
            main_parts, _ = _split_database_url(main_url.strip(), "DATABASE_URL")
        except ImproperlyConfigured:
            main_parts = None
        if main_parts is not None and _identity(test_parts) == _identity(main_parts):
            raise ImproperlyConfigured("TEST_DATABASE_URL must differ from DATABASE_URL.")
    return parse_database_url(test_url, var_name="TEST_DATABASE_URL")


def _identity(parts: Any) -> tuple[str, int, str]:
    return (parts.hostname or "", parts.port or int(DEFAULT_PORT), parts.path.lstrip("/"))
