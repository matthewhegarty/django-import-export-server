from core.models import Import
from django.db.models.fields import IntegerField
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer


class ImportSerializer(ModelSerializer):

    id = IntegerField()
    status = serializers.SerializerMethodField()
    errorMessage = serializers.SerializerMethodField()
    errors = serializers.SerializerMethodField()
    numNewRows = serializers.SerializerMethodField()
    numUpdateRows = serializers.SerializerMethodField()
    numInvalidRows = serializers.SerializerMethodField()
    numErrorRows = serializers.SerializerMethodField()
    numSkippedRows = serializers.SerializerMethodField()

    def _get_message_dict(self, upload_log):
        return getattr(upload_log, "message", {})

    def get_status(self, upload_log):
        return upload_log.get_status_display().lower()

    def get_errorMessage(self, upload_log):
        return self._get_message_dict(upload_log).get("errorMessage", "")

    def get_errors(self, upload_log):
        return self._get_message_dict(upload_log).get("errors", [])

    def get_numNewRows(self, upload_log):
        return self._get_message_dict(upload_log).get("numNewRows", 0)

    def get_numUpdateRows(self, upload_log):
        return self._get_message_dict(upload_log).get("numUpdateRows", 0)

    def get_numInvalidRows(self, upload_log):
        return self._get_message_dict(upload_log).get("numInvalidRows", 0)

    def get_numErrorRows(self, upload_log):
        return self._get_message_dict(upload_log).get("numErrorRows", 0)

    def get_numSkippedRows(self, upload_log):
        return self._get_message_dict(upload_log).get("numSkippedRows", 0)

    class Meta:
        model = Import
        fields = [
            "id",
            "status",
            "errorMessage",
            "errors",
            "numNewRows",
            "numUpdateRows",
            "numInvalidRows",
            "numErrorRows",
            "numSkippedRows",
        ]
