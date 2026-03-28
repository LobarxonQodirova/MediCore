"""
Views for records app.
"""

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import CanManageLab, IsClinicalStaff, IsMedicalStaff

from .models import Diagnosis, LabOrder, LabResult, MedicalRecord, Prescription
from .serializers import (
    DiagnosisSerializer,
    LabOrderSerializer,
    LabResultSerializer,
    MedicalRecordDetailSerializer,
    MedicalRecordListSerializer,
    PrescriptionSerializer,
)


class MedicalRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for managing medical records."""

    queryset = MedicalRecord.objects.select_related(
        "patient", "doctor", "doctor__user", "appointment",
    ).prefetch_related("diagnoses", "prescriptions", "lab_orders").all()
    permission_classes = [IsMedicalStaff]
    filterset_fields = ["patient", "doctor", "visit_type", "is_finalized"]
    search_fields = [
        "patient__first_name", "patient__last_name", "patient__mrn",
        "chief_complaint", "assessment",
    ]
    ordering_fields = ["visit_date", "created_at"]
    ordering = ["-visit_date"]

    def get_serializer_class(self):
        if self.action == "list":
            return MedicalRecordListSerializer
        return MedicalRecordDetailSerializer

    @action(detail=True, methods=["post"])
    def finalize(self, request, pk=None):
        """Finalize a medical record, preventing further edits."""
        record = self.get_object()
        if record.is_finalized:
            return Response(
                {"success": False, "message": "Record is already finalized."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        record.is_finalized = True
        record.finalized_at = timezone.now()
        record.save()
        return Response({
            "success": True,
            "message": "Medical record finalized.",
            "data": MedicalRecordDetailSerializer(record).data,
        })

    @action(detail=False, methods=["get"], url_path="patient/(?P<patient_id>[^/.]+)")
    def by_patient(self, request, patient_id=None):
        """Get all medical records for a specific patient."""
        records = self.get_queryset().filter(patient_id=patient_id)
        page = self.paginate_queryset(records)
        if page is not None:
            serializer = MedicalRecordListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = MedicalRecordListSerializer(records, many=True)
        return Response({"success": True, "data": serializer.data})


class DiagnosisViewSet(viewsets.ModelViewSet):
    """ViewSet for managing diagnoses."""

    queryset = Diagnosis.objects.select_related(
        "medical_record", "medical_record__patient", "diagnosed_by",
    ).all()
    serializer_class = DiagnosisSerializer
    permission_classes = [IsMedicalStaff]
    filterset_fields = [
        "medical_record", "diagnosis_type", "severity", "is_chronic",
    ]
    search_fields = ["name", "icd_code", "description"]
    ordering = ["diagnosis_type", "-created_at"]


class PrescriptionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing prescriptions."""

    queryset = Prescription.objects.select_related(
        "medical_record", "medical_record__patient", "medicine", "prescribed_by",
    ).all()
    serializer_class = PrescriptionSerializer
    permission_classes = [IsMedicalStaff]
    filterset_fields = [
        "medical_record", "status", "is_dispensed", "is_refillable",
    ]
    search_fields = ["medicine_name", "dosage"]
    ordering = ["-created_at"]

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Cancel a prescription."""
        prescription = self.get_object()
        if prescription.status == Prescription.Status.CANCELLED:
            return Response(
                {"success": False, "message": "Prescription is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if prescription.is_dispensed:
            return Response(
                {"success": False, "message": "Cannot cancel a dispensed prescription."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        prescription.status = Prescription.Status.CANCELLED
        prescription.save()
        return Response({
            "success": True,
            "message": "Prescription cancelled.",
            "data": PrescriptionSerializer(prescription).data,
        })

    @action(detail=False, methods=["get"], url_path="patient/(?P<patient_id>[^/.]+)")
    def by_patient(self, request, patient_id=None):
        """Get active prescriptions for a patient."""
        prescriptions = self.get_queryset().filter(
            medical_record__patient_id=patient_id,
            status=Prescription.Status.ACTIVE,
        )
        serializer = PrescriptionSerializer(prescriptions, many=True)
        return Response({"success": True, "data": serializer.data})


class LabOrderViewSet(viewsets.ModelViewSet):
    """ViewSet for managing lab orders."""

    queryset = LabOrder.objects.select_related(
        "medical_record", "patient", "ordered_by", "collected_by",
    ).all()
    serializer_class = LabOrderSerializer
    permission_classes = [CanManageLab]
    filterset_fields = [
        "patient", "medical_record", "status", "priority", "test_category",
    ]
    search_fields = ["test_name", "test_code", "patient__mrn"]
    ordering = ["-created_at"]

    @action(detail=True, methods=["post"])
    def collect_sample(self, request, pk=None):
        """Mark sample as collected for a lab order."""
        order = self.get_object()
        if order.status != LabOrder.Status.ORDERED:
            return Response(
                {"success": False, "message": "Sample can only be collected for ordered tests."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        order.status = LabOrder.Status.COLLECTED
        order.sample_collected_at = timezone.now()
        order.collected_by = request.user
        order.save()
        return Response({
            "success": True,
            "message": "Sample collected.",
            "data": LabOrderSerializer(order).data,
        })

    @action(detail=True, methods=["post"])
    def start_processing(self, request, pk=None):
        """Mark a lab order as being processed."""
        order = self.get_object()
        if order.status != LabOrder.Status.COLLECTED:
            return Response(
                {"success": False, "message": "Sample must be collected before processing."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        order.status = LabOrder.Status.PROCESSING
        order.save()
        return Response({
            "success": True,
            "message": "Lab order is now processing.",
            "data": LabOrderSerializer(order).data,
        })

    @action(detail=False, methods=["get"])
    def pending(self, request):
        """Get all pending lab orders (ordered or collected)."""
        orders = self.get_queryset().filter(
            status__in=[LabOrder.Status.ORDERED, LabOrder.Status.COLLECTED],
        )
        serializer = LabOrderSerializer(orders, many=True)
        return Response({"success": True, "data": serializer.data})


class LabResultViewSet(viewsets.ModelViewSet):
    """ViewSet for managing lab results."""

    queryset = LabResult.objects.select_related(
        "lab_order", "lab_order__patient", "verified_by",
    ).all()
    serializer_class = LabResultSerializer
    permission_classes = [CanManageLab]
    filterset_fields = ["result_status", "is_verified"]
    search_fields = ["lab_order__test_name"]
    ordering = ["-reported_at"]

    def create(self, request, *args, **kwargs):
        """Create a lab result and update the lab order status."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = serializer.save()

        # Update the lab order status to completed
        lab_order = result.lab_order
        lab_order.status = LabOrder.Status.COMPLETED
        lab_order.save()

        return Response(
            {
                "success": True,
                "message": "Lab result recorded.",
                "data": LabResultSerializer(result).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        """Verify a lab result."""
        result = self.get_object()
        if result.is_verified:
            return Response(
                {"success": False, "message": "Result is already verified."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        result.is_verified = True
        result.verified_by = request.user
        result.verified_at = timezone.now()
        result.save()
        return Response({
            "success": True,
            "message": "Lab result verified.",
            "data": LabResultSerializer(result).data,
        })
