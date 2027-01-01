from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("", views.history_view, name="history"),
]