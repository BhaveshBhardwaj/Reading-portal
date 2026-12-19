import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from accounts.models import User
from catalog.models import Book
from reading.models import ReadingEvent

pytestmark = pytest.mark.django_db


def test_seed_demo_needs_a_password_and_a_strong_one(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DEMO_PASSWORD", raising=False)
    with pytest.raises(CommandError, match="DEMO_PASSWORD"):
        call_command("seed_demo")
    monkeypatch.setenv("DEMO_PASSWORD", "12345678")
    with pytest.raises(CommandError, match="too weak"):
        call_command("seed_demo")
    assert not Book.objects.exists()


def test_seed_demo_creates_the_documented_data_once(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEMO_PASSWORD", "demo-passphrase-for-tests")

    call_command("seed_demo")

    assert Book.objects.count() == 6
    assert User.objects.filter(role="READER").count() == 3
    assert ReadingEvent.objects.exists()
    with pytest.raises(CommandError, match="already"):
        call_command("seed_demo")
    assert Book.objects.count() == 6
