"""
Serializers for records app.
"""

from rest_framework import serializers

from .models import Diagnosis, LabOrder, LabResult, MedicalRecord, Prescription


class DiagnosisSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source="get_diagnosis_type_display", read_only=True)
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)
    diagnosed_by_name = serializers.CharField(
        source="diagnosed_by.get_full_name", read_only=True,
    )

    class Meta:
        model = Diagnosis
        fields = [
            "id", "medical_record", "icd_code", "name", "description",
            "diagnosis_type", "type_display",
            "severity", "severity_display",
            "is_chronic", "onset_date", "notes",
            "diagnosed_by", "diagnosed_by_name", "created_at",
        ]
        read_only_fields = ["id", "diagnosed_by", "created_at"]

    def create(self, validated_data):
        validated_data["diagnosed_by"] = self.context["request"].user
        return super().create(validated_data)


class PrescriptionSerializer(serializers.ModelSerializer):
    route_display = serializers.CharField(source="get_route_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    prescribed_by_name = serializers.CharField(
        source="prescribed_by.get_full_name", read_only=True,
    )

    class Meta:
        model = Prescription
        fields = [
            "id", "medical_record", "medicine", "medicine_name",
            "dosage", "frequency", "route", "route_display",
            "duration_days", "quantity", "instructions",
            "start_date", "end_date",
            "status", "status_display",
            "is_refillable", "refills_remaining",
            "prescribed_by", "prescribed_by_name",
            "is_dispensed", "dispensed_at",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "prescribed_by", "is_dispensed", "dispensed_at", "created_at", "updated_at"]

    def create(self, validated_data):
        validated_data["prescribed_by"] = self.context["request"].user
        return super().create(validated_data)


class LabResultSerializer(serializers.ModelSerializer):
    result_status_display = serializers.CharField(
        source="get_result_status_display", read_only=True,
    )
    verified_by_name = serializers.CharField(
        source="verified_by.get_full_name", read_only=True,
    )
    test_name = serializers.CharField(source="lab_order.test_name", read_only=True)

    class Meta:
        model = LabResult
        fields = [
            "id", "lab_order", "test_name",
            "result_value", "unit", "reference_range",
            "result_status", "result_status_display",
            "interpretation", "detailed_report", "attachment",
            "verified_by", "verified_by_name",
            "is_verified", "verified_at", "reported_at",
        ]
        read_only_fields = ["id", "reported_at"]


class LabOrderSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    ordered_by_name = serializers.CharField(
        source="ordered_by.get_full_name", read_only=True,
    )
    result = LabResultSerializer(read_only=True)

    class Meta:
        model = LabOrder
        fields = [
            "id", "medical_record", "patient", "patient_name",
            "test_name", "test_code", "test_category",
            "priority", "priority_display",
            "status", "status_display",
            "clinical_notes", "fasting_required",
            "sample_type", "sample_collected_at",
            "ordered_by", "ordered_by_name", "collected_by",
            "estimated_completion", "result",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "ordered_by", "created_at", "updated_at"]

    def create(self, validated_data):
        validated_data["ordered_by"] = self.context["request"].user
        return super().create(validated_data)


class MedicalRecordListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for medical record lists."""

    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)
    visit_type_display = serializers.CharField(
        source="get_visit_type_display", read_only=True,
    )
    diagnosis_count = serializers.SerializerMethodField()

    class Meta:
        model = MedicalRecord
        fields = [
            "id", "patient", "patient_name", "patient_mrn",
            "doctor", "doctor_name",
            "visit_type", "visit_type_display",
            "visit_date", "chief_complaint",
            "is_finalized", "diagnosis_count",
            "created_at",
        ]

    def get_diagnosis_count(self, obj):
        return obj.diagnoses.count()


class MedicalRecordDetailSerializer(serializers.ModelSerializer):
    """Full serializer for medical record detail views."""

    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)
    visit_type_display = serializers.CharField(
        source="get_visit_type_display", read_only=True,
    )
    diagnoses = DiagnosisSerializer(many=True, read_only=True)
    prescriptions = PrescriptionSerializer(many=True, read_only=True)
    lab_orders = LabOrderSerializer(many=True, read_only=True)

    class Meta:
        model = MedicalRecord
        fields = [
            "id", "patient", "patient_name", "patient_mrn",
            "doctor", "doctor_name", "appointment",
            "visit_type", "visit_type_display",
            "visit_date", "chief_complaint",
            "history_of_present_illness", "physical_examination",
            "vital_signs", "assessment", "plan",
            "follow_up_instructions",
            "is_finalized", "finalized_at",
            "diagnoses", "prescriptions", "lab_orders",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "finalized_at", "created_at", "updated_at"]
