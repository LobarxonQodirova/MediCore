"""
Admin configuration for doctors app.
"""

from django.contrib import admin

from .models import Doctor, DoctorSchedule, Specialization


class DoctorScheduleInline(admin.TabularInline):
    model = DoctorSchedule
    extra = 0
    fields = (
        "day_of_week", "start_time", "end_time",
        "break_start", "break_end", "slot_duration",
        "max_appointments", "is_available", "location",
    )


@admin.register(Specialization)
class SpecializationAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = (
        "user", "specialization", "license_number",
        "department", "experience_years", "consultation_fee", "status",
    )
    list_filter = ("status", "specialization", "department")
    search_fields = (
        "user__first_name", "user__last_name",
        "license_number", "specialization__name",
    )
    readonly_fields = ("created_at", "updated_at")
    inlines = [DoctorScheduleInline]

    fieldsets = (
        (None, {"fields": ("user", "specialization", "status")}),
        ("Professional Info", {
            "fields": (
                "license_number", "qualification", "experience_years",
                "department", "consultation_fee", "bio",
            ),
        }),
        ("Scheduling", {
            "fields": ("max_patients_per_day", "average_consultation_duration"),
        }),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(DoctorSchedule)
class DoctorScheduleAdmin(admin.ModelAdmin):
    list_display = (
        "doctor", "day_of_week", "start_time", "end_time",
        "slot_duration", "max_appointments", "is_available",
    )
    list_filter = ("day_of_week", "is_available")
    search_fields = ("doctor__user__first_name", "doctor__user__last_name")
