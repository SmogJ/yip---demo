from django.contrib import admin
from .models import PointLedgerEntry


@admin.register(PointLedgerEntry)
class PointLedgerEntryAdmin(admin.ModelAdmin):
    list_display = ("user", "delta", "reason_code", "idempotency_key", "created_at")
    list_filter = ("reason_code",)
    readonly_fields = ("user", "quiz_attempt", "delta", "reason_code", "idempotency_key", "reversed_entry", "created_at")
