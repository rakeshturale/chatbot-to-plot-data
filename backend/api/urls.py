from django.urls import path
from .views import analyze_area, test_api

urlpatterns = [
    path("analyze/", analyze_area),
    path("test/", test_api),
]
