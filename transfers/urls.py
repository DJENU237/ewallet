from django.urls import path

from . import views

app_name = "transfers"

urlpatterns = [
    path("", views.transfer_quote_view, name="quote"),
]