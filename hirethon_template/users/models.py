import uuid
from config.settings.base import TIME_ZONE
from django.contrib.auth.models import AbstractUser
from django.db.models import CharField, EmailField, DateTimeField, UUIDField, ForeignKey, CASCADE
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from hirethon_template.users.managers import UserManager


class User(AbstractUser):
    """
    Default custom user model for hirethon-template.
    If adding fields that need to be filled at user signup,
    check forms.SignupForm and forms.SocialSignupForms accordingly.
    """

    TIMEZONE_CHOICES = [
        ('UTC', 'UTC'),
        ('EST', 'EST'),
        ('CST', 'CST'),
        ('MST', 'MST'),
        ('PST', 'PST'),
    ]

    ROLE_CHOICES = [
        ('member', 'Member'),
        ('admin', 'Admin'),
    ]

    # First and last name do not cover name patterns around the globe
    name = CharField(_("Name of User"), blank=True, max_length=255)
    first_name = None  # type: ignore
    last_name = None  # type: ignore
    email = EmailField(_("email address"), unique=True)
    username = None  # type: ignore

    timezone = CharField(max_length=255, choices=TIMEZONE_CHOICES, default='UTC')
    role = CharField(max_length=255, choices=ROLE_CHOICES, default='member')
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = [
        'name',
        'role'
    ]

    objects = UserManager()

    def get_absolute_url(self) -> str:
        """Get URL for user's detail view.

        Returns:
            str: URL for user detail.

        """
        return reverse("users:detail", kwargs={"pk": self.id})


    def __str__(self) -> str:
        return f"{self.name} = {self.role}"