"""
Billing models: Invoice, Payment, InsuranceClaim.
"""

import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models


class Invoice(models.Model):
    """Patient invoices for services rendered."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ISSUED = "ISSUED", "Issued"
        PARTIALLY_PAID = "PARTIALLY_PAID", "Partially Paid"
        PAID = "PAID", "Paid"
        OVERDUE = "OVERDUE", "Overdue"
        CANCELLED = "CANCELLED", "Cancelled"
        VOID = "VOID", "Void"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice_number = models.CharField(
        "Invoice Number", max_length=20, unique=True, db_index=True,
    )
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="invoices",
    )
    appointment = models.ForeignKey(
        "appointments.Appointment", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="invoices",
    )
    bed_allocation = models.ForeignKey(
        "departments.BedAllocation", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="invoices",
    )
    status = models.CharField(
        "Status", max_length=20, choices=Status.choices, default=Status.DRAFT,
    )
    issue_date = models.DateField("Issue Date", null=True, blank=True)
    due_date = models.DateField("Due Date", null=True, blank=True)

    # Line item totals
    consultation_fee = models.DecimalField(
        "Consultation Fee", max_digits=10, decimal_places=2, default=0,
    )
    lab_charges = models.DecimalField(
        "Lab Charges", max_digits=10, decimal_places=2, default=0,
    )
    pharmacy_charges = models.DecimalField(
        "Pharmacy Charges", max_digits=10, decimal_places=2, default=0,
    )
    room_charges = models.DecimalField(
        "Room/Bed Charges", max_digits=10, decimal_places=2, default=0,
    )
    procedure_charges = models.DecimalField(
        "Procedure Charges", max_digits=10, decimal_places=2, default=0,
    )
    miscellaneous_charges = models.DecimalField(
        "Miscellaneous Charges", max_digits=10, decimal_places=2, default=0,
    )

    subtotal = models.DecimalField(
        "Subtotal", max_digits=12, decimal_places=2, default=0,
    )
    tax_rate = models.DecimalField(
        "Tax Rate (%)", max_digits=5, decimal_places=2, default=0,
    )
    tax_amount = models.DecimalField(
        "Tax Amount", max_digits=10, decimal_places=2, default=0,
    )
    discount_percentage = models.DecimalField(
        "Discount (%)", max_digits=5, decimal_places=2, default=0,
    )
    discount_amount = models.DecimalField(
        "Discount Amount", max_digits=10, decimal_places=2, default=0,
    )
    total_amount = models.DecimalField(
        "Total Amount", max_digits=12, decimal_places=2, default=0,
    )
    amount_paid = models.DecimalField(
        "Amount Paid", max_digits=12, decimal_places=2, default=0,
    )
    balance_due = models.DecimalField(
        "Balance Due", max_digits=12, decimal_places=2, default=0,
    )
    insurance_covered = models.DecimalField(
        "Insurance Covered Amount", max_digits=12, decimal_places=2, default=0,
    )

    notes = models.TextField("Notes", blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="created_invoices",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Invoice"
        verbose_name_plural = "Invoices"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.patient} (${self.total_amount})"

    def calculate_totals(self):
        """Recalculate all totals based on line items."""
        self.subtotal = (
            self.consultation_fee + self.lab_charges + self.pharmacy_charges
            + self.room_charges + self.procedure_charges + self.miscellaneous_charges
        )
        self.tax_amount = self.subtotal * (self.tax_rate / Decimal("100"))
        self.discount_amount = self.subtotal * (self.discount_percentage / Decimal("100"))
        self.total_amount = self.subtotal + self.tax_amount - self.discount_amount
        self.balance_due = self.total_amount - self.amount_paid - self.insurance_covered

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            last = Invoice.objects.order_by("-created_at").first()
            if last and last.invoice_number.startswith("INV"):
                try:
                    num = int(last.invoice_number[3:])
                    self.invoice_number = f"INV{num + 1:07d}"
                except ValueError:
                    self.invoice_number = "INV0000001"
            else:
                self.invoice_number = "INV0000001"
        self.calculate_totals()
        super().save(*args, **kwargs)


class Payment(models.Model):
    """Payment transactions against invoices."""

    class PaymentMethod(models.TextChoices):
        CASH = "CASH", "Cash"
        CARD = "CARD", "Credit/Debit Card"
        BANK_TRANSFER = "BANK_TRANSFER", "Bank Transfer"
        INSURANCE = "INSURANCE", "Insurance"
        CHECK = "CHECK", "Check"
        ONLINE = "ONLINE", "Online Payment"
        OTHER = "OTHER", "Other"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        COMPLETED = "COMPLETED", "Completed"
        FAILED = "FAILED", "Failed"
        REFUNDED = "REFUNDED", "Refunded"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name="payments",
    )
    payment_number = models.CharField(
        "Payment Reference", max_length=30, unique=True,
    )
    amount = models.DecimalField("Amount", max_digits=12, decimal_places=2)
    payment_method = models.CharField(
        "Payment Method", max_length=20,
        choices=PaymentMethod.choices, default=PaymentMethod.CASH,
    )
    status = models.CharField(
        "Status", max_length=20,
        choices=Status.choices, default=Status.PENDING,
    )
    transaction_id = models.CharField(
        "Transaction ID", max_length=100, blank=True,
    )
    payment_date = models.DateTimeField("Payment Date")
    notes = models.TextField("Notes", blank=True)
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="processed_payments",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Payment"
        verbose_name_plural = "Payments"
        ordering = ["-payment_date"]

    def __str__(self):
        return f"Payment {self.payment_number} - ${self.amount} ({self.get_status_display()})"

    def save(self, *args, **kwargs):
        if not self.payment_number:
            last = Payment.objects.order_by("-created_at").first()
            if last and last.payment_number.startswith("PAY"):
                try:
                    num = int(last.payment_number[3:])
                    self.payment_number = f"PAY{num + 1:07d}"
                except ValueError:
                    self.payment_number = "PAY0000001"
            else:
                self.payment_number = "PAY0000001"
        super().save(*args, **kwargs)

        # Update invoice paid amount
        if self.status == self.Status.COMPLETED:
            from django.db.models import Sum

            invoice = self.invoice
            total_paid = invoice.payments.filter(
                status=self.Status.COMPLETED,
            ).aggregate(total=Sum("amount"))["total"] or 0
            invoice.amount_paid = total_paid
            invoice.balance_due = invoice.total_amount - total_paid - invoice.insurance_covered
            if invoice.balance_due <= 0:
                invoice.status = Invoice.Status.PAID
            else:
                invoice.status = Invoice.Status.PARTIALLY_PAID
            invoice.save(update_fields=["amount_paid", "balance_due", "status", "updated_at"])


class InsuranceClaim(models.Model):
    """Insurance claims submitted for patient invoices."""

    class Status(models.TextChoices):
        DRAFTED = "DRAFTED", "Drafted"
        SUBMITTED = "SUBMITTED", "Submitted"
        UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
        APPROVED = "APPROVED", "Approved"
        PARTIALLY_APPROVED = "PARTIALLY_APPROVED", "Partially Approved"
        DENIED = "DENIED", "Denied"
        APPEALED = "APPEALED", "Appealed"
        SETTLED = "SETTLED", "Settled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claim_number = models.CharField(
        "Claim Number", max_length=30, unique=True,
    )
    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name="insurance_claims",
    )
    insurance = models.ForeignKey(
        "patients.Insurance", on_delete=models.CASCADE,
        related_name="claims",
    )
    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE,
        related_name="insurance_claims",
    )
    claimed_amount = models.DecimalField(
        "Claimed Amount", max_digits=12, decimal_places=2,
    )
    approved_amount = models.DecimalField(
        "Approved Amount", max_digits=12, decimal_places=2,
        null=True, blank=True,
    )
    status = models.CharField(
        "Status", max_length=20,
        choices=Status.choices, default=Status.DRAFTED,
    )
    submitted_date = models.DateField("Submitted Date", null=True, blank=True)
    response_date = models.DateField("Response Date", null=True, blank=True)
    denial_reason = models.TextField("Denial Reason", blank=True)
    notes = models.TextField("Notes", blank=True)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name="submitted_claims",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Insurance Claim"
        verbose_name_plural = "Insurance Claims"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Claim {self.claim_number} - ${self.claimed_amount} ({self.get_status_display()})"

    def save(self, *args, **kwargs):
        if not self.claim_number:
            last = InsuranceClaim.objects.order_by("-created_at").first()
            if last and last.claim_number.startswith("CLM"):
                try:
                    num = int(last.claim_number[3:])
                    self.claim_number = f"CLM{num + 1:07d}"
                except ValueError:
                    self.claim_number = "CLM0000001"
            else:
                self.claim_number = "CLM0000001"
        super().save(*args, **kwargs)
