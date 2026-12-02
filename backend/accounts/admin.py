from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ("YIP Pilot #1", {"fields": ("display_name", "age_verified_18_plus")}),
    )
    list_display = ("username", "email", "display_name", "age_verified_18_plus", "is_staff")
