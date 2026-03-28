"""
Admin configuration for departments app.
"""

from django.contrib import admin

from .models import Bed, BedAllocation, Department, Ward


class WardInline(admin.TabularInline):
    model = Ward
    extra = 0
    fields = ("name", "ward_type", "floor", "total_beds", "charge_per_day", "is_active")


class BedInline(admin.TabularInline):
    model = Bed
    extra = 0
    fields = ("bed_number", "bed_type", "status", "has_oxygen", "has_suction", "has_monitor")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = (
        "code", "name", "head_of_department", "floor",
        "is_active", "is_clinical",
    )
    list_filter = ("is_active", "is_clinical")
    search_fields = ("name", "code")
    inlines = [WardInline]
    readonly_fields = ("created_at", "updated_at")


@admin.register(Ward)
class WardAdmin(admin.ModelAdmin):
    list_display = (
        "name", "department", "ward_type", "floor",
        "total_beds", "charge_per_day", "is_active",
    )
    list_filter = ("ward_type", "is_active", "department")
    search_fields = ("name", "department__name")
    inlines = [BedInline]
    readonly_fields = ("created_at", "updated_at")


@admin.register(Bed)
class BedAdmin(admin.ModelAdmin):
    list_display = (
        "bed_number", "ward", "bed_type", "status",
        "has_oxygen", "has_suction", "has_monitor",
    )
    list_filter = ("status", "bed_type", "ward__department")
    search_fields = ("bed_number", "ward__name")
    readonly_fields = ("created_at", "updated_at")


@admin.register(BedAllocation)
class BedAllocationAdmin(admin.ModelAdmin):
    list_display = (
        "patient", "bed", "admission_date",
        "expected_discharge_date", "actual_discharge_date", "status",
    )
    list_filter = ("status",)
    search_fields = (
        "patient__first_name", "patient__last_name",
        "patient__mrn", "bed__bed_number",
    )
    readonly_fields = ("created_at", "updated_at")
