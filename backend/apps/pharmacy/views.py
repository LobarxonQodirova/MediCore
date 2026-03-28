"""
Views for pharmacy app.
"""

from django.db.models import Sum
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import CanManagePharmacy, IsAdminOrReadOnly
from utils.exceptions import InsufficientStockError

from .models import Dispensation, Medicine, MedicineStock
from .serializers import DispensationSerializer, MedicineSerializer, MedicineStockSerializer


class MedicineViewSet(viewsets.ModelViewSet):
    """ViewSet for managing the medicine catalogue."""

    queryset = Medicine.objects.all()
    serializer_class = MedicineSerializer
    permission_classes = [CanManagePharmacy]
    filterset_fields = [
        "category", "dosage_form", "requires_prescription",
        "is_controlled", "is_active",
    ]
    search_fields = ["name", "generic_name", "brand_name", "manufacturer"]
    ordering_fields = ["name", "unit_price", "created_at"]
    ordering = ["name"]

    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        """Get medicines that are below their reorder level."""
        medicines = self.get_queryset().filter(is_active=True)
        low_stock_items = [m for m in medicines if m.is_low_stock]
        serializer = MedicineSerializer(low_stock_items, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=False, methods=["get"])
    def categories(self, request):
        """Get medicine count by category."""
        categories = (
            Medicine.objects.filter(is_active=True)
            .values("category")
            .annotate(count=__import__("django").db.models.Count("id"))
        )
        return Response({
            "success": True,
            "data": {item["category"]: item["count"] for item in categories},
        })

    @action(detail=True, methods=["get"])
    def stock_info(self, request, pk=None):
        """Get detailed stock info for a specific medicine."""
        medicine = self.get_object()
        stocks = medicine.stock_entries.filter(is_expired=False).order_by("expiry_date")
        serializer = MedicineStockSerializer(stocks, many=True)
        return Response({
            "success": True,
            "data": {
                "medicine": medicine.name,
                "total_stock": medicine.current_stock,
                "is_low_stock": medicine.is_low_stock,
                "reorder_level": medicine.reorder_level,
                "batches": serializer.data,
            },
        })


class MedicineStockViewSet(viewsets.ModelViewSet):
    """ViewSet for managing medicine stock batches."""

    queryset = MedicineStock.objects.select_related("medicine", "received_by").all()
    serializer_class = MedicineStockSerializer
    permission_classes = [CanManagePharmacy]
    filterset_fields = ["medicine", "is_expired", "supplier"]
    search_fields = ["batch_number", "medicine__name", "supplier"]
    ordering = ["expiry_date"]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        stock = serializer.save(received_by=request.user)
        return Response(
            {
                "success": True,
                "message": "Stock batch added successfully.",
                "data": MedicineStockSerializer(stock).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["get"])
    def expiring_soon(self, request):
        """Get stock batches expiring within 90 days."""
        from datetime import timedelta

        threshold = timezone.now().date() + timedelta(days=90)
        stocks = self.get_queryset().filter(
            is_expired=False,
            expiry_date__lte=threshold,
            quantity_available__gt=0,
        )
        serializer = MedicineStockSerializer(stocks, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=False, methods=["get"])
    def expired(self, request):
        """Get expired stock batches."""
        stocks = self.get_queryset().filter(
            is_expired=True,
            quantity_available__gt=0,
        )
        serializer = MedicineStockSerializer(stocks, many=True)
        return Response({"success": True, "data": serializer.data})


class DispensationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing medicine dispensations."""

    queryset = Dispensation.objects.select_related(
        "prescription", "patient", "medicine",
        "stock_batch", "dispensed_by",
    ).all()
    serializer_class = DispensationSerializer
    permission_classes = [CanManagePharmacy]
    filterset_fields = ["patient", "medicine", "status", "prescription"]
    search_fields = ["patient__mrn", "patient__first_name", "medicine__name"]
    ordering = ["-created_at"]

    @action(detail=True, methods=["post"])
    def dispense(self, request, pk=None):
        """Dispense medicine and reduce stock."""
        dispensation = self.get_object()

        if dispensation.status == Dispensation.Status.DISPENSED:
            return Response(
                {"success": False, "message": "Already dispensed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Find the best stock batch (FEFO: First Expiry, First Out)
        stock = (
            MedicineStock.objects.filter(
                medicine=dispensation.medicine,
                is_expired=False,
                quantity_available__gte=dispensation.quantity_requested,
            )
            .order_by("expiry_date")
            .first()
        )

        if not stock:
            raise InsufficientStockError()

        # Reduce stock
        stock.quantity_available -= dispensation.quantity_requested
        stock.save()

        # Update dispensation
        dispensation.stock_batch = stock
        dispensation.quantity_dispensed = dispensation.quantity_requested
        dispensation.status = Dispensation.Status.DISPENSED
        dispensation.dispensed_by = request.user
        dispensation.dispensed_at = timezone.now()
        dispensation.save()

        # Update prescription status
        prescription = dispensation.prescription
        prescription.is_dispensed = True
        prescription.dispensed_at = timezone.now()
        prescription.save()

        return Response({
            "success": True,
            "message": "Medicine dispensed successfully.",
            "data": DispensationSerializer(dispensation).data,
        })

    @action(detail=False, methods=["get"])
    def pending(self, request):
        """Get all pending dispensations."""
        pending = self.get_queryset().filter(status=Dispensation.Status.PENDING)
        serializer = DispensationSerializer(pending, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=False, methods=["get"])
    def statistics(self, request):
        """Get pharmacy dispensation statistics."""
        today = timezone.now().date()
        total_today = Dispensation.objects.filter(
            dispensed_at__date=today,
        ).count()
        total_revenue_today = (
            Dispensation.objects.filter(
                dispensed_at__date=today,
                status=Dispensation.Status.DISPENSED,
            ).aggregate(total=Sum("total_price"))["total"]
            or 0
        )
        pending_count = Dispensation.objects.filter(
            status=Dispensation.Status.PENDING,
        ).count()
        return Response({
            "success": True,
            "data": {
                "dispensed_today": total_today,
                "revenue_today": float(total_revenue_today),
                "pending_count": pending_count,
            },
        })
