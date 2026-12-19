import os
from typing import Any

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from accounts.models import User, normalize_email


class Command(BaseCommand):
    help = (
        "Create the first Admin from ADMIN_EMAIL, ADMIN_PASSWORD and optional ADMIN_NAME. "
        "Safe to run again: an existing account is never changed."
    )

    def handle(self, *args: Any, **options: Any) -> None:
        email = normalize_email(os.environ.get("ADMIN_EMAIL", ""))
        password = os.environ.get("ADMIN_PASSWORD", "")
        name = os.environ.get("ADMIN_NAME", "").strip() or "Administrator"
        if not email or not password:
            raise CommandError("ADMIN_EMAIL and ADMIN_PASSWORD must both be set.")

        if User.objects.filter(email=email).exists():
            self.stdout.write("An account with ADMIN_EMAIL already exists; nothing changed.")
            return

        try:
            password_validation.validate_password(password)
            User.objects.create_user(email, name, password, role=User.Role.ADMIN)
        except ValidationError as exc:
            raise CommandError(
                "ADMIN_EMAIL or ADMIN_PASSWORD is not valid: " + "; ".join(exc.messages)
            ) from exc
        self.stdout.write("Admin account created.")
