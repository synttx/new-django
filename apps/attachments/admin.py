from django.contrib import admin

from .models import Attachment


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = [
        "original_name", "uploaded_by", "content_type",
        "size_display", "mime_type", "created_at",
    ]
    list_filter = ["content_type", "mime_type", "created_at"]
    search_fields = ["original_name", "uploaded_by__username"]
    readonly_fields = ["file_size", "mime_type", "original_name", "created_at"]
    raw_id_fields = ["uploaded_by"]
