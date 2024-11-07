import logging

from django.views.generic import ListView
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Import
from .tasks import import_task

logger = logging.getLogger(__name__)


class ImportView(ListView):

    template_name = "upload.html"
    queryset = Import.objects.order_by("-created")
    context_object_name = "imports"


class JobTableView(ListAPIView):
    queryset = Import.objects.all()
    renderer_classes = [TemplateHTMLRenderer]

    def get(self, request, *args, **kwargs):
        res = Response({"job_list": self.get_queryset()}, template_name="job_list.html")
        return res


class SubmitJobView(APIView):
    """Allows job to be resubmitted"""

    # authentication_classes = [SessionAuthentication]
    # permission_classes = [IsAuthenticated]
    allowed_methods = ("POST",)

    def post(self, request, *args, **kwargs):
        logger.debug("received request %s", request.data)

        imp = Import.objects.get(id=request.data["jobId"])
        if imp.status not in [Import.SUBMITTED]:
            imp.status = Import.SUBMITTED
            imp.save()
            import_task.enqueue(imp.id)
        else:
            logger.debug(
                "Not updating Import id='%s': already has status '%s'",
                imp.id,
                imp.get_status_display(),
            )
        return Response(data=imp.get_status_display(), status=status.HTTP_200_OK)
