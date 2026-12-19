"""FR-005, AC-008: the first Admin comes from configuration, never from sign-up."""

from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from rest_framework.test import APIClient

from accounts.models import User
from accounts.tests.conftest import PASSWORD, sign_in

pytestmark = pytest.mark.django_db


def run_seed() -> str:
    out = StringIO()
    call_command("seed_admin", stdout=out)
    return out.getvalue()


def test_creates_one_admin_who_can_log_in(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ADMIN_EMAIL", "Boss@Example.test")
    monkeypatch.setenv("ADMIN_PASSWORD", PASSWORD)
    monkeypatch.setenv("ADMIN_NAME", "The Boss")

    output = run_seed()

    admin = User.objects.get()
    assert (admin.email, admin.name, admin.role) == ("boss@example.test", "The Boss", "ADMIN")
    assert PASSWORD not in output
    sign_in(APIClient(enforce_csrf_checks=True), "boss@example.test")


def test_running_it_again_changes_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ADMIN_EMAIL", "boss@example.test")
    monkeypatch.setenv("ADMIN_PASSWORD", PASSWORD)
    run_seed()
    first_hash = User.objects.get().password
    monkeypatch.setenv("ADMIN_PASSWORD", "a-different-passphrase")

    output = run_seed()

    assert "nothing changed" in output
    assert User.objects.count() == 1
    assert User.objects.get().password == first_hash


@pytest.mark.parametrize(
    ("email", "password"), [("", PASSWORD), ("boss@example.test", ""), ("", "")]
)
def test_refuses_to_run_without_both_settings(
    monkeypatch: pytest.MonkeyPatch, email: str, password: str
) -> None:
    monkeypatch.setenv("ADMIN_EMAIL", email)
    monkeypatch.setenv("ADMIN_PASSWORD", password)

    with pytest.raises(CommandError, match="ADMIN_EMAIL and ADMIN_PASSWORD"):
        run_seed()

    assert User.objects.count() == 0


def test_refuses_a_weak_password_without_echoing_it(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ADMIN_EMAIL", "boss@example.test")
    monkeypatch.setenv("ADMIN_PASSWORD", "password")

    with pytest.raises(CommandError) as error:
        run_seed()

    assert "password'" not in str(error.value)
    assert User.objects.count() == 0
