"""
Admin configuration for accounts app.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import DoctorProfile, NurseProfile, PatientProfile, StaffRole, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "first_name", "last_name", "role", "is_active", "created_at")
    list_filter = ("role", "is_active", "is_staff", "gender")
    search_fields = ("email", "first_name", "last_name", "phone")
    ordering = ("-created_at",)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal Info", {"fields": ("first_name", "last_name", "phone", "date_of_birth", "gender", "address", "profile_picture")}),
        ("Role & Permissions", {"fields": ("role", "is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login",)}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "first_name", "last_name", "role", "password1", "password2"),
        }),
    )


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "specialization", "license_number", "department", "is_available")
    list_filter = ("specialization", "department", "is_available")
    search_fields = ("user__first_name", "user__last_name", "license_number")


@admin.register(NurseProfile)
class NurseProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "license_number", "department", "shift", "ward_assigned")
    list_filter = ("department", "shift")
    search_fields = ("user__first_name", "user__last_name", "license_number")


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "blood_group", "emergency_contact_name", "nationality")
    list_filter = ("blood_group", "marital_status")
    search_fields = ("user__first_name", "user__last_name")


@admin.register(StaffRole)
class StaffRoleAdmin(admin.ModelAdmin):
    list_display = ("user", "role_name", "department", "is_primary", "assigned_at")
    list_filter = ("role_name", "department", "is_primary")
    search_fields = ("user__first_name", "user__last_name", "role_name")
