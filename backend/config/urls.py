from django.urls import include, path

handler500 = "common.views.server_error"

urlpatterns = [
    path("api/", include("common.urls")),
    path("api/", include("accounts.urls")),
]
