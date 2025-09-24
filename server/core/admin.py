from django.contrib import admin

from .models import Import


@admin.register(Import)
class ImportAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "filename",
        "get_status_display",
        "created",
        "started",
        "completed",
        "duration",
    ]
    list_filter = ["status", "created"]
    search_fields = ["filename"]
    readonly_fields = ["created", "updated", "started", "completed", "duration"]
    ordering = ["-created"]

    fieldsets = (
        ("File Information", {"fields": ("file", "filename", "model_name")}),
        ("Status", {"fields": ("status", "message", "invalid_text", "error_text")}),
        (
            "Timestamps",
            {
                "fields": ("created", "updated", "started", "completed", "duration"),
                "classes": ("collapse",),
            },
        ),
    )
