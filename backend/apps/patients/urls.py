"""
URL configuration for patients app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AllergyViewSet, InsuranceViewSet, MedicalHistoryViewSet, PatientViewSet

router = DefaultRouter()
router.register(r"", PatientViewSet, basename="patient")
router.register(r"medical-history", MedicalHistoryViewSet, basename="medical-history")
router.register(r"allergies", AllergyViewSet, basename="allergy")
router.register(r"insurance", InsuranceViewSet, basename="insurance")

urlpatterns = [
    path("", include(router.urls)),
]
