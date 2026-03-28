"""
Pharmacy models: Medicine, MedicineStock, Dispensation.
"""

import uuid

from django.conf import settings
from django.db import models


class Medicine(models.Model):
    """Catalogue of medicines available in the hospital pharmacy."""

    class Category(models.TextChoices):
        ANTIBIOTIC = "ANTIBIOTIC", "Antibiotic"
        ANALGESIC = "ANALGESIC", "Analgesic / Pain Reliever"
        ANTIVIRAL = "ANTIVIRAL", "Antiviral"
        CARDIOVASCULAR = "CARDIOVASCULAR", "Cardiovascular"
        RESPIRATORY = "RESPIRATORY", "Respiratory"
        GASTROINTESTINAL = "GASTROINTESTINAL", "Gastrointestinal"
        DERMATOLOGICAL = "DERMATOLOGICAL", "Dermatological"
        NEUROLOGICAL = "NEUROLOGICAL", "Neurological"
        PSYCHIATRIC = "PSYCHIATRIC", "Psychiatric"
        ENDOCRINE = "ENDOCRINE", "Endocrine"
        VITAMIN = "VITAMIN", "Vitamin / Supplement"
        OTHER = "OTHER", "Other"

    class DosageForm(models.TextChoices):
        TABLET = "TABLET", "Tablet"
        CAPSULE = "CAPSULE", "Capsule"
        SYRUP = "SYRUP", "Syrup"
        INJECTION = "INJECTION", "Injection"
        CREAM = "CREAM", "Cream / Ointment"
        DROPS = "DROPS", "Drops"
        INHALER = "INHALER", "Inhaler"
        SUPPOSITORY = "SUPPOSITORY", "Suppository"
        PATCH = "PATCH", "Patch"
        POWDER = "POWDER", "Powder"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField("Medicine Name", max_length=300, db_index=True)
    generic_name = models.CharField("Generic Name", max_length=300, blank=True)
    brand_name = models.CharField("Brand Name", max_length=200, blank=True)
    category = models.CharField(
        "Category", max_length=20,
        choices=Category.choices, default=Category.OTHER,
    )
    dosage_form = models.CharField(
        "Dosage Form", max_length=20,
        choices=DosageForm.choices, default=DosageForm.TABLET,
    )
    strength = models.CharField("Strength", max_length=100, blank=True)
    manufacturer = models.CharField("Manufacturer", max_length=200, blank=True)
    description = models.TextField("Description", blank=True)
    side_effects = models.TextField("Side Effects", blank=True)
    contraindications = models.TextField("Contraindications", blank=True)
    unit_price = models.DecimalField(
        "Unit Price", max_digits=10, decimal_places=2, default=0,
    )
    requires_prescription = models.BooleanField("Requires Prescription", default=True)
    is_controlled = models.BooleanField("Controlled Substance", default=False)
    is_active = models.BooleanField("Active in Formulary", default=True)
    reorder_level = models.PositiveIntegerField("Reorder Level", default=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Medicine"
        verbose_name_plural = "Medicines"
        ordering = ["name"]

    def __str__(self):
        display = self.name
        if self.strength:
            display += f" ({self.strength})"
        return display

    @property
    def current_stock(self):
        from django.db.models import Sum

        total = self.stock_entries.filter(
            is_expired=False,
        ).aggregate(total=Sum("quantity_available"))
        return total["total"] or 0

    @property
    def is_low_stock(self):
        return self.current_stock <= self.reorder_level


class MedicineStock(models.Model):
    """Individual stock batches of medicines."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    medicine = models.ForeignKey(
        Medicine, on_delete=models.CASCADE, related_name="stock_entries",
    )
    batch_number = models.CharField("Batch Number", max_length=100, db_index=True)
    quantity_received = models.PositiveIntegerField("Quantity Received")
    quantity_available = models.PositiveIntegerField("Quantity Available")
    unit_cost = models.DecimalField(
        "Unit Cost", max_digits=10, decimal_places=2, default=0,
    )
    supplier = models.CharField("Supplier", max_length=200, blank=True)
    manufacture_date = models.DateField("Manufacture Date", null=True, blank=True)
    expiry_date = models.DateField("Expiry Date")
    is_expired = models.BooleanField("Expired", default=False)
    received_date = models.DateField("Received Date")
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="received_stock",
    )
    location = models.CharField("Storage Location", max_length=100, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Medicine Stock"
        verbose_name_plural = "Medicine Stock Entries"
        ordering = ["expiry_date"]
        unique_together = ["medicine", "batch_number"]

    def __str__(self):
        return f"{self.medicine.name} - Batch {self.batch_number} (Qty: {self.quantity_available})"

    @property
    def is_expiring_soon(self):
        from datetime import timedelta

        from django.utils import timezone

        threshold = timezone.now().date() + timedelta(days=90)
        return not self.is_expired and self.expiry_date <= threshold

    def save(self, *args, **kwargs):
        from django.utils import timezone

        if self.expiry_date <= timezone.now().date():
            self.is_expired = True
        super().save(*args, **kwargs)


class Dispensation(models.Model):
    """Records of medicines dispensed to patients."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        DISPENSED = "DISPENSED", "Dispensed"
        PARTIALLY_DISPENSED = "PARTIALLY", "Partially Dispensed"
        RETURNED = "RETURNED", "Returned"
        CANCELLED = "CANCELLED", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    prescription = models.ForeignKey(
        "records.Prescription", on_delete=models.CASCADE,
        related_name="dispensations",
    )
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE,
        related_name="dispensations",
    )
    medicine = models.ForeignKey(
        Medicine, on_delete=models.CASCADE, related_name="dispensations",
    )
    stock_batch = models.ForeignKey(
        MedicineStock, on_delete=models.SET_NULL,
        null=True, related_name="dispensations",
    )
    quantity_requested = models.PositiveIntegerField("Quantity Requested")
    quantity_dispensed = models.PositiveIntegerField("Quantity Dispensed", default=0)
    unit_price = models.DecimalField(
        "Unit Price", max_digits=10, decimal_places=2,
    )
    total_price = models.DecimalField(
        "Total Price", max_digits=10, decimal_places=2,
    )
    status = models.CharField(
        "Status", max_length=20,
        choices=Status.choices, default=Status.PENDING,
    )
    dispensed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="dispensations_made",
    )
    dispensed_at = models.DateTimeField("Dispensed At", null=True, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Dispensation"
        verbose_name_plural = "Dispensations"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.medicine.name} x{self.quantity_dispensed} to {self.patient}"

    def save(self, *args, **kwargs):
        self.total_price = self.unit_price * self.quantity_dispensed
        super().save(*args, **kwargs)
