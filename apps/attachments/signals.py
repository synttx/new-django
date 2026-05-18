   

import mimetypes
import os

from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver

from .models import Attachment


@receiver(pre_save, sender=Attachment)
def compute_file_metadata(sender, instance, **kwargs):
                                                                         
    if instance.file:
        if not instance.original_name:
            instance.original_name = os.path.basename(instance.file.name)
        if not instance.file_size and hasattr(instance.file, "size"):
            instance.file_size = instance.file.size
        if not instance.mime_type:
            mime, _ = mimetypes.guess_type(instance.file.name)
            instance.mime_type = mime or "application/octet-stream"


@receiver(post_delete, sender=Attachment)
def delete_file_on_record_delete(sender, instance, **kwargs):
                                                                         
    if instance.file:
        if os.path.isfile(instance.file.path):
            os.remove(instance.file.path)
