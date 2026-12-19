import pytest
from django.core.cache import cache
from rest_framework.test import APIClient
from rest_framework.throttling import ScopedRateThrottle

from accounts.models import User
from accounts.tests.conftest import PASSWORD, csrf_headers

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _fresh_counters() -> None:
    cache.clear()


def _login(client: APIClient, email: str, password: str) -> int:
    return client.post(
        "/api/auth/login/", {"email": email, "password": password}, **csrf_headers(client)
    ).status_code


def test_more_than_the_limit_of_logins_per_minute_gets_429_then_recovers(
    monkeypatch: pytest.MonkeyPatch, reader: User
) -> None:
    monkeypatch.setattr(ScopedRateThrottle, "THROTTLE_RATES", {"login": "3/min", "signup": "3/min"})
    client = APIClient(enforce_csrf_checks=True)

    codes = [_login(client, reader.email, "wrong-password") for _ in range(4)]

    assert codes == [400, 400, 400, 429]
    assert _login(client, reader.email, PASSWORD) == 429  # even the right password waits
    cache.clear()  # stands in for the window passing
    assert _login(client, reader.email, PASSWORD) == 200


def test_a_throttled_answer_uses_the_standard_error_shape(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ScopedRateThrottle, "THROTTLE_RATES", {"login": "1/min", "signup": "1/min"})
    client = APIClient(enforce_csrf_checks=True)
    _login(client, "a@example.test", "x")

    response = client.post(
        "/api/auth/login/", {"email": "a@example.test", "password": "x"}, **csrf_headers(client)
    )

    assert response.status_code == 429
    assert response.json()["error"]["code"] == "throttled"


def test_responses_carry_the_security_headers() -> None:
    response = APIClient().get("/api/health/")

    assert response["X-Content-Type-Options"] == "nosniff"
    assert response["X-Frame-Options"] == "DENY"
    assert response["Referrer-Policy"] == "same-origin"
    assert "default-src 'none'" in response["Content-Security-Policy"]
    assert response["Cache-Control"] == "no-store"
