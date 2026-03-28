"""
Serializers for appointments app.
"""

from django.utils import timezone
from rest_framework import serializers

from .models import Appointment, AppointmentSlot, Cancellation


class AppointmentSlotSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)

    class Meta:
        model = AppointmentSlot
        fields = [
            "id", "doctor", "doctor_name", "date",
            "start_time", "end_time", "is_available",
            "is_blocked", "block_reason", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class CancellationSerializer(serializers.ModelSerializer):
    cancelled_by_name = serializers.CharField(
        source="cancelled_by_user.get_full_name", read_only=True,
    )

    class Meta:
        model = Cancellation
        fields = [
            "id", "appointment", "cancelled_by_role", "cancelled_by_user",
            "cancelled_by_name", "reason", "is_rescheduled",
            "rescheduled_to", "cancelled_at",
            "refund_amount", "refund_processed",
        ]
        read_only_fields = ["id", "cancelled_at"]


class AppointmentListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for appointment list views."""

    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)
    type_display = serializers.CharField(
        source="get_appointment_type_display", read_only=True,
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True,
    )
    priority_display = serializers.CharField(
        source="get_priority_display", read_only=True,
    )

    class Meta:
        model = Appointment
        fields = [
            "id", "patient", "patient_name", "patient_mrn",
            "doctor", "doctor_name", "appointment_date", "appointment_time",
            "appointment_type", "type_display",
            "priority", "priority_display",
            "status", "status_display",
            "reason", "follow_up_required",
        ]


class AppointmentDetailSerializer(serializers.ModelSerializer):
    """Full serializer for appointment detail views."""

    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    patient_mrn = serializers.CharField(source="patient.mrn", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)
    doctor_specialization = serializers.CharField(
        source="doctor.specialization.name", read_only=True,
    )
    type_display = serializers.CharField(
        source="get_appointment_type_display", read_only=True,
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True,
    )
    priority_display = serializers.CharField(
        source="get_priority_display", read_only=True,
    )
    cancellation = CancellationSerializer(read_only=True)
    duration_minutes = serializers.IntegerField(read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id", "patient", "patient_name", "patient_mrn",
            "doctor", "doctor_name", "doctor_specialization",
            "slot", "appointment_date", "appointment_time", "end_time",
            "appointment_type", "type_display",
            "priority", "priority_display",
            "status", "status_display",
            "reason", "symptoms", "notes", "diagnosis_summary",
            "follow_up_required", "follow_up_date",
            "checked_in_at", "started_at", "completed_at",
            "duration_minutes", "cancellation",
            "created_by", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "created_by", "created_at", "updated_at",
            "checked_in_at", "started_at", "completed_at",
        ]


class AppointmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for booking new appointments."""

    class Meta:
        model = Appointment
        fields = [
            "patient", "doctor", "appointment_date", "appointment_time",
            "appointment_type", "priority", "reason", "symptoms",
        ]

    def validate_appointment_date(self, value):
        if value < timezone.now().date():
            raise serializers.ValidationError(
                "Cannot book appointments in the past."
            )
        return value

    def validate(self, attrs):
        doctor = attrs["doctor"]
        date = attrs["appointment_date"]
        time = attrs["appointment_time"]

        # Check for conflicting appointments
        conflict = Appointment.objects.filter(
            doctor=doctor,
            appointment_date=date,
            appointment_time=time,
            status__in=[
                Appointment.Status.SCHEDULED,
                Appointment.Status.CONFIRMED,
            ],
        ).exists()
        if conflict:
            raise serializers.ValidationError(
                {"appointment_time": "This time slot is already booked."}
            )

        # Check doctor availability
        if not doctor.is_available:
            raise serializers.ValidationError(
                {"doctor": "This doctor is not currently available."}
            )

        return attrs

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)
