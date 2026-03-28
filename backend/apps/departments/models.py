"""
Department, Ward, Bed, and BedAllocation models for MediCore HMS.
"""

import uuid

from django.conf import settings
from django.db import models


class Department(models.Model):
    """Hospital departments such as Cardiology, Orthopedics, etc."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField("Department Name", max_length=200, unique=True)
    code = models.CharField("Department Code", max_length=10, unique=True)
    description = models.TextField("Description", blank=True)
    head_of_department = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="headed_departments",
    )
    floor = models.CharField("Floor/Building", max_length=50, blank=True)
    phone_extension = models.CharField("Phone Extension", max_length=20, blank=True)
    email = models.EmailField("Department Email", blank=True)
    is_active = models.BooleanField("Active", default=True)
    is_clinical = models.BooleanField("Clinical Department", default=True)
    operating_hours_start = models.TimeField("Operating Hours Start", null=True, blank=True)
    operating_hours_end = models.TimeField("Operating Hours End", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Department"
        verbose_name_plural = "Departments"
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def total_beds(self):
        return Bed.objects.filter(ward__department=self).count()

    @property
    def available_beds(self):
        return Bed.objects.filter(
            ward__department=self, status=Bed.Status.AVAILABLE,
        ).count()


class Ward(models.Model):
    """Wards within hospital departments."""

    class WardType(models.TextChoices):
        GENERAL = "GENERAL", "General Ward"
        PRIVATE = "PRIVATE", "Private Ward"
        SEMI_PRIVATE = "SEMI_PRIVATE", "Semi-Private Ward"
        ICU = "ICU", "Intensive Care Unit"
        NICU = "NICU", "Neonatal ICU"
        CCU = "CCU", "Cardiac Care Unit"
        EMERGENCY = "EMERGENCY", "Emergency Ward"
        MATERNITY = "MATERNITY", "Maternity Ward"
        PEDIATRIC = "PEDIATRIC", "Pediatric Ward"
        SURGICAL = "SURGICAL", "Surgical Ward"
        ISOLATION = "ISOLATION", "Isolation Ward"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name="wards",
    )
    name = models.CharField("Ward Name", max_length=200)
    ward_type = models.CharField(
        "Ward Type", max_length=20, choices=WardType.choices, default=WardType.GENERAL,
    )
    floor = models.CharField("Floor", max_length=20, blank=True)
    total_beds = models.PositiveIntegerField("Total Bed Capacity", default=0)
    charge_per_day = models.DecimalField(
        "Daily Charge", max_digits=10, decimal_places=2, default=0,
    )
    nurse_in_charge = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="wards_in_charge",
    )
    is_active = models.BooleanField("Active", default=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Ward"
        verbose_name_plural = "Wards"
        unique_together = ["department", "name"]
        ordering = ["department", "name"]

    def __str__(self):
        return f"{self.name} ({self.department.code})"

    @property
    def occupied_beds_count(self):
        return self.beds.filter(status=Bed.Status.OCCUPIED).count()

    @property
    def available_beds_count(self):
        return self.beds.filter(status=Bed.Status.AVAILABLE).count()

    @property
    def occupancy_rate(self):
        total = self.beds.count()
        if total == 0:
            return 0.0
        occupied = self.occupied_beds_count
        return round((occupied / total) * 100, 1)


class Bed(models.Model):
    """Individual beds within hospital wards."""

    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        OCCUPIED = "OCCUPIED", "Occupied"
        RESERVED = "RESERVED", "Reserved"
        MAINTENANCE = "MAINTENANCE", "Under Maintenance"
        CLEANING = "CLEANING", "Being Cleaned"

    class BedType(models.TextChoices):
        STANDARD = "STANDARD", "Standard"
        ELECTRIC = "ELECTRIC", "Electric"
        ICU = "ICU", "ICU Bed"
        PEDIATRIC = "PEDIATRIC", "Pediatric"
        BARIATRIC = "BARIATRIC", "Bariatric"
        LOW = "LOW", "Low Bed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ward = models.ForeignKey(Ward, on_delete=models.CASCADE, related_name="beds")
    bed_number = models.CharField("Bed Number", max_length=20)
    bed_type = models.CharField(
        "Bed Type", max_length=20, choices=BedType.choices, default=BedType.STANDARD,
    )
    status = models.CharField(
        "Status", max_length=20, choices=Status.choices, default=Status.AVAILABLE,
    )
    has_oxygen = models.BooleanField("Oxygen Supply", default=False)
    has_suction = models.BooleanField("Suction Equipment", default=False)
    has_monitor = models.BooleanField("Patient Monitor", default=False)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Bed"
        verbose_name_plural = "Beds"
        unique_together = ["ward", "bed_number"]
        ordering = ["ward", "bed_number"]

    def __str__(self):
        return f"Bed {self.bed_number} - {self.ward.name}"


class BedAllocation(models.Model):
    """Records of bed assignments to patients."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        DISCHARGED = "DISCHARGED", "Discharged"
        TRANSFERRED = "TRANSFERRED", "Transferred"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bed = models.ForeignKey(Bed, on_delete=models.CASCADE, related_name="allocations")
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="bed_allocations",
    )
    admitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="bed_admissions",
    )
    admission_date = models.DateTimeField("Admission Date")
    expected_discharge_date = models.DateField(
        "Expected Discharge Date", null=True, blank=True,
    )
    actual_discharge_date = models.DateTimeField(
        "Actual Discharge Date", null=True, blank=True,
    )
    status = models.CharField(
        "Status", max_length=20, choices=Status.choices, default=Status.ACTIVE,
    )
    admission_reason = models.TextField("Admission Reason")
    discharge_notes = models.TextField("Discharge Notes", blank=True)
    discharge_summary = models.TextField("Discharge Summary", blank=True)
    discharged_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="bed_discharges",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Bed Allocation"
        verbose_name_plural = "Bed Allocations"
        ordering = ["-admission_date"]

    def __str__(self):
        return f"{self.patient} in {self.bed} (since {self.admission_date.date()})"

    @property
    def length_of_stay(self):
        from django.utils import timezone

        end = self.actual_discharge_date or timezone.now()
        return (end - self.admission_date).days

    def save(self, *args, **kwargs):
        """Update bed status when allocation changes."""
        if self.status == self.Status.ACTIVE:
            self.bed.status = Bed.Status.OCCUPIED
            self.bed.save()
        elif self.status in (self.Status.DISCHARGED, self.Status.TRANSFERRED):
            self.bed.status = Bed.Status.CLEANING
            self.bed.save()
        super().save(*args, **kwargs)
