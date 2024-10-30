from django.views.generic import ListView
from rest_framework.generics import ListAPIView
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework.response import Response

from .models import Import


class Home(ListView):

    template_name = "upload.html"
    queryset = Import.objects.order_by("-created")
    context_object_name = "imports"


class JobTableView(ListAPIView):
    queryset = Import.objects.all()
    renderer_classes = [TemplateHTMLRenderer]

    def get(self, request, *args, **kwargs):
        res = Response({"job_list": self.get_queryset()}, template_name="job_list.html")
        return res
