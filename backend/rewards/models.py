from django.conf import settings
from django.db import models


class PointLedgerEntry(models.Model):
    """Append-only points ledger; corrections use linked reversal entries."""

    class ReasonCode(models.TextChoices):
        QUIZ_COMPLETION = "quiz_completion", "Quiz completion"
        ADMIN_REVERSAL = "admin_reversal", "Administrative reversal"
        ADMIN_ADJUSTMENT = "admin_adjustment", "Administrative adjustment"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="point_ledger_entries",
    )
    quiz_attempt = models.ForeignKey(
        "quizzes.QuizAttempt",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="ledger_entries",
    )
    delta = models.IntegerField(help_text="Signed whole points delta.")
    reason_code = models.CharField(max_length=32, choices=ReasonCode.choices)
    idempotency_key = models.CharField(max_length=128, unique=True)
    reversed_entry = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="reversals",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.user} {self.delta:+d} ({self.reason_code})"
