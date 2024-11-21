from django.conf.urls.static import static
from django.urls import path

from config.settings import base

from .views import ImportDetailView, ImportListView, JobTableView, SubmitJobView

app_name = "core"

urlpatterns = [
    path("import/", ImportListView.as_view(), name="import_list"),
    path("import/<int:pk>/", ImportDetailView.as_view(), name="import_detail"),
    path("job-table/", JobTableView.as_view(), name="job_table"),
    path("submit-job/", SubmitJobView.as_view(), name="submit_job"),
] + static(base.STATIC_URL, document_root=base.STATIC_ROOT)

if base.DEBUG:
    urlpatterns += static(
        base.MEDIA_URL,
        document_root=base.MEDIA_ROOT,
    )
