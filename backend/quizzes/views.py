from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from content.models import Offering
from .models import QuizAttempt, QuizOccurrence
from .services import (
    AttemptLimitReachedError,
    QuizClosedError,
    can_reveal_answers,
    is_quiz_open,
    submit_quiz_attempt,
)


@require_GET
def home_view(request):
    """Render Pilot #1 landing page with published lessons and weekly quizzes."""
    offerings = Offering.objects.filter(is_published=True).order_by("-created_at")
    quizzes = (
        QuizOccurrence.objects.exclude(status=QuizOccurrence.Status.DRAFT)
        .select_related("offering")
        .order_by("-opens_at")
    )
    return render(
        request,
        "quizzes/home.html",
        {"offerings": offerings, "quizzes": quizzes},
    )


def quiz_page(request, slug: str):
    """Server-rendered Pilot #1 lesson + quiz participation page."""
    quiz = get_object_or_404(
        QuizOccurrence.objects.select_related("offering").prefetch_related("questions__choices"),
        slug=slug,
    )
    now = timezone.now()
    quiz_open = is_quiz_open(quiz, now)
    reveal = can_reveal_answers(quiz, now)

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"/accounts/login/?next={request.path}")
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
            messages.success(
                request,
                f"Attempt #{attempt.attempt_number} recorded: {attempt.score}/{attempt.max_score} "
                f"(+{points_awarded} points).",
            )
        except (QuizClosedError, AttemptLimitReachedError) as exc:
            messages.error(request, str(exc))
        return redirect("quizzes:page", slug=quiz.slug)

    attempts = []
    best_score = None
    attempts_remaining = quiz.attempt_limit
    if request.user.is_authenticated:
        attempts = list(
            QuizAttempt.objects.filter(user=request.user, quiz=quiz).order_by("attempt_number")
        )
        attempts_remaining = max(0, quiz.attempt_limit - len(attempts))
        if attempts:
            best_score = max(a.score for a in attempts)

    return render(
        request,
        "quizzes/quiz_page.html",
        {
            "quiz": quiz,
            "questions": quiz.questions.all().order_by("order", "id"),
            "is_open": quiz_open,
            "answers_revealed": reveal,
            "attempts": attempts,
            "best_score": best_score,
            "attempts_remaining": attempts_remaining,
            "can_submit": request.user.is_authenticated and quiz_open and attempts_remaining > 0,
        },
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
