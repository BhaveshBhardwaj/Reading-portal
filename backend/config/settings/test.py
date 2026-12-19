"""Test settings: a throwaway local database only.

The database comes from TEST_DATABASE_URL, which must be on this machine and must not be the
application database. Use scripts/with-test-db.ps1, which starts a disposable PostgreSQL
container and sets it. Without it, tests that need a database fail instead of touching anything.
"""

import os
import secrets
from typing import Any

from config.env import assert_safe_test_database
from config.settings.base import *  # noqa: F403

SECRET_KEY = secrets.token_urlsafe(50)  # Random per run; never a stored credential.
DEBUG = False
REST_FRAMEWORK = {
    **REST_FRAMEWORK,  # noqa: F405
    "TEST_REQUEST_DEFAULT_FORMAT": "json",
    # High limits so ordinary tests never trip them; the throttle tests set their own.
    "DEFAULT_THROTTLE_RATES": {"login": "100000/min", "signup": "100000/min"},
}
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]

_test_database_url = os.environ.get("TEST_DATABASE_URL", "").strip()
DATABASES: dict[str, dict[str, Any]] = (
    {"default": assert_safe_test_database(_test_database_url, os.environ.get("DATABASE_URL"))}
    if _test_database_url
    else {}  # Django then uses a dummy backend that raises on any query.
)
