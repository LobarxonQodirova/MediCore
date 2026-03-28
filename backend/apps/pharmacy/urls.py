"""
URL configuration for pharmacy app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DispensationViewSet, MedicineStockViewSet, MedicineViewSet

router = DefaultRouter()
router.register(r"stock", MedicineStockViewSet, basename="medicine-stock")
router.register(r"dispensations", DispensationViewSet, basename="dispensation")
router.register(r"", MedicineViewSet, basename="medicine")

urlpatterns = [
    path("", include(router.urls)),
]
