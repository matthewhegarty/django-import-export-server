import logging

from django.db import models
from django.db.models import JSONField

from server.core import forms

logger = logging.getLogger(__name__)


class ValidEmptyJSONField(JSONField):
    """
    Overridden to permit valid empty JSON in the Django console.
    """

    empty_values = [None, "", [], ()]

    def formfield(self, **kwargs):
        return super().formfield(**{"form_class": forms.ValidEmptyJSONField, **kwargs})


class Import(models.Model):
    """
    Represents an import request.
    """

    RECEIVED = 1
    UPLOADED = 2
    SUBMITTED = 3
    PROCESSING = 4
    COMPLETED = 5
    FAILED = 6
    statuses = (
        (RECEIVED, "Received"),
        (UPLOADED, "Uploaded"),
        (SUBMITTED, "Submitted"),
        (PROCESSING, "Processing"),
        (COMPLETED, "Completed"),
        (FAILED, "Failed"),
    )
    file = models.FileField(null=False, blank=False)
    # record filename separately as stored `file` may be allocated a temporary name during storage
    filename = models.CharField(max_length=256, null=False, blank=False)
    model_name = models.CharField(max_length=64)
    status = models.PositiveSmallIntegerField(choices=statuses, null=True, blank=True)
    message = ValidEmptyJSONField(default=dict)
    invalid_text = models.TextField(null=True, blank=True)
    error_text = models.TextField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    started = models.DateTimeField(null=True, blank=True)
    completed = models.DateTimeField(null=True, blank=True)
    duration = models.DurationField(null=True, blank=True)
    updated = models.DateTimeField(auto_now=True)

    def save(self, **kwargs):
        logger.debug("(%s) save(): status='%s'", self.id, self.get_status_display())
        super().save(**kwargs)

    def is_completed(self):
        return self.status == Import.COMPLETED

    def is_processing(self):
        return self.status == Import.PROCESSING

    def is_submitted(self):
        return self.status == Import.SUBMITTED

    def is_uploaded(self):
        return self.status == Import.UPLOADED

    def __str__(self):
        return self.filename
