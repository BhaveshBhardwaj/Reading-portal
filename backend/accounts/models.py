from typing import Any, ClassVar

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone


def normalize_email(email: str) -> str:
    """Emails are stored trimmed and lowercase, so sign-in matching is case-insensitive."""
    return email.strip().lower()


class UserManager(BaseUserManager["User"]):
    use_in_migrations = True

    def create_user(
        self,
        email: str,
        name: str,
        password: str | None = None,
        role: str | None = None,
    ) -> "User":
        cleaned_email = normalize_email(email)
        if not cleaned_email:
            raise ValueError("An email address is required.")
        user = self.model(email=cleaned_email, name=name, role=role or User.Role.READER)
        if password is None:
            user.set_unusable_password()
        else:
            user.set_password(password)
        user.full_clean(exclude=["password"])
        user.save(using=self._db)
        return user

    def get_by_natural_key(self, username: str | None) -> "User":
        return self.get(email=normalize_email(username or ""))


class User(AbstractBaseUser):
    """A portal account. ``role`` decides what the account may do (Admin or Reader)."""

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        READER = "READER", "Reader"

    # unique=True is what Django's system check requires of the sign-in field. The Lower()
    # constraint below is what makes uniqueness case-insensitive at the database level.
    email = models.EmailField(max_length=254, unique=True)
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.READER)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    objects: ClassVar[UserManager] = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: ClassVar[list[str]] = ["name"]

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(Lower("email"), name="accounts_user_email_lower_uniq"),
            models.CheckConstraint(
                condition=models.Q(role__in=["ADMIN", "READER"]),
                name="accounts_user_role_valid",
            ),
        ]

    def save(self, *args: Any, **kwargs: Any) -> None:
        self.email = normalize_email(self.email)
        super().save(*args, **kwargs)
