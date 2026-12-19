import pytest
from django.contrib.sessions.models import Session
from rest_framework.test import APIClient

from accounts.models import User
from accounts.tests.conftest import PASSWORD, sign_in
from catalog.tests.helpers import call, login, make_book
from engagement.models import Bookmark, Rating
from reading.models import LibraryEntry, ReadingEvent

pytestmark = pytest.mark.django_db

NEW_PASSWORD = "a-brand-new-passphrase"


@pytest.fixture
def admin_client(client: APIClient, admin: User) -> APIClient:
    login(client, admin)
    return client


def _payload(**overrides: str) -> dict[str, str]:
    data = {
        "name": "New Person",
        "email": "New@Example.test",
        "role": "READER",
        "password": PASSWORD,
    }
    data.update(overrides)
    return data


def test_admin_creates_a_user_with_a_chosen_role_who_can_then_log_in(
    admin_client: APIClient,
) -> None:
    for email, role in (("a2@example.test", "ADMIN"), ("r2@example.test", "READER")):
        response = call(admin_client, "post", "/api/admin/users/", _payload(email=email, role=role))
        assert response.status_code == 201
        assert response.json()["role"] == role

    fresh = APIClient(enforce_csrf_checks=True)
    sign_in(fresh, "a2@example.test")
    assert fresh.get("/api/auth/me/").json()["role"] == "ADMIN"


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"email": "admin@example.test"}, "email"),
        ({"email": "ADMIN@Example.Test"}, "email"),
        ({"email": "not-an-email"}, "email"),
        ({"password": "short"}, "password"),
        ({"password": "12345678"}, "password"),
        ({"role": "ROOT"}, "role"),
        ({"name": ""}, "name"),
    ],
)
def test_invalid_users_are_rejected_and_nothing_is_created(
    admin_client: APIClient, change: dict[str, str], field: str
) -> None:
    before = User.objects.count()

    response = call(admin_client, "post", "/api/admin/users/", _payload(**change))

    assert response.status_code == 400
    assert field in response.json()["error"]["fields"]
    assert User.objects.count() == before


def test_responses_never_contain_a_password_or_hash(admin_client: APIClient, reader: User) -> None:
    created = call(admin_client, "post", "/api/admin/users/", _payload()).content
    listing = admin_client.get("/api/admin/users/").content
    detail = admin_client.get(f"/api/admin/users/{reader.pk}/").content

    for raw in (created, listing, detail):
        text = raw.decode().lower()
        assert "password" not in text
        assert "argon2" not in text
        assert "pbkdf2" not in text


def test_list_and_detail_with_search_and_role_filter(
    admin_client: APIClient, reader: User, admin: User
) -> None:
    User.objects.create_user("other@example.test", "Zed 100% Real", PASSWORD)

    everyone = admin_client.get("/api/admin/users/").json()
    readers = admin_client.get("/api/admin/users/", {"role": "READER"}).json()
    percent = admin_client.get("/api/admin/users/", {"q": "%"}).json()
    injection = admin_client.get("/api/admin/users/", {"q": "' OR 1=1 --"}).json()

    assert everyone["count"] == 3
    assert {u["role"] for u in readers["results"]} == {"READER"}
    assert [u["name"] for u in percent["results"]] == ["Zed 100% Real"]
    assert injection["results"] == []
    assert admin_client.get(f"/api/admin/users/{reader.pk}/").json()["email"] == reader.email
    assert admin_client.get("/api/admin/users/999999/").status_code == 404


def test_update_name_email_role_and_password(admin_client: APIClient, reader: User) -> None:
    response = call(
        admin_client,
        "patch",
        f"/api/admin/users/{reader.pk}/",
        {
            "name": "Renamed",
            "email": "Renamed@Example.test",
            "role": "ADMIN",
            "password": NEW_PASSWORD,
        },
    )

    assert response.status_code == 200
    reader.refresh_from_db()
    assert (reader.name, reader.email, reader.role) == ("Renamed", "renamed@example.test", "ADMIN")
    fresh = APIClient(enforce_csrf_checks=True)
    assert fresh.post(
        "/api/auth/login/", {"email": reader.email, "password": PASSWORD}, format="json"
    ).status_code in (400, 403)
    sign_in(fresh, reader.email, NEW_PASSWORD)


def test_update_with_a_taken_email_is_rejected_but_keeping_your_own_is_fine(
    admin_client: APIClient, reader: User, admin: User
) -> None:
    taken = call(
        admin_client, "patch", f"/api/admin/users/{reader.pk}/", {"email": "ADMIN@example.test"}
    )
    same = call(
        admin_client, "patch", f"/api/admin/users/{reader.pk}/", {"email": reader.email.upper()}
    )

    assert taken.status_code == 400
    assert "email" in taken.json()["error"]["fields"]
    assert same.status_code == 200


def test_changing_a_password_ends_the_users_other_sessions(
    admin_client: APIClient, reader: User
) -> None:
    reader_client = APIClient(enforce_csrf_checks=True)
    sign_in(reader_client, reader.email)
    assert reader_client.get("/api/auth/me/").status_code == 200

    call(admin_client, "patch", f"/api/admin/users/{reader.pk}/", {"password": NEW_PASSWORD})

    assert reader_client.get("/api/auth/me/").status_code == 401


def test_deleting_a_reader_removes_their_data_and_ends_their_session(
    admin_client: APIClient, reader: User
) -> None:
    book = make_book()
    LibraryEntry.objects.create(user=reader, book=book)
    Bookmark.objects.create(user=reader, book=book, page=1)
    Rating.objects.create(user=reader, book=book, value=3)
    ReadingEvent.objects.create(user=reader, book=book, page=1)
    reader_client = APIClient(enforce_csrf_checks=True)
    sign_in(reader_client, reader.email)

    response = call(admin_client, "delete", f"/api/admin/users/{reader.pk}/")

    assert response.status_code == 204
    assert not User.objects.filter(pk=reader.pk).exists()
    for model in (LibraryEntry, Bookmark, Rating, ReadingEvent):
        assert not model.objects.filter(user_id=reader.pk).exists(), model
    assert reader_client.get("/api/auth/me/").status_code == 401
    assert Session.objects.count() >= 1  # the Admin's own session is untouched


def test_an_admin_cannot_delete_themself(admin_client: APIClient, admin: User) -> None:
    User.objects.create_user("second@example.test", "Second", PASSWORD, role="ADMIN")

    response = call(admin_client, "delete", f"/api/admin/users/{admin.pk}/")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "cannot_delete_self"
    assert User.objects.filter(pk=admin.pk).exists()


def test_the_last_admin_cannot_be_demoted(admin_client: APIClient, admin: User) -> None:
    response = call(admin_client, "patch", f"/api/admin/users/{admin.pk}/", {"role": "READER"})

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "last_admin"
    admin.refresh_from_db()
    assert admin.role == "ADMIN"


def test_an_admin_can_be_demoted_or_deleted_when_another_admin_remains(
    admin_client: APIClient, admin: User
) -> None:
    second = User.objects.create_user("second@example.test", "Second", PASSWORD, role="ADMIN")
    third = User.objects.create_user("third@example.test", "Third", PASSWORD, role="ADMIN")

    assert (
        call(
            admin_client, "patch", f"/api/admin/users/{second.pk}/", {"role": "READER"}
        ).status_code
        == 200
    )
    assert call(admin_client, "delete", f"/api/admin/users/{third.pk}/").status_code == 204
    # Only `admin` is left now, so demoting that account must be refused.
    assert (
        call(admin_client, "patch", f"/api/admin/users/{admin.pk}/", {"role": "READER"}).status_code
        == 409
    )


def test_readers_and_visitors_cannot_manage_users(client: APIClient, reader: User) -> None:
    assert client.get("/api/admin/users/").status_code == 401
    login(client, reader)

    assert client.get("/api/admin/users/").status_code == 403
    assert call(client, "post", "/api/admin/users/", _payload()).status_code == 403
    assert (
        call(client, "patch", f"/api/admin/users/{reader.pk}/", {"role": "ADMIN"}).status_code
        == 403
    )
    assert call(client, "delete", f"/api/admin/users/{reader.pk}/").status_code == 403
    reader.refresh_from_db()
    assert reader.role == "READER"
