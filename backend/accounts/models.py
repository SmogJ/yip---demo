from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model set before the first migration (Pilot #1: 18-30)."""

    display_name = models.CharField(
        max_length=80,
        blank=True,
        help_text="Public/pseudonymous name; avoids exposing legal name.",
    )
    age_verified_18_plus = models.BooleanField(
        default=False,
        help_text="Participant confirmed 18-30 eligibility for Pilot #1.",
    )

    def __str__(self) -> str:
        return self.display_name or self.username
