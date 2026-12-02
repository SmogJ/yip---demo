from django.contrib import admin
from .models import Choice, Question, QuizAttempt, QuizOccurrence


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("quiz", "order", "points", "prompt")
    list_filter = ("quiz",)
    inlines = [ChoiceInline]


@admin.register(QuizOccurrence)
class QuizOccurrenceAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "opens_at", "closes_at", "max_points", "attempt_limit", "is_free_for_pilot")
    list_filter = ("status", "is_free_for_pilot")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "quiz", "attempt_number", "score", "max_score", "submitted_at")
    list_filter = ("quiz",)
    readonly_fields = ("user", "quiz", "attempt_number", "score", "max_score", "answers", "submitted_at")
