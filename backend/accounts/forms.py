from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class PilotSignUpForm(UserCreationForm):
    """Registration form for Pilot #1 (ages 18-30)."""

    display_name = forms.CharField(
        max_length=80,
        required=True,
        label="Display name",
        help_text="Shown on your dashboard instead of your legal name.",
    )
    email = forms.EmailField(required=True, label="Email address")
    age_verified_18_plus = forms.BooleanField(
        required=True,
        label="I confirm that I am between 18 and 30 years old.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "display_name", "email", "age_verified_18_plus")
