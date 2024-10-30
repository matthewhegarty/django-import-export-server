from django.urls import path

from .views import Home, JobTableView

urlpatterns = [
    path("", Home.as_view(), name="home"),
    path("job-table/", JobTableView.as_view(), name="job_table"),
]
