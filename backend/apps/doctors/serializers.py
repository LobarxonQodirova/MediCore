"""
Serializers for doctors app.
"""

from rest_framework import serializers

from apps.accounts.serializers import UserSerializer

from .models import Doctor, DoctorSchedule, Specialization


class SpecializationSerializer(serializers.ModelSerializer):
    doctor_count = serializers.SerializerMethodField()

    class Meta:
        model = Specialization
        fields = ["id", "name", "description", "is_active", "doctor_count", "created_at"]
        read_only_fields = ["id", "created_at"]

    def get_doctor_count(self, obj):
        return obj.doctors.filter(status=Doctor.Status.ACTIVE).count()


class DoctorScheduleSerializer(serializers.ModelSerializer):
    day_display = serializers.CharField(source="get_day_of_week_display", read_only=True)
    total_hours = serializers.FloatField(read_only=True)

    class Meta:
        model = DoctorSchedule
        fields = [
            "id", "doctor", "day_of_week", "day_display",
            "start_time", "end_time", "break_start", "break_end",
            "slot_duration", "max_appointments", "is_available",
            "location", "notes", "total_hours",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs):
        start = attrs.get("start_time")
        end = attrs.get("end_time")
        if start and end and start >= end:
            raise serializers.ValidationError(
                {"end_time": "End time must be after start time."}
            )
        break_start = attrs.get("break_start")
        break_end = attrs.get("break_end")
        if break_start and break_end:
            if break_start >= break_end:
                raise serializers.ValidationError(
                    {"break_end": "Break end must be after break start."}
                )
            if start and end:
                if break_start < start or break_end > end:
                    raise serializers.ValidationError(
                        {"break_start": "Break must be within working hours."}
                    )
        return attrs


class DoctorListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for doctor lists."""

    full_name = serializers.CharField(read_only=True)
    specialization_name = serializers.CharField(
        source="specialization.name", read_only=True,
    )
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Doctor
        fields = [
            "id", "full_name", "user_email", "specialization_name",
            "department", "consultation_fee", "experience_years",
            "status", "max_patients_per_day",
        ]


class DoctorDetailSerializer(serializers.ModelSerializer):
    """Full serializer for doctor detail views."""

    user = UserSerializer(read_only=True)
    specialization = SpecializationSerializer(read_only=True)
    specialization_id = serializers.UUIDField(write_only=True, required=False)
    schedules = DoctorScheduleSerializer(many=True, read_only=True)
    full_name = serializers.CharField(read_only=True)
    is_available = serializers.BooleanField(read_only=True)

    class Meta:
        model = Doctor
        fields = [
            "id", "user", "full_name", "specialization", "specialization_id",
            "license_number", "qualification", "experience_years",
            "department", "consultation_fee", "bio", "status",
            "max_patients_per_day", "average_consultation_duration",
            "is_available", "schedules",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
