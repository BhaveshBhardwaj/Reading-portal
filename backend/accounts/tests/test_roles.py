"""FR-004, AC-006, AC-007: the role guards, exercised on test-only endpoints."""

import pytest
from rest_framework.test import APIClient

from accounts.models import User
from accounts.tests.conftest import sign_in

pytestmark = [pytest.mark.django_db, pytest.mark.urls("accounts.tests.urls_probe")]


@pytest.mark.parametrize("path", ["/probe/admin/", "/probe/reader/", "/probe/any/"])
def test_every_guarded_endpoint_is_401_without_a_session(path: str) -> None:
    response = APIClient().get(path)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"


@pytest.mark.parametrize(
    ("path", "expected"),
    [("/probe/admin/", 403), ("/probe/reader/", 200), ("/probe/any/", 200)],
)
def test_a_reader_is_refused_admin_endpoints(
    client: APIClient, reader: User, path: str, expected: int
) -> None:
    sign_in(client, reader.email)

    response = client.get(path)

    assert response.status_code == expected
    if expected == 403:
        assert response.json()["error"]["code"] == "forbidden"


@pytest.mark.parametrize(
    ("path", "expected"),
    [("/probe/admin/", 200), ("/probe/reader/", 403), ("/probe/any/", 200)],
)
def test_an_admin_is_refused_reader_endpoints(
    client: APIClient, admin: User, path: str, expected: int
) -> None:
    sign_in(client, admin.email)

    assert client.get(path).status_code == expected


def test_a_role_change_applies_to_the_existing_session_at_once(
    client: APIClient, admin: User
) -> None:
    sign_in(client, admin.email)
    assert client.get("/probe/admin/").status_code == 200

    admin.role = User.Role.READER
    admin.save()

    assert client.get("/probe/admin/").status_code == 403
    assert client.get("/probe/reader/").status_code == 200
