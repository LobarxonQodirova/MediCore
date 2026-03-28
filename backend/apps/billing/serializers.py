"""
Serializers for billing app.
"""

from rest_framework import serializers

from .models import InsuranceClaim, Invoice, Payment


class PaymentSerializer(serializers.ModelSerializer):
    method_display = serializers.CharField(
        source="get_payment_method_display", read_only=True,
    )
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    processed_by_name = serializers.CharField(
        source="processed_by.get_full_name", read_only=True,
    )

    class Meta:
        model = Payment
        fields = [
            "id", "invoice", "payment_number", "amount",
            "payment_method", "method_display",
            "status", "status_display",
            "transaction_id", "payment_date",
            "notes", "processed_by", "processed_by_name",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "payment_number", "processed_by",
            "created_at", "updated_at",
        ]


class InsuranceClaimSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    insurance_provider = serializers.CharField(
        source="insurance.provider_name", read_only=True,
    )
    submitted_by_name = serializers.CharField(
        source="submitted_by.get_full_name", read_only=True,
    )

    class Meta:
        model = InsuranceClaim
        fields = [
            "id", "claim_number", "invoice", "insurance",
            "insurance_provider", "patient", "patient_name",
            "claimed_amount", "approved_amount",
            "status", "status_display",
            "submitted_date", "response_date",
            "denial_reason", "notes",
            "submitted_by", "submitted_by_name",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "claim_number", "submitted_by",
            "created_at", "updated_at",
        ]


class InvoiceListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for invoice list views."""

    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id", "invoice_number", "patient", "patient_name", "patient_mrn",
            "status", "status_display",
            "issue_date", "due_date",
            "total_amount", "amount_paid", "balance_due",
            "created_at",
        ]


class InvoiceDetailSerializer(serializers.ModelSerializer):
    """Full serializer for invoice detail views."""

    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    insurance_claims = InsuranceClaimSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.get_full_name", read_only=True,
    )

    class Meta:
        model = Invoice
        fields = [
            "id", "invoice_number", "patient", "patient_name", "patient_mrn",
            "appointment", "bed_allocation",
            "status", "status_display",
            "issue_date", "due_date",
            "consultation_fee", "lab_charges", "pharmacy_charges",
            "room_charges", "procedure_charges", "miscellaneous_charges",
            "subtotal", "tax_rate", "tax_amount",
            "discount_percentage", "discount_amount",
            "total_amount", "amount_paid", "balance_due",
            "insurance_covered",
            "notes", "payments", "insurance_claims",
            "created_by", "created_by_name",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "invoice_number", "subtotal", "tax_amount",
            "discount_amount", "total_amount", "amount_paid",
            "balance_due", "created_by", "created_at", "updated_at",
        ]
