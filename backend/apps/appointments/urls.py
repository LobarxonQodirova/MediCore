"""
URL configuration for appointments app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AppointmentSlotViewSet, AppointmentViewSet

router = DefaultRouter()
router.register(r"slots", AppointmentSlotViewSet, basename="appointment-slot")
router.register(r"", AppointmentViewSet, basename="appointment")

urlpatterns = [
    path("", include(router.urls)),
]
