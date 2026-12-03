"""Seed sample Pilot #1 lesson and weekly quiz data for local/staging testing."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from content.models import Offering
from quizzes.models import Choice, Question, QuizOccurrence


class Command(BaseCommand):
    help = "Idempotently seed a sample Pilot #1 free lesson and Week 1 quiz."

    def handle(self, *args, **options) -> None:
        offering, _ = Offering.objects.get_or_create(
            slug="pilot-1-budgeting-irregular-income",
            defaults={
                "title": "Budgeting on an Irregular Income",
                "kind": Offering.Kind.RECORDED_LESSON,
                "access_rule": Offering.AccessRule.FREE,
                "description": (
                    "A practical framework for setting aside savings and covering essentials "
                    "when your freelance or side-hustle income varies month to month."
                ),
                "is_published": True,
            },
        )

        now = timezone.now()
        quiz, created = QuizOccurrence.objects.get_or_create(
            slug="pilot-1-week-1-quiz",
            defaults={
                "title": "Pilot #1 — Week 1 Financial Literacy Quiz",
                "description": "Test what you learned from this week's budgeting lesson.",
                "offering": offering,
                "opens_at": now - timedelta(hours=1),
                "closes_at": now + timedelta(days=7),
                "max_points": 100,
                "attempt_limit": 1,
                "is_free_for_pilot": True,
                "status": QuizOccurrence.Status.PUBLISHED,
            },
        )

        if created:
            q1 = Question.objects.create(
                quiz=quiz,
                order=1,
                points=1,
                prompt="When income varies month to month, what should your baseline budget be based on?",
            )
            Choice.objects.create(question=q1, text="Your lowest reliable monthly income", is_correct=True)
            Choice.objects.create(question=q1, text="Your single highest earning month", is_correct=False)
            Choice.objects.create(question=q1, text="Unconfirmed future promises", is_correct=False)

            q2 = Question.objects.create(
                quiz=quiz,
                order=2,
                points=1,
                prompt="What is the primary purpose of an emergency fund?",
            )
            Choice.objects.create(question=q2, text="Covering unexpected essential expenses without debt", is_correct=True)
            Choice.objects.create(question=q2, text="Chasing high-risk quick-return schemes", is_correct=False)
            Choice.objects.create(question=q2, text="Impulse weekend spending", is_correct=False)

            q3 = Question.objects.create(
                quiz=quiz,
                order=3,
                points=1,
                prompt="Why should personal and business/freelance cash be tracked separately?",
            )
            Choice.objects.create(question=q3, text="To know real profit and avoid spending operating cash", is_correct=True)
            Choice.objects.create(question=q3, text="Because it makes taxes and pricing harder", is_correct=False)
            Choice.objects.create(question=q3, text="There is no difference between them", is_correct=False)

        self.stdout.write(self.style.SUCCESS(f"Pilot #1 seed ready: {offering.slug} / {quiz.slug}"))
