from django.urls import path

from dashboard.views import AdminDashboardView, ReaderDashboardView

urlpatterns = [
    path("dashboard/reader/", ReaderDashboardView.as_view(), name="dashboard-reader"),
    path("dashboard/admin/", AdminDashboardView.as_view(), name="dashboard-admin"),
]
