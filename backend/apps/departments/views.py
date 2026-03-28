"""
Views for departments app.
"""

from django.db.models import Count, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsAdminOrReadOnly, IsMedicalStaff

from .models import Bed, BedAllocation, Department, Ward
from .serializers import (
    BedAllocationSerializer,
    BedSerializer,
    DepartmentSerializer,
    WardSerializer,
)


class DepartmentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing hospital departments."""

    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["is_active", "is_clinical"]
    search_fields = ["name", "code", "description"]
    ordering = ["name"]

    @action(detail=True, methods=["get"])
    def wards(self, request, pk=None):
        """Get all wards in a department."""
        department = self.get_object()
        wards = department.wards.filter(is_active=True)
        serializer = WardSerializer(wards, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=False, methods=["get"])
    def overview(self, request):
        """Get overview of all departments with bed statistics."""
        departments = Department.objects.filter(is_active=True)
        result = []
        for dept in departments:
            result.append({
                "id": str(dept.id),
                "name": dept.name,
                "code": dept.code,
                "total_beds": dept.total_beds,
                "available_beds": dept.available_beds,
                "ward_count": dept.wards.filter(is_active=True).count(),
            })
        return Response({"success": True, "data": result})


class WardViewSet(viewsets.ModelViewSet):
    """ViewSet for managing hospital wards."""

    queryset = Ward.objects.select_related("department", "nurse_in_charge").all()
    serializer_class = WardSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["department", "ward_type", "is_active"]
    search_fields = ["name", "department__name"]
    ordering = ["department__name", "name"]

    @action(detail=True, methods=["get"])
    def beds(self, request, pk=None):
        """Get all beds in a ward."""
        ward = self.get_object()
        beds = ward.beds.all()
        serializer = BedSerializer(beds, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=True, methods=["get"])
    def occupancy(self, request, pk=None):
        """Get occupancy details for a ward."""
        ward = self.get_object()
        beds = ward.beds.all()
        bed_summary = beds.values("status").annotate(count=Count("id"))
        return Response({
            "success": True,
            "data": {
                "ward": ward.name,
                "total_capacity": beds.count(),
                "occupancy_rate": ward.occupancy_rate,
                "by_status": {item["status"]: item["count"] for item in bed_summary},
            },
        })


class BedViewSet(viewsets.ModelViewSet):
    """ViewSet for managing beds."""

    queryset = Bed.objects.select_related("ward", "ward__department").all()
    serializer_class = BedSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["ward", "status", "bed_type"]
    search_fields = ["bed_number", "ward__name"]
    ordering = ["ward", "bed_number"]

    @action(detail=False, methods=["get"])
    def available(self, request):
        """Get all available beds, optionally filtered by ward type."""
        beds = self.get_queryset().filter(status=Bed.Status.AVAILABLE)
        ward_type = request.query_params.get("ward_type")
        if ward_type:
            beds = beds.filter(ward__ward_type=ward_type)
        serializer = BedSerializer(beds, many=True)
        return Response({"success": True, "data": serializer.data})


class BedAllocationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing bed allocations (admissions/discharges)."""

    queryset = BedAllocation.objects.select_related(
        "bed", "bed__ward", "bed__ward__department",
        "patient", "admitted_by", "discharged_by",
    ).all()
    serializer_class = BedAllocationSerializer
    permission_classes = [IsMedicalStaff]
    filterset_fields = ["patient", "bed", "status"]
    search_fields = ["patient__first_name", "patient__last_name", "patient__mrn"]
    ordering = ["-admission_date"]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        allocation = serializer.save(admitted_by=request.user)
        return Response(
            {
                "success": True,
                "message": "Patient admitted and bed allocated successfully.",
                "data": BedAllocationSerializer(allocation).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def discharge(self, request, pk=None):
        """Discharge a patient from their bed."""
        from django.utils import timezone

        allocation = self.get_object()
        if allocation.status != BedAllocation.Status.ACTIVE:
            return Response(
                {"success": False, "message": "Patient is not currently admitted."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        allocation.status = BedAllocation.Status.DISCHARGED
        allocation.actual_discharge_date = timezone.now()
        allocation.discharged_by = request.user
        allocation.discharge_notes = request.data.get("discharge_notes", "")
        allocation.discharge_summary = request.data.get("discharge_summary", "")
        allocation.save()

        return Response(
            {
                "success": True,
                "message": "Patient discharged successfully.",
                "data": BedAllocationSerializer(allocation).data,
            }
        )

    @action(detail=True, methods=["post"])
    def transfer(self, request, pk=None):
        """Transfer a patient to a different bed."""
        from django.utils import timezone

        allocation = self.get_object()
        new_bed_id = request.data.get("new_bed_id")

        if not new_bed_id:
            return Response(
                {"success": False, "message": "New bed ID is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            new_bed = Bed.objects.get(id=new_bed_id)
        except Bed.DoesNotExist:
            return Response(
                {"success": False, "message": "Bed not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if new_bed.status != Bed.Status.AVAILABLE:
            return Response(
                {"success": False, "message": "Target bed is not available."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Close current allocation
        allocation.status = BedAllocation.Status.TRANSFERRED
        allocation.actual_discharge_date = timezone.now()
        allocation.save()

        # Create new allocation
        new_allocation = BedAllocation.objects.create(
            bed=new_bed,
            patient=allocation.patient,
            admitted_by=request.user,
            admission_date=timezone.now(),
            admission_reason=f"Transfer from {allocation.bed}",
            expected_discharge_date=allocation.expected_discharge_date,
        )

        return Response({
            "success": True,
            "message": "Patient transferred successfully.",
            "data": BedAllocationSerializer(new_allocation).data,
        })

    @action(detail=False, methods=["get"])
    def active(self, request):
        """Get all currently active bed allocations."""
        allocations = self.get_queryset().filter(status=BedAllocation.Status.ACTIVE)
        page = self.paginate_queryset(allocations)
        if page is not None:
            serializer = BedAllocationSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = BedAllocationSerializer(allocations, many=True)
        return Response({"success": True, "data": serializer.data})
