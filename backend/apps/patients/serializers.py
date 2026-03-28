"""
Serializers for patients app.
"""

from rest_framework import serializers

from .models import Allergy, Insurance, MedicalHistory, Patient


class AllergySerializer(serializers.ModelSerializer):
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)
    type_display = serializers.CharField(source="get_allergy_type_display", read_only=True)

    class Meta:
        model = Allergy
        fields = [
            "id", "patient", "allergy_type", "type_display", "allergen",
            "reaction", "severity", "severity_display", "onset_date",
            "is_active", "notes", "recorded_by", "created_at",
        ]
        read_only_fields = ["id", "recorded_by", "created_at"]

    def create(self, validated_data):
        validated_data["recorded_by"] = self.context["request"].user
        return super().create(validated_data)


class MedicalHistorySerializer(serializers.ModelSerializer):
    condition_type_display = serializers.CharField(
        source="get_condition_type_display", read_only=True
    )

    class Meta:
        model = MedicalHistory
        fields = [
            "id", "patient", "condition_type", "condition_type_display",
            "condition_name", "description", "diagnosed_date",
            "is_resolved", "resolved_date", "notes",
            "recorded_by", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "recorded_by", "created_at", "updated_at"]

    def create(self, validated_data):
        validated_data["recorded_by"] = self.context["request"].user
        return super().create(validated_data)


class InsuranceSerializer(serializers.ModelSerializer):
    is_valid = serializers.BooleanField(read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Insurance
        fields = [
            "id", "patient", "provider_name", "policy_number",
            "group_number", "subscriber_name", "subscriber_relationship",
            "coverage_type", "coverage_percentage", "max_coverage_amount",
            "effective_date", "expiry_date", "status", "status_display",
            "is_primary", "is_valid", "notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs):
        if attrs.get("effective_date") and attrs.get("expiry_date"):
            if attrs["effective_date"] >= attrs["expiry_date"]:
                raise serializers.ValidationError(
                    {"expiry_date": "Expiry date must be after effective date."}
                )
        return attrs


class PatientListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for patient list views."""

    age = serializers.IntegerField(read_only=True)
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = Patient
        fields = [
            "id", "mrn", "first_name", "last_name", "full_name",
            "date_of_birth", "age", "gender", "phone", "status",
            "registered_at",
        ]


class PatientDetailSerializer(serializers.ModelSerializer):
    """Full serializer for patient detail views."""

    age = serializers.IntegerField(read_only=True)
    full_name = serializers.CharField(read_only=True)
    allergies = AllergySerializer(many=True, read_only=True)
    medical_histories = MedicalHistorySerializer(many=True, read_only=True)
    insurance_records = InsuranceSerializer(many=True, read_only=True)

    class Meta:
        model = Patient
        fields = [
            "id", "mrn", "user", "first_name", "last_name", "full_name",
            "date_of_birth", "age", "gender", "blood_group",
            "phone", "email", "address", "city", "state", "zip_code", "country",
            "emergency_contact_name", "emergency_contact_phone",
            "emergency_contact_relationship", "occupation", "marital_status",
            "nationality", "status", "notes",
            "allergies", "medical_histories", "insurance_records",
            "registered_by", "registered_at", "updated_at",
        ]
        read_only_fields = ["id", "mrn", "registered_by", "registered_at", "updated_at"]


class PatientCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating patients."""

    class Meta:
        model = Patient
        fields = [
            "first_name", "last_name", "date_of_birth", "gender",
            "blood_group", "phone", "email", "address", "city", "state",
            "zip_code", "country", "emergency_contact_name",
            "emergency_contact_phone", "emergency_contact_relationship",
            "occupation", "marital_status", "nationality", "notes",
        ]

    def create(self, validated_data):
        validated_data["registered_by"] = self.context["request"].user
        return super().create(validated_data)
