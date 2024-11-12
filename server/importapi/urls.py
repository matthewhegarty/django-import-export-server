from django.urls import include, path
from importapi.views import ImportView, JobViewSet, MultiImportView
from rest_framework import routers

router = routers.SimpleRouter()
router.register(r"job", JobViewSet, basename="job")

paths = [
    path("multi-import/", MultiImportView.as_view(), name="multi-import"),
    path("import/", ImportView.as_view(), name="import"),
]
paths += router.urls

urlpatterns = [path("v1/", include(paths))]
