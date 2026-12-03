from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import redirect, render

from quizzes.models import QuizAttempt
from rewards.models import PointLedgerEntry
from .forms import PilotSignUpForm


def signup_view(request):
    """Register a Pilot #1 participant (18-30) and sign them in."""
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = PilotSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("accounts:dashboard")
    else:
        form = PilotSignUpForm()

    return render(request, "accounts/signup.html", {"form": form})


@login_required
def dashboard_view(request):
    """Show the participant's quiz attempts and append-only points ledger."""
    attempts = (
        QuizAttempt.objects.filter(user=request.user)
        .select_related("quiz")
        .order_by("-submitted_at")
    )
    ledger_entries = (
        PointLedgerEntry.objects.filter(user=request.user)
        .select_related("quiz_attempt__quiz")
        .order_by("-created_at")
    )
    total_points = ledger_entries.aggregate(total=Sum("delta"))["total"] or 0

    return render(
        request,
        "accounts/dashboard.html",
        {
            "attempts": attempts,
            "ledger_entries": ledger_entries,
            "total_points": total_points,
        },
    )
