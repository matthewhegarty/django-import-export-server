import logging

from core.models import Import
from django.db import transaction
from django.urls import reverse
from django_htmx.http import trigger_client_event
from importapi.serializers import ImportSerializer
from rest_framework import exceptions, status
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ReadOnlyModelViewSet

from server.core.tasks import import_task

logger = logging.getLogger(__name__)


class ImportView(APIView):
    parser_classes = (MultiPartParser,)

    def post(self, request):
        """
        Handles upload of the file attachment.
        """
        imp = None
        file = request.data.get("file")
        if not file:
            raise exceptions.APIException

        import_qs = Import.objects.filter(file=file.name)
        if len(import_qs) > 1:
            raise exceptions.APIException(
                "too many Import entries (filename=%s)", file.name
            )
        if len(import_qs) == 1:
            # this is a file that we have already processed (either successfully or unsuccessfully),
            # or it is currently being processed
            imp = import_qs.first()
            logger.warning(
                "duplicate request: log_id=%s has status of '%s'",
                imp.id,
                imp.get_status_display(),
            )
        else:
            with transaction.atomic():
                logger.debug("creating log instance for file: %s", file.name)
                imp = Import.objects.create(
                    file=file,
                    filename=file.name,
                    status=Import.UPLOADED,
                )
                logger.info("created import instance (imp.id=%s)", imp.id)

                active_imports = (
                    Import.objects.select_for_update()
                    .filter(
                        status__in=[
                            Import.SUBMITTED,
                            Import.PROCESSING,
                            Import.UPLOADED,
                        ],
                    )
                    .order_by("id")
                )
                logger.debug("read %s active imports", len(active_imports))
                # with transaction.atomic():
                #     try:
                #         _process_active_imports(active_imports, dry_run=True)
                #     except Exception:
                #         logger.exception("failed to enqueue job")
                #         imp.status = Import.FAILED
                #         imp.save()

        res = Response(status=status.HTTP_202_ACCEPTED)
        loc = reverse("job-detail", kwargs={"pk": imp.id})
        logger.debug("location: %s", loc)
        res["Location"] = loc
        return res


class MultiImportView(APIView):
    """Handle multiple files submitted via HTTP upload."""

    parser_classes = (MultiPartParser,)

    def post(self, request):
        """
        Handles upload of the file attachment.
        """
        imp = None
        files = request.data.getlist("files")
        if not files:
            raise exceptions.APIException

        for file in files:
            import_qs = Import.objects.filter(file=file.name)
            if len(import_qs) > 1:
                raise exceptions.APIException(
                    "too many Import entries (filename=%s)", file.name
                )
            if len(import_qs) == 1:
                # this is a file that we have already processed (either successfully or unsuccessfully),
                # or it is currently being processed
                imp = import_qs.first()
                logger.warning(
                    "duplicate request: log_id=%s has status of '%s'",
                    imp.id,
                    imp.get_status_display(),
                )
            else:
                with transaction.atomic():
                    logger.debug("creating log instance for file: %s", file.name)
                    imp = Import.objects.create(
                        file=file,
                        filename=file.name,
                        status=Import.UPLOADED,
                    )
                    logger.info("created import instance (imp.id=%s)", imp.id)

                    active_imports = (
                        Import.objects.select_for_update()
                        .filter(
                            status__in=[
                                Import.SUBMITTED,
                                Import.PROCESSING,
                                Import.UPLOADED,
                            ],
                        )
                        .order_by("id")
                    )
                    logger.debug("read %s active imports", len(active_imports))
                    with transaction.atomic():
                        try:
                            self._process_active_imports(active_imports, dry_run=True)
                        except Exception:
                            logger.exception("failed to enqueue job")
                            imp.status = Import.FAILED
                            imp.save()

        res = Response(status=status.HTTP_200_OK)
        return trigger_client_event(
            res,
            "refresh-job-table",
        )

    def _process_active_imports(self, imports, dry_run=False):
        for imp in imports:
            if imp.status in [
                Import.SUBMITTED,
                Import.PROCESSING,
            ]:
                logger.warning(
                    "(%s): Not submitting Import - " "is currently in '%s' state",
                    imp.id,
                    imp.get_status_display(),
                )
                return
            if imp.status == Import.UPLOADED:
                logger.debug("(%s): submitting import job via celery", imp.id)
                imp.status = Import.SUBMITTED
                imp.save()
                import_task.enqueue(imp.id, dry_run=dry_run)
                logger.debug("(%s): submitted import job via celery", imp.id)
                # return so that no additional 'uploaded' jobs are submitted
                return
            raise exceptions.APIException("invalid state" + imp.get_status_display())


class JobViewSet(ReadOnlyModelViewSet):
    serializer_class = ImportSerializer

    def get_queryset(self):
        return Import.objects.all().order_by("-created")
