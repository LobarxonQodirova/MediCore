"""
Serializers for departments app.
"""

from rest_framework import serializers

from .models import Bed, BedAllocation, Department, Ward


class DepartmentSerializer(serializers.ModelSerializer):
    head_name = serializers.CharField(
        source="head_of_department.get_full_name", read_only=True,
    )
    total_beds = serializers.IntegerField(read_only=True)
    available_beds = serializers.IntegerField(read_only=True)
    ward_count = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = [
            "id", "name", "code", "description",
            "head_of_department", "head_name",
            "floor", "phone_extension", "email",
            "is_active", "is_clinical",
            "operating_hours_start", "operating_hours_end",
            "total_beds", "available_beds", "ward_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_ward_count(self, obj):
        return obj.wards.filter(is_active=True).count()


class BedSerializer(serializers.ModelSerializer):
    ward_name = serializers.CharField(source="ward.name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    type_display = serializers.CharField(source="get_bed_type_display", read_only=True)

    class Meta:
        model = Bed
        fields = [
            "id", "ward", "ward_name", "bed_number",
            "bed_type", "type_display", "status", "status_display",
            "has_oxygen", "has_suction", "has_monitor",
            "notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class WardSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    type_display = serializers.CharField(source="get_ward_type_display", read_only=True)
    nurse_in_charge_name = serializers.CharField(
        source="nurse_in_charge.get_full_name", read_only=True,
    )
    occupied_beds_count = serializers.IntegerField(read_only=True)
    available_beds_count = serializers.IntegerField(read_only=True)
    occupancy_rate = serializers.FloatField(read_only=True)
    beds = BedSerializer(many=True, read_only=True)

    class Meta:
        model = Ward
        fields = [
            "id", "department", "department_name", "name",
            "ward_type", "type_display", "floor",
            "total_beds", "charge_per_day",
            "nurse_in_charge", "nurse_in_charge_name",
            "is_active", "notes",
            "occupied_beds_count", "available_beds_count", "occupancy_rate",
            "beds", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class BedAllocationSerializer(serializers.ModelSerializer):
    bed_number = serializers.CharField(source="bed.bed_number", read_only=True)
    ward_name = serializers.CharField(source="bed.ward.name", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    admitted_by_name = serializers.CharField(
        source="admitted_by.get_full_name", read_only=True,
    )
    length_of_stay = serializers.IntegerField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = BedAllocation
        fields = [
            "id", "bed", "bed_number", "ward_name",
            "patient", "patient_name", "patient_mrn",
            "admitted_by", "admitted_by_name",
            "admission_date", "expected_discharge_date",
            "actual_discharge_date", "status", "status_display",
            "admission_reason", "discharge_notes", "discharge_summary",
            "discharged_by", "length_of_stay",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_bed(self, value):
        if value.status != Bed.Status.AVAILABLE:
            raise serializers.ValidationError(
                f"Bed {value.bed_number} is not available (current status: {value.get_status_display()})."
            )
        return value
