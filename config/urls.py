from django.contrib import admin
from django.shortcuts import redirect
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", lambda request: redirect("users:login")),
    path("users/", include("users.urls")),
    path("wallets/", include("wallets.urls")),
    path("exchange/", include("exchange.urls")),
    path("transfers/", include("transfers.urls")),
    path("payments/", include("payments.urls")),
    path("reports/", include("reports.urls")),
]