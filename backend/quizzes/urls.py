from django.urls import path
from . import views

app_name = "quizzes"

urlpatterns = [
    path("<slug:slug>/", views.quiz_detail, name="detail"),
    path("<slug:slug>/submit/", views.quiz_submit, name="submit"),
]
