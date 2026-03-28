"""
Doctor and specialization models for MediCore HMS.
"""

import uuid
from datetime import time

from django.conf import settings
from django.db import models


class Specialization(models.Model):
    """Medical specialization categories for doctors."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField("Specialization Name", max_length=200, unique=True)
    description = models.TextField("Description", blank=True)
    is_active = models.BooleanField("Active", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Specialization"
        verbose_name_plural = "Specializations"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Doctor(models.Model):
    """Doctor model extending the user with clinical details."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_LEAVE = "ON_LEAVE", "On Leave"
        INACTIVE = "INACTIVE", "Inactive"
        SUSPENDED = "SUSPENDED", "Suspended"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="doctor_record",
    )
    specialization = models.ForeignKey(
        Specialization, on_delete=models.SET_NULL, null=True,
        related_name="doctors",
    )
    license_number = models.CharField(
        "Medical License Number", max_length=50, unique=True, db_index=True,
    )
    qualification = models.CharField("Qualification", max_length=300)
    experience_years = models.PositiveIntegerField("Years of Experience", default=0)
    department = models.CharField("Department", max_length=100, blank=True)
    consultation_fee = models.DecimalField(
        "Consultation Fee", max_digits=10, decimal_places=2, default=0,
    )
    bio = models.TextField("Biography", blank=True)
    status = models.CharField(
        "Status", max_length=20, choices=Status.choices, default=Status.ACTIVE,
    )
    max_patients_per_day = models.PositiveIntegerField(
        "Max Patients Per Day", default=20,
    )
    average_consultation_duration = models.PositiveIntegerField(
        "Avg Consultation Duration (minutes)", default=30,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Doctor"
        verbose_name_plural = "Doctors"
        ordering = ["user__last_name", "user__first_name"]

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} - {self.specialization}"

    @property
    def full_name(self):
        return f"Dr. {self.user.get_full_name()}"

    @property
    def is_available(self):
        return self.status == self.Status.ACTIVE


class DoctorSchedule(models.Model):
    """Weekly schedule slots for a doctor."""

    class DayOfWeek(models.IntegerChoices):
        MONDAY = 0, "Monday"
        TUESDAY = 1, "Tuesday"
        WEDNESDAY = 2, "Wednesday"
        THURSDAY = 3, "Thursday"
        FRIDAY = 4, "Friday"
        SATURDAY = 5, "Saturday"
        SUNDAY = 6, "Sunday"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    doctor = models.ForeignKey(
        Doctor, on_delete=models.CASCADE, related_name="schedules",
    )
    day_of_week = models.IntegerField(
        "Day of Week", choices=DayOfWeek.choices,
    )
    start_time = models.TimeField("Start Time", default=time(9, 0))
    end_time = models.TimeField("End Time", default=time(17, 0))
    break_start = models.TimeField("Break Start", null=True, blank=True)
    break_end = models.TimeField("Break End", null=True, blank=True)
    slot_duration = models.PositiveIntegerField(
        "Slot Duration (minutes)", default=30,
    )
    max_appointments = models.PositiveIntegerField(
        "Max Appointments", default=16,
    )
    is_available = models.BooleanField("Available", default=True)
    location = models.CharField("Location/Room", max_length=100, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Doctor Schedule"
        verbose_name_plural = "Doctor Schedules"
        unique_together = ["doctor", "day_of_week"]
        ordering = ["day_of_week", "start_time"]

    def __str__(self):
        return (
            f"{self.doctor.full_name} - "
            f"{self.get_day_of_week_display()} "
            f"{self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}"
        )

    @property
    def total_hours(self):
        from datetime import datetime, timedelta

        start = datetime.combine(datetime.today(), self.start_time)
        end = datetime.combine(datetime.today(), self.end_time)
        total = end - start
        if self.break_start and self.break_end:
            brk_start = datetime.combine(datetime.today(), self.break_start)
            brk_end = datetime.combine(datetime.today(), self.break_end)
            total -= brk_end - brk_start
        return total.total_seconds() / 3600
