"""
Business logic services for the billing module.
"""

import logging
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

logger = logging.getLogger(__name__)


class InvoiceService:
    """Service class encapsulating invoice-related business logic."""

    @staticmethod
    def create_appointment_invoice(appointment):
        """
        Generate an invoice for a completed appointment.

        Pulls consultation fee from doctor, lab charges from any lab orders,
        and pharmacy charges from dispensations.
        """
        from apps.pharmacy.models import Dispensation
        from apps.records.models import LabOrder

        from .models import Invoice

        # Consultation fee from doctor
        consultation_fee = appointment.doctor.consultation_fee

        # Sum lab charges (fixed rate per test for simplicity)
        lab_orders = LabOrder.objects.filter(
            medical_record__appointment=appointment,
            status=LabOrder.Status.COMPLETED,
        )
        lab_charges = Decimal("50.00") * lab_orders.count()

        # Sum pharmacy charges from dispensations
        pharmacy_charges = Decimal("0.00")
        if hasattr(appointment, "medical_record"):
            prescriptions = appointment.medical_record.prescriptions.all()
            for rx in prescriptions:
                dispensed = Dispensation.objects.filter(
                    prescription=rx,
                    status=Dispensation.Status.DISPENSED,
                ).aggregate(total=__import__("django").db.models.Sum("total_price"))
                pharmacy_charges += dispensed["total"] or Decimal("0.00")

        invoice = Invoice.objects.create(
            patient=appointment.patient,
            appointment=appointment,
            consultation_fee=consultation_fee,
            lab_charges=lab_charges,
            pharmacy_charges=pharmacy_charges,
            issue_date=timezone.now().date(),
            due_date=timezone.now().date() + timedelta(days=30),
            status=Invoice.Status.ISSUED,
        )

        logger.info(
            f"Created invoice {invoice.invoice_number} for appointment "
            f"{appointment.id}, total: ${invoice.total_amount}"
        )
        return invoice

    @staticmethod
    def create_inpatient_invoice(bed_allocation):
        """
        Generate an invoice for an inpatient stay upon discharge.

        Calculates room charges based on length of stay and daily rate.
        """
        from .models import Invoice

        ward = bed_allocation.bed.ward
        days = bed_allocation.length_of_stay or 1
        room_charges = ward.charge_per_day * days

        invoice = Invoice.objects.create(
            patient=bed_allocation.patient,
            bed_allocation=bed_allocation,
            room_charges=room_charges,
            issue_date=timezone.now().date(),
            due_date=timezone.now().date() + timedelta(days=30),
            status=Invoice.Status.ISSUED,
        )

        logger.info(
            f"Created inpatient invoice {invoice.invoice_number} for "
            f"{bed_allocation.patient}, {days} days, total: ${invoice.total_amount}"
        )
        return invoice

    @staticmethod
    def apply_insurance(invoice, insurance):
        """
        Calculate insurance coverage and update invoice.

        Uses the coverage percentage from the patient's active insurance policy.
        """
        if not insurance.is_valid:
            logger.warning(
                f"Insurance policy {insurance.policy_number} is not valid for "
                f"invoice {invoice.invoice_number}"
            )
            return invoice

        coverage = insurance.coverage_percentage / Decimal("100")
        covered_amount = invoice.total_amount * coverage

        if insurance.max_coverage_amount:
            covered_amount = min(covered_amount, insurance.max_coverage_amount)

        invoice.insurance_covered = covered_amount
        invoice.balance_due = invoice.total_amount - invoice.amount_paid - covered_amount
        invoice.save(update_fields=["insurance_covered", "balance_due", "updated_at"])

        logger.info(
            f"Applied insurance coverage of ${covered_amount} to "
            f"invoice {invoice.invoice_number}"
        )
        return invoice

    @staticmethod
    def mark_overdue_invoices():
        """
        Scan for invoices past due date and mark them as overdue.
        Called by a scheduled task.
        """
        from .models import Invoice

        today = timezone.now().date()
        count = Invoice.objects.filter(
            due_date__lt=today,
            status__in=[Invoice.Status.ISSUED, Invoice.Status.PARTIALLY_PAID],
        ).update(status=Invoice.Status.OVERDUE)

        logger.info(f"Marked {count} invoices as overdue.")
        return count
