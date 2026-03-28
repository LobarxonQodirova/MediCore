"""
URL configuration for records app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DiagnosisViewSet,
    LabOrderViewSet,
    LabResultViewSet,
    MedicalRecordViewSet,
    PrescriptionViewSet,
)

router = DefaultRouter()
router.register(r"diagnoses", DiagnosisViewSet, basename="diagnosis")
router.register(r"prescriptions", PrescriptionViewSet, basename="prescription")
router.register(r"lab-orders", LabOrderViewSet, basename="lab-order")
router.register(r"lab-results", LabResultViewSet, basename="lab-result")
router.register(r"", MedicalRecordViewSet, basename="medical-record")

urlpatterns = [
    path("", include(router.urls)),
]
