"""
Views for billing app.
"""

from django.db.models import Sum
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsBillingStaff

from .models import InsuranceClaim, Invoice, Payment
from .serializers import (
    InsuranceClaimSerializer,
    InvoiceDetailSerializer,
    InvoiceListSerializer,
    PaymentSerializer,
)


class InvoiceViewSet(viewsets.ModelViewSet):
    """ViewSet for managing invoices."""

    queryset = Invoice.objects.select_related(
        "patient", "appointment", "bed_allocation", "created_by",
    ).prefetch_related("payments", "insurance_claims").all()
    permission_classes = [IsBillingStaff]
    filterset_fields = ["patient", "status", "appointment"]
    search_fields = [
        "invoice_number", "patient__first_name",
        "patient__last_name", "patient__mrn",
    ]
    ordering_fields = ["created_at", "total_amount", "due_date"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return InvoiceListSerializer
        return InvoiceDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invoice = serializer.save(created_by=request.user)
        return Response(
            {
                "success": True,
                "message": "Invoice created successfully.",
                "data": InvoiceDetailSerializer(invoice).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def issue(self, request, pk=None):
        """Issue a draft invoice to the patient."""
        invoice = self.get_object()
        if invoice.status != Invoice.Status.DRAFT:
            return Response(
                {"success": False, "message": "Only draft invoices can be issued."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        invoice.status = Invoice.Status.ISSUED
        invoice.issue_date = timezone.now().date()
        if not invoice.due_date:
            from datetime import timedelta
            invoice.due_date = invoice.issue_date + timedelta(days=30)
        invoice.save()
        return Response({
            "success": True,
            "message": "Invoice issued successfully.",
            "data": InvoiceDetailSerializer(invoice).data,
        })

    @action(detail=True, methods=["post"])
    def void(self, request, pk=None):
        """Void an invoice."""
        invoice = self.get_object()
        if invoice.status == Invoice.Status.PAID:
            return Response(
                {"success": False, "message": "Cannot void a paid invoice."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        invoice.status = Invoice.Status.VOID
        invoice.save()
        return Response({
            "success": True,
            "message": "Invoice voided.",
            "data": InvoiceDetailSerializer(invoice).data,
        })

    @action(detail=False, methods=["get"])
    def overdue(self, request):
        """Get all overdue invoices."""
        today = timezone.now().date()
        invoices = self.get_queryset().filter(
            due_date__lt=today,
            status__in=[Invoice.Status.ISSUED, Invoice.Status.PARTIALLY_PAID],
        )
        serializer = InvoiceListSerializer(invoices, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=False, methods=["get"])
    def statistics(self, request):
        """Get billing statistics."""
        today = timezone.now().date()
        total_outstanding = Invoice.objects.filter(
            status__in=[
                Invoice.Status.ISSUED,
                Invoice.Status.PARTIALLY_PAID,
                Invoice.Status.OVERDUE,
            ],
        ).aggregate(total=Sum("balance_due"))["total"] or 0

        total_collected_today = Payment.objects.filter(
            payment_date__date=today,
            status=Payment.Status.COMPLETED,
        ).aggregate(total=Sum("amount"))["total"] or 0

        pending_claims = InsuranceClaim.objects.filter(
            status__in=[
                InsuranceClaim.Status.SUBMITTED,
                InsuranceClaim.Status.UNDER_REVIEW,
            ],
        ).count()

        return Response({
            "success": True,
            "data": {
                "total_outstanding": float(total_outstanding),
                "collected_today": float(total_collected_today),
                "pending_insurance_claims": pending_claims,
                "overdue_invoices": Invoice.objects.filter(
                    status=Invoice.Status.OVERDUE,
                ).count(),
            },
        })

    @action(detail=False, methods=["get"], url_path="patient/(?P<patient_id>[^/.]+)")
    def by_patient(self, request, patient_id=None):
        """Get all invoices for a specific patient."""
        invoices = self.get_queryset().filter(patient_id=patient_id)
        serializer = InvoiceListSerializer(invoices, many=True)
        return Response({"success": True, "data": serializer.data})


class PaymentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing payments."""

    queryset = Payment.objects.select_related(
        "invoice", "invoice__patient", "processed_by",
    ).all()
    serializer_class = PaymentSerializer
    permission_classes = [IsBillingStaff]
    filterset_fields = ["invoice", "payment_method", "status"]
    search_fields = ["payment_number", "transaction_id"]
    ordering = ["-payment_date"]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment = serializer.save(processed_by=request.user)
        return Response(
            {
                "success": True,
                "message": "Payment recorded successfully.",
                "data": PaymentSerializer(payment).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        """Mark a payment as completed."""
        payment = self.get_object()
        if payment.status == Payment.Status.COMPLETED:
            return Response(
                {"success": False, "message": "Payment is already completed."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        payment.status = Payment.Status.COMPLETED
        payment.save()
        return Response({
            "success": True,
            "message": "Payment completed.",
            "data": PaymentSerializer(payment).data,
        })

    @action(detail=True, methods=["post"])
    def refund(self, request, pk=None):
        """Process a refund for a payment."""
        payment = self.get_object()
        if payment.status != Payment.Status.COMPLETED:
            return Response(
                {"success": False, "message": "Only completed payments can be refunded."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        payment.status = Payment.Status.REFUNDED
        payment.save()
        return Response({
            "success": True,
            "message": "Payment refunded.",
            "data": PaymentSerializer(payment).data,
        })


class InsuranceClaimViewSet(viewsets.ModelViewSet):
    """ViewSet for managing insurance claims."""

    queryset = InsuranceClaim.objects.select_related(
        "invoice", "insurance", "patient", "submitted_by",
    ).all()
    serializer_class = InsuranceClaimSerializer
    permission_classes = [IsBillingStaff]
    filterset_fields = ["patient", "status", "insurance"]
    search_fields = ["claim_number", "patient__mrn"]
    ordering = ["-created_at"]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        claim = serializer.save(submitted_by=request.user)
        return Response(
            {
                "success": True,
                "message": "Insurance claim created.",
                "data": InsuranceClaimSerializer(claim).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        """Submit a claim to the insurance provider."""
        claim = self.get_object()
        if claim.status != InsuranceClaim.Status.DRAFTED:
            return Response(
                {"success": False, "message": "Only drafted claims can be submitted."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        claim.status = InsuranceClaim.Status.SUBMITTED
        claim.submitted_date = timezone.now().date()
        claim.save()
        return Response({
            "success": True,
            "message": "Claim submitted.",
            "data": InsuranceClaimSerializer(claim).data,
        })

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        """Record approval of a claim (typically by insurance provider)."""
        claim = self.get_object()
        approved_amount = request.data.get("approved_amount")
        if not approved_amount:
            return Response(
                {"success": False, "message": "Approved amount is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        from decimal import Decimal
        claim.approved_amount = Decimal(str(approved_amount))
        claim.response_date = timezone.now().date()
        if claim.approved_amount >= claim.claimed_amount:
            claim.status = InsuranceClaim.Status.APPROVED
        else:
            claim.status = InsuranceClaim.Status.PARTIALLY_APPROVED
        claim.save()

        # Update invoice insurance covered amount
        invoice = claim.invoice
        invoice.insurance_covered = claim.approved_amount
        invoice.save()

        return Response({
            "success": True,
            "message": "Claim approved.",
            "data": InsuranceClaimSerializer(claim).data,
        })

    @action(detail=True, methods=["post"])
    def deny(self, request, pk=None):
        """Record denial of a claim."""
        claim = self.get_object()
        denial_reason = request.data.get("denial_reason", "")
        claim.status = InsuranceClaim.Status.DENIED
        claim.denial_reason = denial_reason
        claim.response_date = timezone.now().date()
        claim.save()
        return Response({
            "success": True,
            "message": "Claim denied.",
            "data": InsuranceClaimSerializer(claim).data,
        })
