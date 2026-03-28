"""
Serializers for accounts app.
"""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import DoctorProfile, NurseProfile, PatientProfile, StaffRole

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for the User model."""

    full_name = serializers.CharField(source="get_full_name", read_only=True)
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "email", "first_name", "last_name", "full_name",
            "role", "role_display", "phone", "date_of_birth", "gender",
            "address", "profile_picture", "is_active", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new users."""

    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            "email", "first_name", "last_name", "password", "password_confirm",
            "role", "phone", "date_of_birth", "gender", "address",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password_confirm"):
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user details."""

    class Meta:
        model = User
        fields = [
            "first_name", "last_name", "phone", "date_of_birth",
            "gender", "address", "profile_picture",
        ]


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change."""

    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    new_password_confirm = serializers.CharField(required=True, min_length=8)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError(
                {"new_password_confirm": "New passwords do not match."}
            )
        return attrs

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value


class DoctorProfileSerializer(serializers.ModelSerializer):
    """Serializer for DoctorProfile."""

    user = UserSerializer(read_only=True)
    user_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = DoctorProfile
        fields = [
            "id", "user", "user_id", "specialization", "license_number",
            "qualification", "experience_years", "department",
            "consultation_fee", "bio", "is_available",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class NurseProfileSerializer(serializers.ModelSerializer):
    """Serializer for NurseProfile."""

    user = UserSerializer(read_only=True)
    user_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = NurseProfile
        fields = [
            "id", "user", "user_id", "license_number", "specialization",
            "department", "shift", "ward_assigned",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class PatientProfileSerializer(serializers.ModelSerializer):
    """Serializer for PatientProfile."""

    user = UserSerializer(read_only=True)
    user_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = PatientProfile
        fields = [
            "id", "user", "user_id", "blood_group",
            "emergency_contact_name", "emergency_contact_phone",
            "emergency_contact_relationship", "occupation",
            "marital_status", "nationality",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class StaffRoleSerializer(serializers.ModelSerializer):
    """Serializer for StaffRole."""

    user_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = StaffRole
        fields = [
            "id", "user", "user_name", "role_name",
            "department", "is_primary", "assigned_at",
        ]
        read_only_fields = ["id", "assigned_at"]
