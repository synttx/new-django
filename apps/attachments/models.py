   

import os

from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import models


                                                                               
def validate_file_size(value):
                                                           
    max_size = getattr(settings, "FORUM_ATTACHMENT_MAX_SIZE", 5 * 1024 * 1024)
    if value.size > max_size:
        raise ValidationError(
            f"File too large: {value.size / 1024 / 1024:.1f} MB "
            f"(max {max_size / 1024 / 1024:.0f} MB)."
        )


def validate_file_extension(value):
                                                              
    ext = os.path.splitext(value.name)[1].lower()
    allowed = getattr(settings, "FORUM_ALLOWED_EXTENSIONS", [])
    if allowed and ext not in allowed:
        raise ValidationError(
            f"Extension '{ext}' not allowed. Allowed: {', '.join(allowed)}"
        )


                                                                               
class Attachment(models.Model):
           

    file = models.FileField(
        upload_to="attachments/%Y/%m/%d/",
        validators=[validate_file_size, validate_file_extension],
    )
    original_name = models.CharField(max_length=255, blank=True)
    file_size = models.PositiveIntegerField(default=0, help_text="Size in bytes")
    mime_type = models.CharField(max_length=100, blank=True, default="")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attachments",
    )

                                                                           
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Attachment"
        verbose_name_plural = "Attachments"
        indexes = [
            models.Index(fields=["content_type", "object_id"]),
        ]

    def __str__(self):
        return self.original_name or os.path.basename(self.file.name)

    @property
    def extension(self):
        return os.path.splitext(self.file.name)[1].lower()

    @property
    def is_image(self):
        return self.extension in [".jpg", ".jpeg", ".png", ".gif", ".webp"]

    @property
    def size_display(self):
                                       
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        return f"{self.file_size / 1024 / 1024:.1f} MB"
