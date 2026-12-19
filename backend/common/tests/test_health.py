import pytest
from django.db import OperationalError
from rest_framework.test import APIClient


class _BrokenConnection:
    def cursor(self) -> object:
        raise OperationalError("simulated: could not connect to server")


@pytest.mark.django_db
def test_health_is_ok_when_the_database_answers() -> None:
    response = APIClient().get("/api/health/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response["Cache-Control"] == "no-store"


def test_health_is_503_when_the_database_is_down(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("common.views.connection", _BrokenConnection())

    response = APIClient().get("/api/health/")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert "simulated" not in response.content.decode()


def test_health_needs_no_login_and_only_allows_get() -> None:
    client = APIClient()

    assert client.post("/api/health/").status_code == 405
    assert client.delete("/api/health/").status_code == 405
