"""
Admin configuration for records app.
"""

from django.contrib import admin

from .models import Diagnosis, LabOrder, LabResult, MedicalRecord, Prescription


class DiagnosisInline(admin.TabularInline):
    model = Diagnosis
    extra = 0
    fields = ("icd_code", "name", "diagnosis_type", "severity", "is_chronic")


class PrescriptionInline(admin.TabularInline):
    model = Prescription
    extra = 0
    fields = (
        "medicine_name", "dosage", "frequency", "route",
        "duration_days", "status", "is_dispensed",
    )


class LabOrderInline(admin.TabularInline):
    model = LabOrder
    extra = 0
    fields = ("test_name", "test_code", "priority", "status")


@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = (
        "patient", "doctor", "visit_type",
        "visit_date", "chief_complaint", "is_finalized",
    )
    list_filter = ("visit_type", "is_finalized")
    search_fields = (
        "patient__first_name", "patient__last_name",
        "patient__mrn", "chief_complaint",
    )
    readonly_fields = ("created_at", "updated_at", "finalized_at")
    date_hierarchy = "visit_date"
    inlines = [DiagnosisInline, PrescriptionInline, LabOrderInline]

    fieldsets = (
        (None, {"fields": ("patient", "doctor", "appointment", "visit_type", "visit_date")}),
        ("Clinical Notes", {
            "fields": (
                "chief_complaint", "history_of_present_illness",
                "physical_examination", "vital_signs",
                "assessment", "plan", "follow_up_instructions",
            ),
        }),
        ("Status", {"fields": ("is_finalized", "finalized_at")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(Diagnosis)
class DiagnosisAdmin(admin.ModelAdmin):
    list_display = ("name", "icd_code", "diagnosis_type", "severity", "is_chronic")
    list_filter = ("diagnosis_type", "severity", "is_chronic")
    search_fields = ("name", "icd_code")


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = (
        "medicine_name", "dosage", "frequency",
        "route", "status", "is_dispensed",
    )
    list_filter = ("status", "route", "is_dispensed", "is_refillable")
    search_fields = ("medicine_name",)


@admin.register(LabOrder)
class LabOrderAdmin(admin.ModelAdmin):
    list_display = (
        "test_name", "patient", "priority",
        "status", "ordered_by", "created_at",
    )
    list_filter = ("status", "priority", "test_category")
    search_fields = ("test_name", "test_code", "patient__mrn")


@admin.register(LabResult)
class LabResultAdmin(admin.ModelAdmin):
    list_display = (
        "lab_order", "result_status",
        "is_verified", "verified_by", "reported_at",
    )
    list_filter = ("result_status", "is_verified")
    search_fields = ("lab_order__test_name",)
