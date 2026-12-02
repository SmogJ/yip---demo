from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .models import QuizAttempt, QuizOccurrence
from .services import (
    AttemptLimitReachedError,
    QuizClosedError,
    can_reveal_answers,
    is_quiz_open,
    submit_quiz_attempt,
)


@require_GET
def quiz_detail(request, slug: str):
    """Return quiz metadata and questions (without answer keys before close)."""
    quiz = get_object_or_404(
        QuizOccurrence.objects.prefetch_related("questions__choices"),
        slug=slug,
    )
    now = timezone.now()
    reveal = can_reveal_answers(quiz, now)

    questions_data = []
    for q in quiz.questions.all().order_by("order", "id"):
        choices_data = [
            {
                "id": c.id,
                "text": c.text,
                **({"is_correct": c.is_correct} if reveal else {}),
            }
            for c in q.choices.all()
        ]
        questions_data.append(
            {
                "id": q.id,
                "order": q.order,
                "prompt": q.prompt,
                "points": q.points,
                "choices": choices_data,
            }
        )

    return JsonResponse(
        {
            "slug": quiz.slug,
            "title": quiz.title,
            "status": quiz.status,
            "opens_at": quiz.opens_at.isoformat(),
            "closes_at": quiz.closes_at.isoformat(),
            "timezone": timezone.get_current_timezone_name(),
            "max_points": quiz.max_points,
            "attempt_limit": quiz.attempt_limit,
            "is_open": is_quiz_open(quiz, now),
            "answers_revealed": reveal,
            "questions": questions_data,
        }
    )


@login_required
@require_POST
def quiz_submit(request, slug: str):
    """Accept a quiz submission, score server-side, and return score (not answers)."""
    quiz = get_object_or_404(QuizOccurrence, slug=slug)
    submitted_answers = {
        key.removeprefix("question_"): value
        for key, value in request.POST.items()
        if key.startswith("question_")
    }
    try:
        attempt, points_awarded = submit_quiz_attempt(
            user=request.user,
            quiz=quiz,
            submitted_answers=submitted_answers,
        )
    except QuizClosedError as exc:
        return JsonResponse({"error": str(exc)}, status=403)
    except AttemptLimitReachedError as exc:
        return JsonResponse({"error": str(exc)}, status=409)

    best_score = (
        QuizAttempt.objects.filter(user=request.user, quiz=quiz)
        .order_by("-score")
        .values_list("score", flat=True)
        .first()
    )

    return JsonResponse(
        {
            "attempt_number": attempt.attempt_number,
            "score": attempt.score,
            "max_score": attempt.max_score,
            "best_score": best_score,
            "points_awarded": points_awarded,
            "answers_revealed": can_reveal_answers(quiz),
        },
        status=201,
    )
