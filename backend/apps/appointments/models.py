"""
Appointment models for MediCore HMS.
"""

import uuid

from django.conf import settings
from django.db import models


class AppointmentSlot(models.Model):
    """Pre-defined appointment slots that can be booked."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    doctor = models.ForeignKey(
        "doctors.Doctor", on_delete=models.CASCADE,
        related_name="appointment_slots",
    )
    date = models.DateField("Date", db_index=True)
    start_time = models.TimeField("Start Time")
    end_time = models.TimeField("End Time")
    is_available = models.BooleanField("Available", default=True)
    is_blocked = models.BooleanField("Blocked", default=False)
    block_reason = models.CharField("Block Reason", max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Appointment Slot"
        verbose_name_plural = "Appointment Slots"
        unique_together = ["doctor", "date", "start_time"]
        ordering = ["date", "start_time"]

    def __str__(self):
        return (
            f"{self.doctor} - {self.date} "
            f"{self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}"
        )


class Appointment(models.Model):
    """Patient appointments with doctors."""

    class Status(models.TextChoices):
        SCHEDULED = "SCHEDULED", "Scheduled"
        CONFIRMED = "CONFIRMED", "Confirmed"
        CHECKED_IN = "CHECKED_IN", "Checked In"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"
        NO_SHOW = "NO_SHOW", "No Show"
        RESCHEDULED = "RESCHEDULED", "Rescheduled"

    class AppointmentType(models.TextChoices):
        CONSULTATION = "CONSULTATION", "Consultation"
        FOLLOW_UP = "FOLLOW_UP", "Follow Up"
        CHECKUP = "CHECKUP", "General Checkup"
        EMERGENCY = "EMERGENCY", "Emergency"
        PROCEDURE = "PROCEDURE", "Procedure"
        LAB_REVIEW = "LAB_REVIEW", "Lab Result Review"

    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        NORMAL = "NORMAL", "Normal"
        HIGH = "HIGH", "High"
        URGENT = "URGENT", "Urgent"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE,
        related_name="appointments",
    )
    doctor = models.ForeignKey(
        "doctors.Doctor", on_delete=models.CASCADE,
        related_name="appointments",
    )
    slot = models.OneToOneField(
        AppointmentSlot, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="appointment",
    )
    appointment_date = models.DateField("Appointment Date", db_index=True)
    appointment_time = models.TimeField("Appointment Time")
    end_time = models.TimeField("End Time", null=True, blank=True)
    appointment_type = models.CharField(
        "Type", max_length=20,
        choices=AppointmentType.choices, default=AppointmentType.CONSULTATION,
    )
    priority = models.CharField(
        "Priority", max_length=10,
        choices=Priority.choices, default=Priority.NORMAL,
    )
    status = models.CharField(
        "Status", max_length=20,
        choices=Status.choices, default=Status.SCHEDULED,
    )
    reason = models.TextField("Reason for Visit")
    symptoms = models.TextField("Symptoms", blank=True)
    notes = models.TextField("Doctor Notes", blank=True)
    diagnosis_summary = models.TextField("Diagnosis Summary", blank=True)
    follow_up_required = models.BooleanField("Follow-up Required", default=False)
    follow_up_date = models.DateField("Follow-up Date", null=True, blank=True)
    checked_in_at = models.DateTimeField("Checked In At", null=True, blank=True)
    started_at = models.DateTimeField("Started At", null=True, blank=True)
    completed_at = models.DateTimeField("Completed At", null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="created_appointments",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Appointment"
        verbose_name_plural = "Appointments"
        ordering = ["appointment_date", "appointment_time"]
        indexes = [
            models.Index(fields=["doctor", "appointment_date"]),
            models.Index(fields=["patient", "appointment_date"]),
            models.Index(fields=["status", "appointment_date"]),
        ]

    def __str__(self):
        return (
            f"{self.patient} with {self.doctor} on "
            f"{self.appointment_date} at {self.appointment_time.strftime('%H:%M')}"
        )

    @property
    def duration_minutes(self):
        if self.started_at and self.completed_at:
            delta = self.completed_at - self.started_at
            return int(delta.total_seconds() / 60)
        return None


class Cancellation(models.Model):
    """Records of appointment cancellations with reasons."""

    class CancelledBy(models.TextChoices):
        PATIENT = "PATIENT", "Patient"
        DOCTOR = "DOCTOR", "Doctor"
        ADMIN = "ADMIN", "Admin"
        SYSTEM = "SYSTEM", "System"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    appointment = models.OneToOneField(
        Appointment, on_delete=models.CASCADE, related_name="cancellation",
    )
    cancelled_by_role = models.CharField(
        "Cancelled By", max_length=10, choices=CancelledBy.choices,
    )
    cancelled_by_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="cancelled_appointments",
    )
    reason = models.TextField("Cancellation Reason")
    is_rescheduled = models.BooleanField("Rescheduled", default=False)
    rescheduled_to = models.ForeignKey(
        Appointment, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="rescheduled_from",
    )
    cancelled_at = models.DateTimeField(auto_now_add=True)
    refund_amount = models.DecimalField(
        "Refund Amount", max_digits=10, decimal_places=2,
        null=True, blank=True,
    )
    refund_processed = models.BooleanField("Refund Processed", default=False)

    class Meta:
        verbose_name = "Cancellation"
        verbose_name_plural = "Cancellations"
        ordering = ["-cancelled_at"]

    def __str__(self):
        return f"Cancellation: {self.appointment} - {self.reason[:50]}"
