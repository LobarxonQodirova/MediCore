"""
URL configuration for doctors app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DoctorScheduleViewSet, DoctorViewSet, SpecializationViewSet

router = DefaultRouter()
router.register(r"specializations", SpecializationViewSet, basename="specialization")
router.register(r"schedules", DoctorScheduleViewSet, basename="doctor-schedule")
router.register(r"", DoctorViewSet, basename="doctor")

urlpatterns = [
    path("", include(router.urls)),
]
