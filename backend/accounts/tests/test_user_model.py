import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from accounts.models import User

pytestmark = pytest.mark.django_db


def test_create_user_lowercases_the_email_hashes_with_argon2_and_defaults_to_reader() -> None:
    user = User.objects.create_user("  Reader@Example.TEST ", "Rhea Reader", "a-long-passphrase")

    assert user.email == "reader@example.test"
    assert user.role == User.Role.READER
    assert user.is_active is True
    assert user.password.startswith("argon2$argon2id$")
    assert user.check_password("a-long-passphrase")
    assert not user.check_password("wrong")


def test_create_user_without_a_password_makes_an_unusable_password() -> None:
    user = User.objects.create_user("a@example.test", "A", None)

    assert user.has_usable_password() is False


def test_create_user_rejects_a_blank_email_and_an_invalid_role() -> None:
    with pytest.raises(ValueError, match="email"):
        User.objects.create_user("   ", "Nobody", "a-long-passphrase")
    with pytest.raises(ValidationError):
        User.objects.create_user("b@example.test", "B", "a-long-passphrase", role="ROOT")


def test_create_user_rejects_a_duplicate_email_in_any_case() -> None:
    User.objects.create_user("dup@example.test", "First", "a-long-passphrase")

    with pytest.raises(ValidationError):
        User.objects.create_user("DUP@example.test", "Second", "a-long-passphrase")


def test_natural_key_lookup_ignores_case_and_spaces() -> None:
    created = User.objects.create_user("find@example.test", "Finder", "a-long-passphrase")

    assert User.objects.get_by_natural_key(" FIND@Example.test ").pk == created.pk


def test_database_refuses_emails_that_differ_only_by_case() -> None:
    User.objects.create_user("same@example.test", "First", "a-long-passphrase")

    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.bulk_create([User(email="SAME@example.test", name="Second")])


def test_database_refuses_an_unknown_role() -> None:
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.bulk_create([User(email="role@example.test", name="R", role="ROOT")])
