"""Root URL configuration for YIP modular monolith."""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


from quizzes.views import home_view


def health_check(_request):
    """Lightweight liveness endpoint for managed hosting health checks."""
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("", home_view, name="home"),
    path("healthz/", health_check, name="health_check"),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("accounts/", include("django.contrib.auth.urls")),
    path("quizzes/", include("quizzes.urls")),
]
