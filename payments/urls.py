from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("", views.merchant_payment_view, name="pay"),
]