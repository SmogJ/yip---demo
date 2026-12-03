from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from content.models import Offering
from quizzes.models import Choice, Question, QuizOccurrence
from quizzes.services import (
    AttemptLimitReachedError,
    QuizClosedError,
    calculate_awarded_points,
    submit_quiz_attempt,
)
from rewards.models import PointLedgerEntry

User = get_user_model()


class QuizWorkflowTests(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(
            username="amina",
            password="StrongTestPassword123!",
            age_verified_18_plus=True,
        )
        self.offering = Offering.objects.create(
            title="Budgeting on an irregular income",
            slug="budgeting-irregular-income",
            kind=Offering.Kind.RECORDED_LESSON,
            access_rule=Offering.AccessRule.FREE,
            is_published=True,
        )
        now = timezone.now()
        self.opens_at = now - timedelta(hours=1)
        self.closes_at = now + timedelta(hours=23)
        self.quiz = QuizOccurrence.objects.create(
            title="Week 1 Quiz",
            slug="week-1-quiz",
            offering=self.offering,
            opens_at=self.opens_at,
            closes_at=self.closes_at,
            max_points=100,
            attempt_limit=2,
            status=QuizOccurrence.Status.PUBLISHED,
        )
        self.q1 = Question.objects.create(quiz=self.quiz, prompt="Q1", order=1, points=1)
        self.q1_right = Choice.objects.create(question=self.q1, text="Right", is_correct=True)
        self.q1_wrong = Choice.objects.create(question=self.q1, text="Wrong", is_correct=False)

        self.q2 = Question.objects.create(quiz=self.quiz, prompt="Q2", order=2, points=1)
        self.q2_right = Choice.objects.create(question=self.q2, text="Right", is_correct=True)
        self.q2_wrong = Choice.objects.create(question=self.q2, text="Wrong", is_correct=False)

        self.q3 = Question.objects.create(quiz=self.quiz, prompt="Q3", order=3, points=1)
        self.q3_right = Choice.objects.create(question=self.q3, text="Right", is_correct=True)
        self.q3_wrong = Choice.objects.create(question=self.q3, text="Wrong", is_correct=False)

    def test_points_formula_rounds_down(self) -> None:
        # 2/3 of 100 = 66.666 -> 66
        self.assertEqual(calculate_awarded_points(2, 3, 100), 66)
        self.assertEqual(calculate_awarded_points(0, 3, 100), 0)
        self.assertEqual(calculate_awarded_points(3, 3, 100), 100)

    def test_window_boundaries_are_enforced(self) -> None:
        with self.assertRaises(QuizClosedError):
            submit_quiz_attempt(
                user=self.user,
                quiz=self.quiz,
                submitted_answers={},
                now=self.opens_at - timedelta(seconds=1),
            )

        # Exclusive closing instant: exactly closes_at must be rejected
        with self.assertRaises(QuizClosedError):
            submit_quiz_attempt(
                user=self.user,
                quiz=self.quiz,
                submitted_answers={},
                now=self.closes_at,
            )

    def test_highest_score_and_ledger_delta(self) -> None:
        # Attempt 1: 1/3 -> floor(33.33) = 33 points
        attempt1, delta1 = submit_quiz_attempt(
            user=self.user,
            quiz=self.quiz,
            submitted_answers={
                str(self.q1.id): self.q1_right.id,
                str(self.q2.id): self.q2_wrong.id,
                str(self.q3.id): self.q3_wrong.id,
            },
        )
        self.assertEqual(attempt1.score, 1)
        self.assertEqual(delta1, 33)

        # Attempt 2: 2/3 -> 66 total, so ledger awards only +33 delta
        attempt2, delta2 = submit_quiz_attempt(
            user=self.user,
            quiz=self.quiz,
            submitted_answers={
                str(self.q1.id): self.q1_right.id,
                str(self.q2.id): self.q2_right.id,
                str(self.q3.id): self.q3_wrong.id,
            },
        )
        self.assertEqual(attempt2.score, 2)
        self.assertEqual(delta2, 33)

        total_points = sum(
            PointLedgerEntry.objects.filter(user=self.user).values_list("delta", flat=True)
        )
        self.assertEqual(total_points, 66)

        # Attempt 3 exceeds attempt_limit=2
        with self.assertRaises(AttemptLimitReachedError):
            submit_quiz_attempt(
                user=self.user,
                quiz=self.quiz,
                submitted_answers={},
            )

    def test_answers_hidden_until_window_closes(self) -> None:
        detail_url = reverse("quizzes:detail", kwargs={"slug": self.quiz.slug})
        resp = self.client.get(detail_url)
        self.assertEqual(resp.status_code, 200)
        payload = resp.json()
        self.assertFalse(payload["answers_revealed"])
        for q in payload["questions"]:
            for c in q["choices"]:
                self.assertNotIn("is_correct", c)

        # Close quiz and verify answers become visible
        self.quiz.status = QuizOccurrence.Status.CLOSED
        self.quiz.save(update_fields=["status"])
        resp_closed = self.client.get(detail_url)
        self.assertTrue(resp_closed.json()["answers_revealed"])
        self.assertIn("is_correct", resp_closed.json()["questions"][0]["choices"][0])

    def test_health_check(self) -> None:
        resp = self.client.get(reverse("health_check"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"status": "ok"})

    def test_pilot_html_flow_and_signup(self) -> None:
        # Anonymous user can browse home and quiz page, but sees sign-in prompt
        home_resp = self.client.get(reverse("home"))
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, self.quiz.title)

        page_url = reverse("quizzes:page", kwargs={"slug": self.quiz.slug})
        anon_page = self.client.get(page_url)
        self.assertEqual(anon_page.status_code, 200)
        self.assertContains(anon_page, "Sign in to take this quiz")
        self.assertNotContains(anon_page, "Answer Key (Window Closed)")

        # Sign up requires 18-30 confirmation
        signup_url = reverse("accounts:signup")
        bad_signup = self.client.post(
            signup_url,
            {
                "username": "tunde",
                "display_name": "Tunde B.",
                "email": "tunde@example.com",
                "password1": "ComplexPass12345!",
                "password2": "ComplexPass12345!",
            },
        )
        self.assertEqual(bad_signup.status_code, 200)
        self.assertFalse(User.objects.filter(username="tunde").exists())

        good_signup = self.client.post(
            signup_url,
            {
                "username": "tunde",
                "display_name": "Tunde B.",
                "email": "tunde@example.com",
                "age_verified_18_plus": "on",
                "password1": "ComplexPass12345!",
                "password2": "ComplexPass12345!",
            },
        )
        self.assertRedirects(good_signup, reverse("accounts:dashboard"))

        # Submit quiz via HTML POST
        submit_resp = self.client.post(
            page_url,
            {
                f"question_{self.q1.id}": str(self.q1_right.id),
                f"question_{self.q2.id}": str(self.q2_right.id),
                f"question_{self.q3.id}": str(self.q3_right.id),
            },
        )
        self.assertRedirects(submit_resp, page_url)

        dash_resp = self.client.get(reverse("accounts:dashboard"))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, "Total Learning Points: <strong>100</strong>", html=False)

    def test_seed_pilot_command_is_idempotent(self) -> None:
        call_command("seed_pilot")
        call_command("seed_pilot")
        self.assertEqual(
            QuizOccurrence.objects.filter(slug="pilot-1-week-1-quiz").count(),
            1,
        )
