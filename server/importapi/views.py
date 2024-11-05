import logging

from core.models import Import
from django.db import transaction
from django.urls import reverse
from importapi.serializers import ImportSerializer
from rest_framework import exceptions, status
from rest_framework.parsers import FileUploadParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ReadOnlyModelViewSet

from server.core.tasks import import_task

logger = logging.getLogger("importapi")


class ImportView(APIView):
    parser_classes = (FileUploadParser,)

    def post(self, request):
        """
        Handles upload of the file attachment.
        """
        imp = None
        file = request.FILES.get("file", None)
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

                try:
                    imp.status = Import.SUBMITTED
                    imp.save()
                    import_task.enqueue(imp.id)
                except Exception:
                    logger.exception("failed to enqueue job")
                    imp.status = Import.FAILED
                    imp.save()

        res = Response(status=status.HTTP_202_ACCEPTED)
        loc = reverse("job-detail", kwargs={"pk": imp.id})
        logger.debug("location: %s", loc)
        res["Location"] = loc
        return res


class JobViewSet(ReadOnlyModelViewSet):
    serializer_class = ImportSerializer

    def get_queryset(self):
        return Import.objects.all().order_by("-created")
