"""college_management_system URL Configuration - 最简版"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("", include('main_app.urls_basic')),
    path("accounts/", include("django.contrib.auth.urls")),
    path('admin/', admin.site.urls),
]
