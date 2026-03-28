"""
Admin configuration for patients app.
"""

from django.contrib import admin

from .models import Allergy, Insurance, MedicalHistory, Patient


class AllergyInline(admin.TabularInline):
    model = Allergy
    extra = 0
    fields = ("allergy_type", "allergen", "reaction", "severity", "is_active")


class MedicalHistoryInline(admin.TabularInline):
    model = MedicalHistory
    extra = 0
    fields = ("condition_type", "condition_name", "diagnosed_date", "is_resolved")


class InsuranceInline(admin.TabularInline):
    model = Insurance
    extra = 0
    fields = ("provider_name", "policy_number", "coverage_type", "status", "is_primary")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = (
        "mrn", "first_name", "last_name", "date_of_birth",
        "gender", "phone", "status", "registered_at",
    )
    list_filter = ("status", "gender", "blood_group", "city", "state")
    search_fields = ("mrn", "first_name", "last_name", "phone", "email")
    readonly_fields = ("mrn", "registered_at", "updated_at")
    inlines = [AllergyInline, MedicalHistoryInline, InsuranceInline]

    fieldsets = (
        ("Registration", {"fields": ("mrn", "user", "status", "registered_by")}),
        ("Personal Information", {
            "fields": (
                "first_name", "last_name", "date_of_birth", "gender",
                "blood_group", "phone", "email", "nationality",
                "occupation", "marital_status",
            ),
        }),
        ("Address", {"fields": ("address", "city", "state", "zip_code", "country")}),
        ("Emergency Contact", {
            "fields": (
                "emergency_contact_name", "emergency_contact_phone",
                "emergency_contact_relationship",
            ),
        }),
        ("Notes", {"fields": ("notes",)}),
        ("Timestamps", {"fields": ("registered_at", "updated_at")}),
    )


@admin.register(MedicalHistory)
class MedicalHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "patient", "condition_type", "condition_name",
        "diagnosed_date", "is_resolved",
    )
    list_filter = ("condition_type", "is_resolved")
    search_fields = ("condition_name", "patient__first_name", "patient__last_name")


@admin.register(Allergy)
class AllergyAdmin(admin.ModelAdmin):
    list_display = ("patient", "allergy_type", "allergen", "severity", "is_active")
    list_filter = ("allergy_type", "severity", "is_active")
    search_fields = ("allergen", "patient__first_name", "patient__last_name")


@admin.register(Insurance)
class InsuranceAdmin(admin.ModelAdmin):
    list_display = (
        "patient", "provider_name", "policy_number",
        "coverage_type", "status", "is_primary",
    )
    list_filter = ("status", "coverage_type", "is_primary")
    search_fields = ("provider_name", "policy_number", "patient__first_name")
