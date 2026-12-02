from django.db import models


class Offering(models.Model):
    """A live event or recorded learning item with its own access rule."""

    class Kind(models.TextChoices):
        LIVE_EVENT = "live_event", "Live event"
        RECORDED_LESSON = "recorded_lesson", "Recorded lesson"

    class AccessRule(models.TextChoices):
        FREE = "free", "Free"
        SUBSCRIPTION_GATED = "subscription_gated", "Subscription-gated"

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    kind = models.CharField(max_length=24, choices=Kind.choices, default=Kind.RECORDED_LESSON)
    access_rule = models.CharField(max_length=24, choices=AccessRule.choices, default=AccessRule.FREE)
    description = models.TextField(blank=True)
    embed_url = models.URLField(blank=True, help_text="Official YouTube/Vimeo embed URL.")
    is_published = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.title} ({self.get_kind_display()})"
