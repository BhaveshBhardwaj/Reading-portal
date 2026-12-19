import pytest
from django.contrib.sessions.models import Session
from rest_framework.test import APIClient

from accounts.models import User
from accounts.tests.conftest import PASSWORD, csrf_headers, sign_in

pytestmark = pytest.mark.django_db

SIGNUP = {"name": "New Reader", "email": "New.Reader@Example.test", "password": PASSWORD}


class TestSignup:
    """FR-001, AC-001, AC-002, AC-003."""

    def test_creates_a_reader_who_can_then_log_in(self, client: APIClient) -> None:
        response = client.post("/api/auth/signup/", SIGNUP, **csrf_headers(client))

        assert response.status_code == 201
        body = response.json()
        assert body["email"] == "new.reader@example.test"
        assert body["role"] == "READER"
        assert "password" not in body
        user = User.objects.get(email="new.reader@example.test")
        assert user.password.startswith("argon2$argon2id$")
        assert PASSWORD not in user.password
        sign_in(APIClient(enforce_csrf_checks=True), "new.reader@example.test")

    def test_cannot_create_an_admin_even_if_asked(self, client: APIClient) -> None:
        response = client.post(
            "/api/auth/signup/",
            {**SIGNUP, "role": "ADMIN", "is_active": False},
            **csrf_headers(client),
        )

        assert response.status_code == 201
        user = User.objects.get(email="new.reader@example.test")
        assert (user.role, user.is_active) == ("READER", True)

    @pytest.mark.parametrize(
        ("changes", "field"),
        [
            ({"email": "not-an-email"}, "email"),
            ({"email": ""}, "email"),
            ({"password": "short"}, "password"),
            ({"password": "password"}, "password"),  # on the common-password list
            ({"password": "x" * 129}, "password"),
            ({"name": ""}, "name"),
            ({"name": "   "}, "name"),
            ({"name": "n" * 101}, "name"),
        ],
    )
    def test_rejects_invalid_input_with_a_field_message_and_creates_nothing(
        self, client: APIClient, changes: dict[str, str], field: str
    ) -> None:
        response = client.post("/api/auth/signup/", {**SIGNUP, **changes}, **csrf_headers(client))

        assert response.status_code == 400
        error = response.json()["error"]
        assert error["code"] == "validation_error"
        assert field in error["fields"]
        assert User.objects.count() == 0

    def test_rejects_missing_fields(self, client: APIClient) -> None:
        response = client.post("/api/auth/signup/", {}, **csrf_headers(client))

        assert response.status_code == 400
        assert set(response.json()["error"]["fields"]) == {"name", "email", "password"}

    @pytest.mark.parametrize("duplicate", ["new.reader@example.test", "NEW.READER@EXAMPLE.TEST"])
    def test_rejects_a_duplicate_email_in_any_case(self, client: APIClient, duplicate: str) -> None:
        client.post("/api/auth/signup/", SIGNUP, **csrf_headers(client))

        response = client.post(
            "/api/auth/signup/", {**SIGNUP, "email": duplicate}, **csrf_headers(client)
        )

        assert response.status_code == 400
        assert "email" in response.json()["error"]["fields"]
        assert User.objects.count() == 1

    def test_requires_a_csrf_token(self, client: APIClient) -> None:
        response = client.post("/api/auth/signup/", SIGNUP)

        assert response.status_code == 403
        assert response.json()["error"]["code"] == "csrf_failed"
        assert User.objects.count() == 0


class TestLogin:
    """FR-002, AC-004, NFR-005."""

    def test_valid_login_starts_a_session_and_returns_the_user(
        self, client: APIClient, reader: User
    ) -> None:
        response = client.post(
            "/api/auth/login/",
            {"email": " Reader@Example.test ", "password": PASSWORD},
            **csrf_headers(client),
        )

        assert response.status_code == 200
        assert response.json() == {
            "id": reader.pk,
            "email": "reader@example.test",
            "name": "Rhea Reader",
            "role": "READER",
        }
        cookie = response.cookies["sessionid"]
        assert cookie["httponly"] is True
        assert cookie["samesite"] == "Lax"
        assert client.get("/api/auth/me/").status_code == 200

    def test_session_key_changes_at_login(self, client: APIClient, reader: User) -> None:
        client.get("/api/auth/csrf/")
        before = client.cookies.get("sessionid")

        sign_in(client, "reader@example.test")

        assert before is None or before.value != client.cookies["sessionid"].value

    def test_wrong_password_and_unknown_email_give_the_same_answer(
        self, client: APIClient, reader: User
    ) -> None:
        wrong_password = client.post(
            "/api/auth/login/",
            {"email": "reader@example.test", "password": "wrong-password"},
            **csrf_headers(client),
        )
        unknown_email = client.post(
            "/api/auth/login/",
            {"email": "nobody@example.test", "password": "wrong-password"},
            **csrf_headers(client),
        )

        assert wrong_password.status_code == unknown_email.status_code == 400
        assert wrong_password.json() == unknown_email.json()
        assert wrong_password.json()["error"]["code"] == "invalid_credentials"
        assert "sessionid" not in wrong_password.cookies

    def test_a_deactivated_account_cannot_log_in(self, client: APIClient, reader: User) -> None:
        reader.is_active = False
        reader.save()

        response = client.post(
            "/api/auth/login/",
            {"email": "reader@example.test", "password": PASSWORD},
            **csrf_headers(client),
        )

        assert response.status_code == 400
        assert response.json()["error"]["code"] == "invalid_credentials"

    def test_requires_a_csrf_token(self, client: APIClient, reader: User) -> None:
        response = client.post(
            "/api/auth/login/", {"email": "reader@example.test", "password": PASSWORD}
        )

        assert response.status_code == 403

    def test_missing_fields_are_a_validation_error(self, client: APIClient) -> None:
        response = client.post("/api/auth/login/", {}, **csrf_headers(client))

        assert response.status_code == 400
        assert set(response.json()["error"]["fields"]) == {"email", "password"}


class TestLogoutAndSession:
    """FR-003, AC-005."""

    def test_me_needs_a_session(self, client: APIClient) -> None:
        response = client.get("/api/auth/me/")

        assert response.status_code == 401
        assert response.json()["error"]["code"] == "not_authenticated"
        assert response["WWW-Authenticate"] == "Session"

    def test_logout_ends_the_session_on_the_server(self, client: APIClient, reader: User) -> None:
        sign_in(client, "reader@example.test")
        old_session_key = client.cookies["sessionid"].value
        assert Session.objects.filter(session_key=old_session_key).exists()

        response = client.post("/api/auth/logout/", **csrf_headers(client))

        assert response.status_code == 204
        assert not Session.objects.filter(session_key=old_session_key).exists()
        assert client.get("/api/auth/me/").status_code == 401

    def test_a_copied_session_cookie_stops_working_after_logout(
        self, client: APIClient, reader: User
    ) -> None:
        sign_in(client, "reader@example.test")
        stolen = APIClient()
        stolen.cookies["sessionid"] = client.cookies["sessionid"].value
        assert stolen.get("/api/auth/me/").status_code == 200

        client.post("/api/auth/logout/", **csrf_headers(client))

        assert stolen.get("/api/auth/me/").status_code == 401

    def test_logout_without_a_session_is_401(self, client: APIClient) -> None:
        assert client.post("/api/auth/logout/", **csrf_headers(client)).status_code == 401

    def test_logout_requires_a_csrf_token(self, client: APIClient, reader: User) -> None:
        sign_in(client, "reader@example.test")

        assert client.post("/api/auth/logout/").status_code == 403
        assert client.get("/api/auth/me/").status_code == 200

    def test_deleting_the_user_ends_their_session_at_once(
        self, client: APIClient, reader: User
    ) -> None:
        sign_in(client, "reader@example.test")
        reader.delete()

        assert client.get("/api/auth/me/").status_code == 401

    def test_deactivating_the_user_ends_their_session_at_once(
        self, client: APIClient, reader: User
    ) -> None:
        sign_in(client, "reader@example.test")
        reader.is_active = False
        reader.save()

        assert client.get("/api/auth/me/").status_code == 401


def test_csrf_endpoint_sets_the_cookie_the_app_reads() -> None:
    client = APIClient()

    response = client.get("/api/auth/csrf/")

    assert response.status_code == 204
    assert response.cookies["csrftoken"]["samesite"] == "Lax"
    assert not response.cookies["csrftoken"]["httponly"]


def test_the_log_never_contains_the_email_or_password(
    client: APIClient, reader: User, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level("INFO", logger="portal.audit")

    client.post(
        "/api/auth/login/",
        {"email": "reader@example.test", "password": "wrong-password"},
        **csrf_headers(client),
    )
    sign_in(client, "reader@example.test")

    text = " ".join(f"{r.getMessage()} {getattr(r, 'fields', '')}" for r in caplog.records)
    assert "auth.login_failed" in text
    assert "auth.login_succeeded" in text
    assert "reader@example.test" not in text
    assert "wrong-password" not in text
    assert PASSWORD not in text


def test_session_endpoint_never_errors_when_signed_out_and_shows_the_user_when_signed_in(
    client: APIClient, reader: User
) -> None:
    anonymous = client.get("/api/auth/session/")
    assert (anonymous.status_code, anonymous.json()) == (200, {"user": None})

    sign_in(client, reader.email)
    body = client.get("/api/auth/session/").json()

    assert body["user"]["email"] == reader.email
    assert "password" not in str(body)
