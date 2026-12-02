from django.contrib import admin
from .models import Offering


@admin.register(Offering)
class OfferingAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "access_rule", "is_published", "updated_at")
    list_filter = ("kind", "access_rule", "is_published")
    prepopulated_fields = {"slug": ("title",)}
