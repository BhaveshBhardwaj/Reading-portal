from django.urls import include, path

handler500 = "common.views.server_error"

urlpatterns = [
    path("api/", include("common.urls")),
    path("api/", include("accounts.urls")),
    path("api/", include("catalog.urls")),
    path("api/", include("reading.urls")),
    path("api/", include("engagement.urls")),
    path("api/", include("dashboard.urls")),
]
