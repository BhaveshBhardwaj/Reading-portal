from typing import Any

import pytest
from rest_framework.test import APIClient

from accounts.models import User

PASSWORD = "correct-horse-battery"


@pytest.fixture
def client() -> APIClient:
    """A client that enforces CSRF like a browser does."""
    return APIClient(enforce_csrf_checks=True)


def csrf_headers(client: APIClient) -> dict[str, Any]:
    """Fetch a CSRF token the way the web app does, and return the header to send it with."""
    response = client.get("/api/auth/csrf/")
    assert response.status_code == 204
    return {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value}


def sign_in(client: APIClient, email: str, password: str = PASSWORD) -> None:
    response = client.post(
        "/api/auth/login/", {"email": email, "password": password}, **csrf_headers(client)
    )
    assert response.status_code == 200, response.content


@pytest.fixture
def reader(db: None) -> User:
    return User.objects.create_user("reader@example.test", "Rhea Reader", PASSWORD)


@pytest.fixture
def admin(db: None) -> User:
    return User.objects.create_user("admin@example.test", "Ada Admin", PASSWORD, role="ADMIN")
