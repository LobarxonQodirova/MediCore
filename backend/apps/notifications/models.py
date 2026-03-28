"""
Notification models for MediCore HMS.
"""

import uuid

from django.conf import settings
from django.db import models


class Notification(models.Model):
    """In-app and email notifications for users."""

    class NotificationType(models.TextChoices):
        APPOINTMENT_REMINDER = "APPOINTMENT_REMINDER", "Appointment Reminder"
        APPOINTMENT_CONFIRMED = "APPOINTMENT_CONFIRMED", "Appointment Confirmed"
        APPOINTMENT_CANCELLED = "APPOINTMENT_CANCELLED", "Appointment Cancelled"
        LAB_RESULT_READY = "LAB_RESULT_READY", "Lab Result Ready"
        PRESCRIPTION_READY = "PRESCRIPTION_READY", "Prescription Ready"
        PAYMENT_DUE = "PAYMENT_DUE", "Payment Due"
        PAYMENT_RECEIVED = "PAYMENT_RECEIVED", "Payment Received"
        LOW_STOCK_ALERT = "LOW_STOCK_ALERT", "Low Stock Alert"
        EXPIRING_STOCK = "EXPIRING_STOCK", "Expiring Stock Alert"
        DISCHARGE_SUMMARY = "DISCHARGE_SUMMARY", "Discharge Summary"
        FOLLOW_UP_REMINDER = "FOLLOW_UP_REMINDER", "Follow-up Reminder"
        SYSTEM = "SYSTEM", "System Notification"

    class Channel(models.TextChoices):
        IN_APP = "IN_APP", "In-App"
        EMAIL = "EMAIL", "Email"
        SMS = "SMS", "SMS"
        BOTH = "BOTH", "In-App + Email"

    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        NORMAL = "NORMAL", "Normal"
        HIGH = "HIGH", "High"
        URGENT = "URGENT", "Urgent"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="notifications",
    )
    notification_type = models.CharField(
        "Type", max_length=30,
        choices=NotificationType.choices, default=NotificationType.SYSTEM,
    )
    channel = models.CharField(
        "Channel", max_length=10,
        choices=Channel.choices, default=Channel.IN_APP,
    )
    priority = models.CharField(
        "Priority", max_length=10,
        choices=Priority.choices, default=Priority.NORMAL,
    )
    title = models.CharField("Title", max_length=300)
    message = models.TextField("Message")
    data = models.JSONField("Additional Data", default=dict, blank=True)
    is_read = models.BooleanField("Read", default=False)
    read_at = models.DateTimeField("Read At", null=True, blank=True)
    is_sent = models.BooleanField("Sent", default=False)
    sent_at = models.DateTimeField("Sent At", null=True, blank=True)
    is_email_sent = models.BooleanField("Email Sent", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "-created_at"]),
            models.Index(fields=["recipient", "is_read"]),
        ]

    def __str__(self):
        return f"{self.title} -> {self.recipient.get_full_name()}"

    def mark_as_read(self):
        from django.utils import timezone

        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=["is_read", "read_at"])
