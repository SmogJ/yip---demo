from django.conf import settings
from django.db import models
from django.db.models import F, Q


class QuizOccurrence(models.Model):
    """A separately scheduled quiz/game occurrence with explicit opens_at/closes_at."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        CLOSED = "closed", "Closed"
        RESULTS_PUBLISHED = "results_published", "Results published"
        CANCELLED = "cancelled", "Cancelled"

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    offering = models.ForeignKey(
        "content.Offering",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="quizzes",
    )
    opens_at = models.DateTimeField(db_index=True)
    closes_at = models.DateTimeField(db_index=True)
    max_points = models.PositiveIntegerField(
        default=100,
        help_text="Maximum whole points awarded for a 100% score.",
    )
    attempt_limit = models.PositiveIntegerField(default=1)
    is_free_for_pilot = models.BooleanField(
        default=True,
        help_text="Pilot #1 quizzes are free; post-pilot quizzes may require subscription.",
    )
    status = models.CharField(
        max_length=24,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    copied_from = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="copies",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_quizzes",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(closes_at__gt=F("opens_at")),
                name="quiz_closes_after_opens",
            ),
            models.CheckConstraint(
                condition=Q(attempt_limit__gte=1),
                name="quiz_attempt_limit_gte_1",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.title} ({self.get_status_display()})"


class Question(models.Model):
    quiz = models.ForeignKey(QuizOccurrence, on_delete=models.CASCADE, related_name="questions")
    prompt = models.TextField()
    order = models.PositiveIntegerField(default=1)
    points = models.PositiveIntegerField(default=1)

    class Meta:
        indexes = [models.Index(fields=["quiz", "order"])]

    def __str__(self) -> str:
        return f"Q{self.order}: {self.prompt[:50]}"


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    text = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.text


class QuizAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quiz_attempts")
    quiz = models.ForeignKey(QuizOccurrence, on_delete=models.CASCADE, related_name="attempts")
    attempt_number = models.PositiveIntegerField()
    score = models.PositiveIntegerField(default=0)
    max_score = models.PositiveIntegerField(default=0)
    answers = models.JSONField(default=dict, help_text="Mapping of question_id -> choice_id submitted.")
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "quiz", "attempt_number"],
                name="unique_user_quiz_attempt_number",
            )
        ]
        indexes = [models.Index(fields=["user", "quiz", "score"])]

    def __str__(self) -> str:
        return f"{self.user} — {self.quiz.slug} (#{self.attempt_number}: {self.score}/{self.max_score})"
