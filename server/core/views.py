from django.views.generic import ListView

from .models import Import


class Home(ListView):

    template_name = "home.html"
    queryset = Import.objects.order_by("-created")
    context_object_name = "imports"
