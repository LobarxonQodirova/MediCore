"""
Serializers for pharmacy app.
"""

from rest_framework import serializers

from .models import Dispensation, Medicine, MedicineStock


class MedicineSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(
        source="get_category_display", read_only=True,
    )
    form_display = serializers.CharField(
        source="get_dosage_form_display", read_only=True,
    )
    current_stock = serializers.IntegerField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Medicine
        fields = [
            "id", "name", "generic_name", "brand_name",
            "category", "category_display",
            "dosage_form", "form_display",
            "strength", "manufacturer", "description",
            "side_effects", "contraindications",
            "unit_price", "requires_prescription", "is_controlled",
            "is_active", "reorder_level",
            "current_stock", "is_low_stock",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class MedicineStockSerializer(serializers.ModelSerializer):
    medicine_name = serializers.CharField(source="medicine.name", read_only=True)
    is_expiring_soon = serializers.BooleanField(read_only=True)
    received_by_name = serializers.CharField(
        source="received_by.get_full_name", read_only=True,
    )

    class Meta:
        model = MedicineStock
        fields = [
            "id", "medicine", "medicine_name", "batch_number",
            "quantity_received", "quantity_available",
            "unit_cost", "supplier",
            "manufacture_date", "expiry_date", "is_expired",
            "received_date", "received_by", "received_by_name",
            "location", "notes", "is_expiring_soon",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "is_expired", "created_at", "updated_at"]

    def validate(self, attrs):
        if attrs.get("quantity_available") and attrs.get("quantity_received"):
            if attrs["quantity_available"] > attrs["quantity_received"]:
                raise serializers.ValidationError(
                    {"quantity_available": "Available quantity cannot exceed received quantity."}
                )
        return attrs


class DispensationSerializer(serializers.ModelSerializer):
    medicine_name = serializers.CharField(source="medicine.name", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    dispensed_by_name = serializers.CharField(
        source="dispensed_by.get_full_name", read_only=True,
    )

    class Meta:
        model = Dispensation
        fields = [
            "id", "prescription", "patient", "patient_name", "patient_mrn",
            "medicine", "medicine_name", "stock_batch",
            "quantity_requested", "quantity_dispensed",
            "unit_price", "total_price",
            "status", "status_display",
            "dispensed_by", "dispensed_by_name", "dispensed_at",
            "notes", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "total_price", "dispensed_by",
            "dispensed_at", "created_at", "updated_at",
        ]
