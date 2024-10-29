import logging

from core.models import Import
from django.db import transaction
from django.urls import reverse
from importapi.serializers import ImportSerializer
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ReadOnlyModelViewSet

logger = logging.getLogger("importapi")


class ImportView(APIView):
    def post(self, request):
        """
        Handles upload of the file attachment.
        """
        file = request.FILES.get("file", None)
        if not file:
            raise exceptions.APIException

        import_qs = Import.objects.filter(filename=file.name)
        if len(import_qs) > 1:
            raise exceptions.APIException(
                "too many UploadLog entries (filename=%s)", file.name
            )
        if len(import_qs) == 1:
            # this is a file that we have already processed (either successfully or unsuccessfully),
            # or it is currently being processed
            log = import_qs.first()
            logger.warning(
                "duplicate request: log_id=%s has status of '%s'",
                log.id,
                log.get_status_display(),
            )
        else:
            with transaction.atomic():
                try:
                    logger.debug("creating log instance for file: %s", file.name)
                    imp = Import.objects.create(
                        file=file,
                        filename=file.name,
                        status=Import.UPLOADED,
                    )
                    logger.info("created import instance (imp.id=%s)", imp.id)
                except Exception as e:
                    logger.exception("failed to create Import instance")
                    raise exceptions.APIException(
                        "upload failed - please try again"
                    ) from e

            # if not log.organisation.submit_upload_logs():
            #     logger.warning("submission of UploadLogs is disabled")
            # else:
            #     logger.info("upload complete - submitting batch jobs")
            #     try:
            #         dry_run = "dry-run" in request.query_params
            #         if log.organisation.use_aws_batch() is True:
            #             self._submit_aws_batch_job(log, dry_run=dry_run)
            #         else:
            #             self._submit_celery_jobs(log.organisation_id, dry_run=dry_run)
            #     except Exception:
            #         logger.exception("failed to submit batch job")
            #         log.status = UploadLog.FAILED
            #         log.save()

        res = Response(status=status.HTTP_202_ACCEPTED)
        loc = reverse("job-detail", kwargs={"import_id": imp.id})
        logger.debug("location: %s", loc)
        res["Location"] = loc
        return res


class JobViewSet(ReadOnlyModelViewSet):
    serializer_class = ImportSerializer

    def get_queryset(self):
        return Import.objects.all().order_by("-created")
