"""
Medical records models: MedicalRecord, Diagnosis, Prescription, LabOrder, LabResult.
"""

import uuid

from django.conf import settings
from django.db import models


class MedicalRecord(models.Model):
    """Core medical record linking a patient visit to clinical documentation."""

    class VisitType(models.TextChoices):
        OUTPATIENT = "OUTPATIENT", "Outpatient"
        INPATIENT = "INPATIENT", "Inpatient"
        EMERGENCY = "EMERGENCY", "Emergency"
        TELEMEDICINE = "TELEMEDICINE", "Telemedicine"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="medical_records",
    )
    doctor = models.ForeignKey(
        "doctors.Doctor", on_delete=models.SET_NULL,
        null=True, related_name="medical_records",
    )
    appointment = models.OneToOneField(
        "appointments.Appointment", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="medical_record",
    )
    visit_type = models.CharField(
        "Visit Type", max_length=20,
        choices=VisitType.choices, default=VisitType.OUTPATIENT,
    )
    visit_date = models.DateTimeField("Visit Date")
    chief_complaint = models.TextField("Chief Complaint")
    history_of_present_illness = models.TextField("History of Present Illness", blank=True)
    physical_examination = models.TextField("Physical Examination", blank=True)
    vital_signs = models.JSONField("Vital Signs", default=dict, blank=True)
    assessment = models.TextField("Assessment", blank=True)
    plan = models.TextField("Treatment Plan", blank=True)
    follow_up_instructions = models.TextField("Follow-up Instructions", blank=True)
    is_finalized = models.BooleanField("Finalized", default=False)
    finalized_at = models.DateTimeField("Finalized At", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Medical Record"
        verbose_name_plural = "Medical Records"
        ordering = ["-visit_date"]
        indexes = [
            models.Index(fields=["patient", "-visit_date"]),
        ]

    def __str__(self):
        return f"Record {self.id} - {self.patient} ({self.visit_date.date()})"


class Diagnosis(models.Model):
    """Diagnoses associated with a medical record."""

    class DiagnosisType(models.TextChoices):
        PRIMARY = "PRIMARY", "Primary"
        SECONDARY = "SECONDARY", "Secondary"
        DIFFERENTIAL = "DIFFERENTIAL", "Differential"
        WORKING = "WORKING", "Working"

    class Severity(models.TextChoices):
        MILD = "MILD", "Mild"
        MODERATE = "MODERATE", "Moderate"
        SEVERE = "SEVERE", "Severe"
        CRITICAL = "CRITICAL", "Critical"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    medical_record = models.ForeignKey(
        MedicalRecord, on_delete=models.CASCADE, related_name="diagnoses",
    )
    icd_code = models.CharField("ICD-10 Code", max_length=20, blank=True)
    name = models.CharField("Diagnosis Name", max_length=300)
    description = models.TextField("Description", blank=True)
    diagnosis_type = models.CharField(
        "Type", max_length=20,
        choices=DiagnosisType.choices, default=DiagnosisType.PRIMARY,
    )
    severity = models.CharField(
        "Severity", max_length=20,
        choices=Severity.choices, default=Severity.MODERATE,
    )
    is_chronic = models.BooleanField("Chronic Condition", default=False)
    onset_date = models.DateField("Onset Date", null=True, blank=True)
    notes = models.TextField("Notes", blank=True)
    diagnosed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Diagnosis"
        verbose_name_plural = "Diagnoses"
        ordering = ["diagnosis_type", "-created_at"]

    def __str__(self):
        return f"{self.icd_code} - {self.name}" if self.icd_code else self.name


class Prescription(models.Model):
    """Medication prescriptions linked to medical records."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"
        ON_HOLD = "ON_HOLD", "On Hold"

    class RouteOfAdministration(models.TextChoices):
        ORAL = "ORAL", "Oral"
        IV = "IV", "Intravenous"
        IM = "IM", "Intramuscular"
        SC = "SC", "Subcutaneous"
        TOPICAL = "TOPICAL", "Topical"
        INHALED = "INHALED", "Inhaled"
        RECTAL = "RECTAL", "Rectal"
        SUBLINGUAL = "SUBLINGUAL", "Sublingual"
        OPHTHALMIC = "OPHTHALMIC", "Ophthalmic"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    medical_record = models.ForeignKey(
        MedicalRecord, on_delete=models.CASCADE, related_name="prescriptions",
    )
    medicine = models.ForeignKey(
        "pharmacy.Medicine", on_delete=models.SET_NULL,
        null=True, related_name="prescriptions",
    )
    medicine_name = models.CharField("Medicine Name", max_length=300)
    dosage = models.CharField("Dosage", max_length=100)
    frequency = models.CharField("Frequency", max_length=100)
    route = models.CharField(
        "Route", max_length=20,
        choices=RouteOfAdministration.choices, default=RouteOfAdministration.ORAL,
    )
    duration_days = models.PositiveIntegerField("Duration (days)", default=7)
    quantity = models.PositiveIntegerField("Quantity", default=1)
    instructions = models.TextField("Special Instructions", blank=True)
    start_date = models.DateField("Start Date")
    end_date = models.DateField("End Date", null=True, blank=True)
    status = models.CharField(
        "Status", max_length=20,
        choices=Status.choices, default=Status.ACTIVE,
    )
    is_refillable = models.BooleanField("Refillable", default=False)
    refills_remaining = models.PositiveIntegerField("Refills Remaining", default=0)
    prescribed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
    )
    is_dispensed = models.BooleanField("Dispensed", default=False)
    dispensed_at = models.DateTimeField("Dispensed At", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Prescription"
        verbose_name_plural = "Prescriptions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.medicine_name} - {self.dosage} ({self.frequency})"


class LabOrder(models.Model):
    """Laboratory test orders from medical records."""

    class Status(models.TextChoices):
        ORDERED = "ORDERED", "Ordered"
        COLLECTED = "COLLECTED", "Sample Collected"
        PROCESSING = "PROCESSING", "Processing"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    class Priority(models.TextChoices):
        ROUTINE = "ROUTINE", "Routine"
        URGENT = "URGENT", "Urgent"
        STAT = "STAT", "STAT (Immediate)"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    medical_record = models.ForeignKey(
        MedicalRecord, on_delete=models.CASCADE, related_name="lab_orders",
    )
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="lab_orders",
    )
    test_name = models.CharField("Test Name", max_length=300)
    test_code = models.CharField("Test Code", max_length=50, blank=True)
    test_category = models.CharField("Test Category", max_length=100, blank=True)
    priority = models.CharField(
        "Priority", max_length=10,
        choices=Priority.choices, default=Priority.ROUTINE,
    )
    status = models.CharField(
        "Status", max_length=20,
        choices=Status.choices, default=Status.ORDERED,
    )
    clinical_notes = models.TextField("Clinical Notes/Reason", blank=True)
    fasting_required = models.BooleanField("Fasting Required", default=False)
    sample_type = models.CharField("Sample Type", max_length=100, blank=True)
    sample_collected_at = models.DateTimeField("Sample Collected At", null=True, blank=True)
    ordered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="lab_orders_ordered",
    )
    collected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="lab_orders_collected",
    )
    estimated_completion = models.DateTimeField(
        "Estimated Completion", null=True, blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Lab Order"
        verbose_name_plural = "Lab Orders"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.test_name} - {self.patient} ({self.get_status_display()})"


class LabResult(models.Model):
    """Results of laboratory tests."""

    class ResultStatus(models.TextChoices):
        NORMAL = "NORMAL", "Normal"
        ABNORMAL = "ABNORMAL", "Abnormal"
        CRITICAL = "CRITICAL", "Critical"
        INCONCLUSIVE = "INCONCLUSIVE", "Inconclusive"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lab_order = models.OneToOneField(
        LabOrder, on_delete=models.CASCADE, related_name="result",
    )
    result_value = models.TextField("Result Value")
    unit = models.CharField("Unit of Measurement", max_length=50, blank=True)
    reference_range = models.CharField("Reference Range", max_length=100, blank=True)
    result_status = models.CharField(
        "Result Status", max_length=20,
        choices=ResultStatus.choices, default=ResultStatus.NORMAL,
    )
    interpretation = models.TextField("Interpretation", blank=True)
    detailed_report = models.TextField("Detailed Report", blank=True)
    attachment = models.FileField(
        "Report Attachment", upload_to="lab_results/", null=True, blank=True,
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="verified_lab_results",
    )
    is_verified = models.BooleanField("Verified", default=False)
    verified_at = models.DateTimeField("Verified At", null=True, blank=True)
    reported_at = models.DateTimeField("Reported At", auto_now_add=True)

    class Meta:
        verbose_name = "Lab Result"
        verbose_name_plural = "Lab Results"
        ordering = ["-reported_at"]

    def __str__(self):
        return f"Result: {self.lab_order.test_name} - {self.get_result_status_display()}"
