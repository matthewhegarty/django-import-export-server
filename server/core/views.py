import logging

from django.views.generic import DetailView, ListView
from django_htmx.http import trigger_client_event
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Import
from .tasks import import_task

logger = logging.getLogger(__name__)


class ImportListView(ListView):
    queryset = Import.objects.order_by("created")
    context_object_name = "imports"


class ImportDetailView(DetailView):
    model = Import


class JobTableView(ListAPIView):
    queryset = Import.objects.all().order_by("created")
    renderer_classes = [TemplateHTMLRenderer]

    def get(self, request, *args, **kwargs):
        res = Response(
            {"imports": self.get_queryset()}, template_name="core/job_list.html"
        )
        return res


class SubmitJobView(APIView):
    """Allows job to be resubmitted"""

    # authentication_classes = [SessionAuthentication]
    # permission_classes = [IsAuthenticated]
    allowed_methods = ("POST",)

    def post(self, request, *args, **kwargs):
        logger.debug("received request %s", request.data)

        imp = Import.objects.get(id=request.data["impId"])
        imp.status = Import.SUBMITTED
        imp.save()
        import_task.enqueue(imp.id)

        res = Response(status=status.HTTP_200_OK)
        return trigger_client_event(
            res,
            "refresh-job-table",
        )
