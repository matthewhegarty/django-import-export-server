from django.conf.urls.static import static
from django.urls import path

from config.settings import base

from .views import ImportView, JobTableView, SubmitJobView

urlpatterns = [
    path("import/", ImportView.as_view(), name="import"),
    path("job-table/", JobTableView.as_view(), name="job_table"),
    path("submit-job/", SubmitJobView.as_view(), name="submit_job"),
] + static(base.STATIC_URL, document_root=base.STATIC_ROOT)
