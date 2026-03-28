"""
URL configuration for departments app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BedAllocationViewSet, BedViewSet, DepartmentViewSet, WardViewSet

router = DefaultRouter()
router.register(r"wards", WardViewSet, basename="ward")
router.register(r"beds", BedViewSet, basename="bed")
router.register(r"allocations", BedAllocationViewSet, basename="bed-allocation")
router.register(r"", DepartmentViewSet, basename="department")

urlpatterns = [
    path("", include(router.urls)),
]
