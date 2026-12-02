"""Domain services for quiz window enforcement, scoring, and ledger awards."""
from datetime import datetime
from django.db import transaction
from django.utils import timezone

from rewards.models import PointLedgerEntry
from .models import Question, QuizAttempt, QuizOccurrence


class QuizSubmissionError(Exception):
    """Base error for invalid quiz submission."""


class QuizClosedError(QuizSubmissionError):
    """Raised when a submission is outside the published quiz window."""


class AttemptLimitReachedError(QuizSubmissionError):
    """Raised when a participant has no remaining attempts."""


def is_quiz_open(quiz: QuizOccurrence, now: datetime | None = None) -> bool:
    """Return True only when quiz is published and opens_at <= now < closes_at."""
    current = now or timezone.now()
    return (
        quiz.status == QuizOccurrence.Status.PUBLISHED
        and quiz.opens_at <= current < quiz.closes_at
    )


def can_reveal_answers(quiz: QuizOccurrence, now: datetime | None = None) -> bool:
    """Correct answers remain hidden until the quiz window closes."""
    current = now or timezone.now()
    if quiz.status in {QuizOccurrence.Status.CLOSED, QuizOccurrence.Status.RESULTS_PUBLISHED}:
        return True
    if quiz.status == QuizOccurrence.Status.PUBLISHED and current >= quiz.closes_at:
        return True
    return False


def calculate_awarded_points(score: int, max_score: int, max_points: int) -> int:
    """Score-proportional whole points, rounded down: floor((score / max_score) * max_points)."""
    if max_score <= 0 or score <= 0 or max_points <= 0:
        return 0
    capped_score = min(score, max_score)
    return (capped_score * max_points) // max_score


@transaction.atomic
def submit_quiz_attempt(
    *,
    user,
    quiz: QuizOccurrence,
    submitted_answers: dict[str, int],
    now: datetime | None = None,
) -> tuple[QuizAttempt, int]:
    """
    Validate window and attempt limit, score on the server, persist QuizAttempt,
    and record any positive points delta in the append-only PointLedgerEntry.
    Returns (attempt, points_awarded_now).
    """
    current = now or timezone.now()
    if not is_quiz_open(quiz, current):
        raise QuizClosedError("Quiz is not currently open for submissions.")

    existing_attempts = list(
        QuizAttempt.objects.select_for_update()
        .filter(user=user, quiz=quiz)
        .order_by("attempt_number")
    )
    if len(existing_attempts) >= quiz.attempt_limit:
        raise AttemptLimitReachedError("Attempt limit reached for this quiz occurrence.")

    questions = (
        Question.objects.filter(quiz=quiz)
        .prefetch_related("choices")
        .order_by("order", "id")
    )

    max_score = 0
    score = 0
    normalized_answers: dict[str, int] = {}

    for question in questions:
        max_score += question.points
        raw_choice_id = submitted_answers.get(str(question.id))
        if raw_choice_id is None:
            continue
        try:
            choice_id = int(raw_choice_id)
        except (TypeError, ValueError):
            continue
        valid_choice = next((c for c in question.choices.all() if c.id == choice_id), None)
        if valid_choice is not None:
            normalized_answers[str(question.id)] = valid_choice.id
            if valid_choice.is_correct:
                score += question.points

    attempt_number = len(existing_attempts) + 1
    attempt = QuizAttempt.objects.create(
        user=user,
        quiz=quiz,
        attempt_number=attempt_number,
        score=score,
        max_score=max_score,
        answers=normalized_answers,
    )

    previous_best_points = max(
        (calculate_awarded_points(a.score, a.max_score, quiz.max_points) for a in existing_attempts),
        default=0,
    )
    new_total_points = calculate_awarded_points(score, max_score, quiz.max_points)
    delta = max(0, new_total_points - previous_best_points)

    if delta > 0:
        PointLedgerEntry.objects.get_or_create(
            idempotency_key=f"quiz:{quiz.id}:user:{user.id}:attempt:{attempt_number}",
            defaults={
                "user": user,
                "quiz_attempt": attempt,
                "delta": delta,
                "reason_code": PointLedgerEntry.ReasonCode.QUIZ_COMPLETION,
            },
        )

    return attempt, delta
