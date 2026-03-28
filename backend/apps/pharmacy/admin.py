"""
Admin configuration for pharmacy app.
"""

from django.contrib import admin

from .models import Dispensation, Medicine, MedicineStock


class MedicineStockInline(admin.TabularInline):
    model = MedicineStock
    extra = 0
    fields = (
        "batch_number", "quantity_received", "quantity_available",
        "expiry_date", "is_expired", "supplier",
    )
    readonly_fields = ("is_expired",)


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = (
        "name", "generic_name", "category", "dosage_form",
        "strength", "unit_price", "requires_prescription",
        "is_controlled", "is_active",
    )
    list_filter = (
        "category", "dosage_form", "requires_prescription",
        "is_controlled", "is_active",
    )
    search_fields = ("name", "generic_name", "brand_name", "manufacturer")
    readonly_fields = ("created_at", "updated_at")
    inlines = [MedicineStockInline]

    fieldsets = (
        (None, {"fields": ("name", "generic_name", "brand_name")}),
        ("Classification", {
            "fields": (
                "category", "dosage_form", "strength", "manufacturer",
            ),
        }),
        ("Details", {
            "fields": ("description", "side_effects", "contraindications"),
        }),
        ("Pricing & Control", {
            "fields": (
                "unit_price", "requires_prescription",
                "is_controlled", "is_active", "reorder_level",
            ),
        }),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(MedicineStock)
class MedicineStockAdmin(admin.ModelAdmin):
    list_display = (
        "medicine", "batch_number", "quantity_received",
        "quantity_available", "expiry_date", "is_expired",
        "supplier", "received_date",
    )
    list_filter = ("is_expired", "supplier")
    search_fields = ("batch_number", "medicine__name", "supplier")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Dispensation)
class DispensationAdmin(admin.ModelAdmin):
    list_display = (
        "patient", "medicine", "quantity_requested",
        "quantity_dispensed", "total_price", "status",
        "dispensed_by", "dispensed_at",
    )
    list_filter = ("status",)
    search_fields = (
        "patient__first_name", "patient__last_name",
        "patient__mrn", "medicine__name",
    )
    readonly_fields = ("total_price", "created_at", "updated_at")
