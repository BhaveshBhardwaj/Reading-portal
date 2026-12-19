import importlib
import sys
from typing import Any

import pytest
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def test_passwords_use_argon2_only() -> None:
    assert settings.PASSWORD_HASHERS == ["django.contrib.auth.hashers.Argon2PasswordHasher"]


def test_session_and_csrf_cookie_flags() -> None:
    assert settings.SESSION_COOKIE_HTTPONLY is True
    assert settings.SESSION_COOKIE_SAMESITE == "Lax"
    assert settings.CSRF_COOKIE_SAMESITE == "Lax"
    assert settings.SESSION_COOKIE_AGE == 14 * 24 * 60 * 60


def test_api_defaults_are_json_only_session_auth_and_deny_by_default() -> None:
    rest = settings.REST_FRAMEWORK

    assert rest["DEFAULT_RENDERER_CLASSES"] == ["rest_framework.renderers.JSONRenderer"]
    assert rest["DEFAULT_AUTHENTICATION_CLASSES"] == [
        "rest_framework.authentication.SessionAuthentication"
    ]
    assert rest["DEFAULT_PERMISSION_CLASSES"] == ["rest_framework.permissions.IsAuthenticated"]


def test_django_admin_site_is_not_installed() -> None:
    assert "django.contrib.admin" not in settings.INSTALLED_APPS


def test_custom_user_model_is_configured() -> None:
    assert settings.AUTH_USER_MODEL == "accounts.User"


def test_debug_is_off_in_tests() -> None:
    assert settings.DEBUG is False


def test_logging_writes_json_to_the_console_only() -> None:
    logging_config: dict[str, Any] = settings.LOGGING
    handlers = logging_config["handlers"]

    assert list(handlers) == ["console"]
    assert handlers["console"]["class"] == "logging.StreamHandler"
    assert logging_config["formatters"]["json"]["()"] == "common.logging.JsonFormatter"


def _import_fresh(module_name: str) -> object:
    sys.modules.pop(module_name, None)
    return importlib.import_module(module_name)


class TestProductionSettings:
    CLOUD_URL = "postgresql://u:p@db.example.test/x?sslmode=require"

    def test_refuses_to_start_without_a_secret_key(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("DJANGO_SECRET_KEY", raising=False)
        monkeypatch.setenv("DJANGO_ALLOWED_HOSTS", "portal.example.test")
        monkeypatch.setenv("DATABASE_URL", self.CLOUD_URL)

        with pytest.raises(ImproperlyConfigured, match="DJANGO_SECRET_KEY"):
            _import_fresh("config.settings.prod")

    def test_refuses_to_start_without_allowed_hosts(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("DJANGO_SECRET_KEY", "a-test-only-value")
        monkeypatch.delenv("DJANGO_ALLOWED_HOSTS", raising=False)
        monkeypatch.setenv("DATABASE_URL", self.CLOUD_URL)

        with pytest.raises(ImproperlyConfigured, match="DJANGO_ALLOWED_HOSTS"):
            _import_fresh("config.settings.prod")

    def test_secure_cookies_and_debug_off_when_configured(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("DJANGO_SECRET_KEY", "a-test-only-value")
        monkeypatch.setenv("DJANGO_ALLOWED_HOSTS", "portal.example.test")
        monkeypatch.setenv("DATABASE_URL", self.CLOUD_URL)

        prod = _import_fresh("config.settings.prod")

        assert getattr(prod, "DEBUG") is False  # noqa: B009
        assert getattr(prod, "SESSION_COOKIE_SECURE") is True  # noqa: B009
        assert getattr(prod, "CSRF_COOKIE_SECURE") is True  # noqa: B009
        assert getattr(prod, "ALLOWED_HOSTS") == ["portal.example.test"]  # noqa: B009
