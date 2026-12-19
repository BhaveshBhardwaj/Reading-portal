"""Odd requests must get a clean, JSON answer - never a 500 or a stack trace."""

from typing import Any

import pytest
from rest_framework.test import APIClient

from accounts.models import User
from catalog.tests.helpers import call, login, make_book

pytestmark = pytest.mark.django_db


def test_malformed_json_is_a_400(client: APIClient) -> None:
    response = client.post(
        "/api/auth/login/", "{not json", content_type="application/json", **_csrf(client)
    )

    assert response.status_code == 400
    assert "error" in response.json()


def _csrf(client: APIClient) -> dict[str, Any]:
    client.get("/api/auth/csrf/")
    return {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value}


def test_a_huge_body_is_refused_with_413(admin: User, client: APIClient) -> None:
    login(client, admin)
    response = client.post(
        "/api/admin/books/",
        "x" * 3_100_000,
        content_type="application/json",
        **_csrf(client),
    )

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "payload_too_large"


@pytest.mark.parametrize("query", ["page=abc", "page=0", "page=9999", "page_size=abc", "q=%00"])
def test_odd_query_strings_never_cause_a_500(reader: User, client: APIClient, query: str) -> None:
    make_book()
    login(client, reader)

    response = client.get(f"/api/books/?{query}")

    assert response.status_code < 500


def test_json_that_is_not_an_object_is_rejected(admin: User, client: APIClient) -> None:
    login(client, admin)
    bodies: list[Any] = [[], "text", 5, None]
    for body in bodies:
        assert call(client, "post", "/api/admin/books/", body).status_code == 400


def test_wrong_method_is_a_json_405(reader: User, client: APIClient) -> None:
    login(client, reader)
    response = call(client, "delete", "/api/books/")

    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"


def test_unknown_api_path_is_a_404(client: APIClient) -> None:
    assert client.get("/api/nothing/").status_code == 404
