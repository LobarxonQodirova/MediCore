"""
Patient-related models for MediCore HMS.
"""

import uuid
from datetime import date

from django.conf import settings
from django.db import models


class Patient(models.Model):
    """Core patient model with demographics and registration info."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        DECEASED = "DECEASED", "Deceased"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="patient_record"
    )
    mrn = models.CharField(
        "Medical Record Number", max_length=20, unique=True, db_index=True
    )
    first_name = models.CharField("First Name", max_length=150)
    last_name = models.CharField("Last Name", max_length=150)
    date_of_birth = models.DateField("Date of Birth")
    gender = models.CharField(
        "Gender", max_length=10,
        choices=[("M", "Male"), ("F", "Female"), ("O", "Other")],
    )
    blood_group = models.CharField(
        "Blood Group", max_length=5,
        choices=[
            ("A+", "A+"), ("A-", "A-"), ("B+", "B+"), ("B-", "B-"),
            ("AB+", "AB+"), ("AB-", "AB-"), ("O+", "O+"), ("O-", "O-"),
        ],
        blank=True,
    )
    phone = models.CharField("Phone Number", max_length=20)
    email = models.EmailField("Email Address", blank=True)
    address = models.TextField("Address")
    city = models.CharField("City", max_length=100, blank=True)
    state = models.CharField("State/Province", max_length=100, blank=True)
    zip_code = models.CharField("ZIP/Postal Code", max_length=20, blank=True)
    country = models.CharField("Country", max_length=100, default="US")
    emergency_contact_name = models.CharField("Emergency Contact Name", max_length=200)
    emergency_contact_phone = models.CharField("Emergency Contact Phone", max_length=20)
    emergency_contact_relationship = models.CharField(
        "Relationship", max_length=50
    )
    occupation = models.CharField("Occupation", max_length=100, blank=True)
    marital_status = models.CharField(
        "Marital Status", max_length=20,
        choices=[
            ("SINGLE", "Single"), ("MARRIED", "Married"),
            ("DIVORCED", "Divorced"), ("WIDOWED", "Widowed"),
        ],
        blank=True,
    )
    nationality = models.CharField("Nationality", max_length=100, blank=True)
    status = models.CharField(
        "Status", max_length=10, choices=Status.choices, default=Status.ACTIVE
    )
    notes = models.TextField("Notes", blank=True)
    registered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="registered_patients"
    )
    registered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"
        ordering = ["-registered_at"]

    def __str__(self):
        return f"{self.mrn} - {self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self):
        today = date.today()
        born = self.date_of_birth
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))

    def save(self, *args, **kwargs):
        if not self.mrn:
            last_patient = Patient.objects.order_by("-registered_at").first()
            if last_patient and last_patient.mrn.startswith("MRN"):
                try:
                    last_num = int(last_patient.mrn[3:])
                    self.mrn = f"MRN{last_num + 1:07d}"
                except ValueError:
                    self.mrn = "MRN0000001"
            else:
                self.mrn = "MRN0000001"
        super().save(*args, **kwargs)


class MedicalHistory(models.Model):
    """Patient's medical history records."""

    class ConditionType(models.TextChoices):
        CHRONIC = "CHRONIC", "Chronic Condition"
        SURGICAL = "SURGICAL", "Surgical History"
        FAMILY = "FAMILY", "Family History"
        SOCIAL = "SOCIAL", "Social History"
        PAST = "PAST", "Past Medical History"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="medical_histories"
    )
    condition_type = models.CharField(
        "Condition Type", max_length=20, choices=ConditionType.choices
    )
    condition_name = models.CharField("Condition/Procedure Name", max_length=300)
    description = models.TextField("Description", blank=True)
    diagnosed_date = models.DateField("Date Diagnosed/Performed", null=True, blank=True)
    is_resolved = models.BooleanField("Resolved", default=False)
    resolved_date = models.DateField("Date Resolved", null=True, blank=True)
    notes = models.TextField("Notes", blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Medical History"
        verbose_name_plural = "Medical Histories"
        ordering = ["-diagnosed_date"]

    def __str__(self):
        return f"{self.patient.full_name} - {self.condition_name}"


class Allergy(models.Model):
    """Patient allergy records."""

    class Severity(models.TextChoices):
        MILD = "MILD", "Mild"
        MODERATE = "MODERATE", "Moderate"
        SEVERE = "SEVERE", "Severe"
        LIFE_THREATENING = "LIFE_THREATENING", "Life Threatening"

    class AllergyType(models.TextChoices):
        DRUG = "DRUG", "Drug Allergy"
        FOOD = "FOOD", "Food Allergy"
        ENVIRONMENTAL = "ENVIRONMENTAL", "Environmental Allergy"
        OTHER = "OTHER", "Other"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="allergies"
    )
    allergy_type = models.CharField(
        "Allergy Type", max_length=20, choices=AllergyType.choices
    )
    allergen = models.CharField("Allergen", max_length=200)
    reaction = models.CharField("Reaction", max_length=300)
    severity = models.CharField(
        "Severity", max_length=20, choices=Severity.choices
    )
    onset_date = models.DateField("Onset Date", null=True, blank=True)
    is_active = models.BooleanField("Active", default=True)
    notes = models.TextField("Notes", blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Allergy"
        verbose_name_plural = "Allergies"
        ordering = ["-severity"]

    def __str__(self):
        return f"{self.patient.full_name} - {self.allergen} ({self.get_severity_display()})"


class Insurance(models.Model):
    """Patient insurance information."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        EXPIRED = "EXPIRED", "Expired"
        SUSPENDED = "SUSPENDED", "Suspended"
        CANCELLED = "CANCELLED", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="insurance_records"
    )
    provider_name = models.CharField("Insurance Provider", max_length=200)
    policy_number = models.CharField("Policy Number", max_length=50)
    group_number = models.CharField("Group Number", max_length=50, blank=True)
    subscriber_name = models.CharField("Subscriber Name", max_length=200)
    subscriber_relationship = models.CharField(
        "Relationship to Subscriber", max_length=50, default="Self"
    )
    coverage_type = models.CharField(
        "Coverage Type", max_length=50,
        choices=[
            ("FULL", "Full Coverage"), ("PARTIAL", "Partial Coverage"),
            ("EMERGENCY", "Emergency Only"), ("OUTPATIENT", "Outpatient Only"),
        ],
        default="FULL",
    )
    coverage_percentage = models.DecimalField(
        "Coverage Percentage", max_digits=5, decimal_places=2, default=80.00
    )
    max_coverage_amount = models.DecimalField(
        "Max Coverage Amount", max_digits=12, decimal_places=2, null=True, blank=True
    )
    effective_date = models.DateField("Effective Date")
    expiry_date = models.DateField("Expiry Date")
    status = models.CharField(
        "Status", max_length=20, choices=Status.choices, default=Status.ACTIVE
    )
    is_primary = models.BooleanField("Primary Insurance", default=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Insurance"
        verbose_name_plural = "Insurance Records"
        ordering = ["-is_primary", "-effective_date"]

    def __str__(self):
        return f"{self.patient.full_name} - {self.provider_name} ({self.policy_number})"

    @property
    def is_valid(self):
        today = date.today()
        return (
            self.status == self.Status.ACTIVE
            and self.effective_date <= today <= self.expiry_date
        )
