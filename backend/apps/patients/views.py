"""
Views for patients app.
"""

from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import CanManagePatients, IsAdminOrReadOnly

from .models import Allergy, Insurance, MedicalHistory, Patient
from .serializers import (
    AllergySerializer,
    InsuranceSerializer,
    MedicalHistorySerializer,
    PatientCreateSerializer,
    PatientDetailSerializer,
    PatientListSerializer,
)


class PatientViewSet(viewsets.ModelViewSet):
    """ViewSet for managing patient records."""

    queryset = Patient.objects.all()
    permission_classes = [CanManagePatients]
    filterset_fields = ["status", "gender", "blood_group", "city", "state"]
    search_fields = ["mrn", "first_name", "last_name", "phone", "email"]
    ordering_fields = ["registered_at", "last_name", "first_name", "date_of_birth"]
    ordering = ["-registered_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return PatientListSerializer
        if self.action == "create":
            return PatientCreateSerializer
        return PatientDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        patient = serializer.save()
        return Response(
            {
                "success": True,
                "message": "Patient registered successfully.",
                "data": PatientDetailSerializer(patient).data,
            },
            status=status.HTTP_201_CREATED,
        )

    def destroy(self, request, *args, **kwargs):
        """Soft delete: mark patient as inactive instead of removing."""
        patient = self.get_object()
        patient.status = Patient.Status.INACTIVE
        patient.save()
        return Response(
            {"success": True, "message": "Patient deactivated successfully."},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["get"])
    def medical_history(self, request, pk=None):
        """Get all medical history entries for a specific patient."""
        patient = self.get_object()
        histories = patient.medical_histories.all()
        serializer = MedicalHistorySerializer(histories, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=True, methods=["get"])
    def allergies(self, request, pk=None):
        """Get all allergy records for a specific patient."""
        patient = self.get_object()
        allergies = patient.allergies.filter(is_active=True)
        serializer = AllergySerializer(allergies, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=True, methods=["get"])
    def insurance(self, request, pk=None):
        """Get all insurance records for a specific patient."""
        patient = self.get_object()
        insurance_records = patient.insurance_records.all()
        serializer = InsuranceSerializer(insurance_records, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=False, methods=["get"])
    def search(self, request):
        """Advanced patient search by MRN, name, phone, or email."""
        query = request.query_params.get("q", "").strip()
        if not query:
            return Response(
                {"success": False, "message": "Search query is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        patients = Patient.objects.filter(
            Q(mrn__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(phone__icontains=query)
            | Q(email__icontains=query)
        )[:20]
        serializer = PatientListSerializer(patients, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=False, methods=["get"])
    def statistics(self, request):
        """Get patient registration statistics."""
        from django.db.models import Count
        from django.utils import timezone

        today = timezone.now().date()
        total = Patient.objects.count()
        active = Patient.objects.filter(status=Patient.Status.ACTIVE).count()
        registered_today = Patient.objects.filter(
            registered_at__date=today
        ).count()
        by_gender = Patient.objects.values("gender").annotate(count=Count("id"))

        return Response({
            "success": True,
            "data": {
                "total_patients": total,
                "active_patients": active,
                "registered_today": registered_today,
                "by_gender": {item["gender"]: item["count"] for item in by_gender},
            },
        })


class MedicalHistoryViewSet(viewsets.ModelViewSet):
    """ViewSet for managing medical history records."""

    queryset = MedicalHistory.objects.select_related("patient", "recorded_by").all()
    serializer_class = MedicalHistorySerializer
    permission_classes = [CanManagePatients]
    filterset_fields = ["patient", "condition_type", "is_resolved"]
    search_fields = ["condition_name", "description"]
    ordering = ["-diagnosed_date"]


class AllergyViewSet(viewsets.ModelViewSet):
    """ViewSet for managing allergy records."""

    queryset = Allergy.objects.select_related("patient", "recorded_by").all()
    serializer_class = AllergySerializer
    permission_classes = [CanManagePatients]
    filterset_fields = ["patient", "allergy_type", "severity", "is_active"]
    search_fields = ["allergen", "reaction"]
    ordering = ["-severity"]


class InsuranceViewSet(viewsets.ModelViewSet):
    """ViewSet for managing insurance records."""

    queryset = Insurance.objects.select_related("patient").all()
    serializer_class = InsuranceSerializer
    permission_classes = [CanManagePatients]
    filterset_fields = ["patient", "status", "is_primary", "coverage_type"]
    search_fields = ["provider_name", "policy_number"]
    ordering = ["-is_primary", "-effective_date"]
