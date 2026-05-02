"""main_app URL Configuration"""

from django.urls import path, include

urlpatterns = [
    path("", include("main_app.urls_basic")),
]
