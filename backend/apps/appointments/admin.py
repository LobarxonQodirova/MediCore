"""
Admin configuration for appointments app.
"""

from django.contrib import admin

from .models import Appointment, AppointmentSlot, Cancellation


class CancellationInline(admin.StackedInline):
    model = Cancellation
    extra = 0
    readonly_fields = ("cancelled_at",)


@admin.register(AppointmentSlot)
class AppointmentSlotAdmin(admin.ModelAdmin):
    list_display = ("doctor", "date", "start_time", "end_time", "is_available", "is_blocked")
    list_filter = ("is_available", "is_blocked", "date")
    search_fields = ("doctor__user__first_name", "doctor__user__last_name")
    date_hierarchy = "date"


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "patient", "doctor", "appointment_date", "appointment_time",
        "appointment_type", "priority", "status",
    )
    list_filter = ("status", "appointment_type", "priority", "appointment_date")
    search_fields = (
        "patient__first_name", "patient__last_name", "patient__mrn",
        "doctor__user__first_name", "doctor__user__last_name",
    )
    readonly_fields = (
        "created_at", "updated_at", "checked_in_at",
        "started_at", "completed_at",
    )
    date_hierarchy = "appointment_date"
    inlines = [CancellationInline]

    fieldsets = (
        (None, {
            "fields": (
                "patient", "doctor", "slot", "status",
            ),
        }),
        ("Scheduling", {
            "fields": (
                "appointment_date", "appointment_time", "end_time",
                "appointment_type", "priority",
            ),
        }),
        ("Clinical", {
            "fields": (
                "reason", "symptoms", "notes",
                "diagnosis_summary", "follow_up_required", "follow_up_date",
            ),
        }),
        ("Timestamps", {
            "fields": (
                "checked_in_at", "started_at", "completed_at",
                "created_by", "created_at", "updated_at",
            ),
        }),
    )


@admin.register(Cancellation)
class CancellationAdmin(admin.ModelAdmin):
    list_display = (
        "appointment", "cancelled_by_role", "cancelled_by_user",
        "is_rescheduled", "refund_processed", "cancelled_at",
    )
    list_filter = ("cancelled_by_role", "is_rescheduled", "refund_processed")
    search_fields = ("reason",)
    readonly_fields = ("cancelled_at",)
