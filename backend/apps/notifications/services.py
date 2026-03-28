"""
Notification services for MediCore HMS.

Central service for creating and sending notifications across the system.
"""

import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone

from .models import Notification

User = get_user_model()
logger = logging.getLogger(__name__)


class NotificationService:
    """Centralized notification service used by other apps."""

    @staticmethod
    def create_notification(
        recipient,
        notification_type,
        title,
        message,
        channel=Notification.Channel.IN_APP,
        priority=Notification.Priority.NORMAL,
        data=None,
    ):
        """
        Create a notification record and optionally send an email.

        Args:
            recipient: User instance receiving the notification.
            notification_type: One of Notification.NotificationType choices.
            title: Short notification title.
            message: Full notification message body.
            channel: Delivery channel (IN_APP, EMAIL, BOTH).
            priority: Notification priority level.
            data: Optional dict with additional context data.

        Returns:
            The created Notification instance.
        """
        notification = Notification.objects.create(
            recipient=recipient,
            notification_type=notification_type,
            channel=channel,
            priority=priority,
            title=title,
            message=message,
            data=data or {},
            is_sent=True,
            sent_at=timezone.now(),
        )

        # Send email if channel requires it
        if channel in (Notification.Channel.EMAIL, Notification.Channel.BOTH):
            NotificationService._send_email(notification)

        logger.info(
            f"Notification created: {notification_type} for {recipient.email}"
        )
        return notification

    @staticmethod
    def _send_email(notification):
        """Send an email for a notification."""
        try:
            send_mail(
                subject=notification.title,
                message=notification.message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[notification.recipient.email],
                fail_silently=False,
            )
            notification.is_email_sent = True
            notification.save(update_fields=["is_email_sent"])
            logger.info(f"Email sent for notification {notification.id}")
        except Exception as exc:
            logger.error(
                f"Failed to send email for notification {notification.id}: {exc}"
            )

    @staticmethod
    def send_appointment_reminder(appointment):
        """Send reminder for an upcoming appointment."""
        patient_user = appointment.patient.user
        if not patient_user:
            logger.warning(
                f"Patient {appointment.patient.mrn} has no linked user account."
            )
            return None

        message = (
            f"Dear {appointment.patient.full_name},\n\n"
            f"This is a reminder for your appointment tomorrow:\n"
            f"  Doctor: {appointment.doctor.full_name}\n"
            f"  Date: {appointment.appointment_date}\n"
            f"  Time: {appointment.appointment_time.strftime('%I:%M %p')}\n"
            f"  Reason: {appointment.reason}\n\n"
            f"Please arrive 15 minutes early for registration.\n\n"
            f"Best regards,\nMediCore Hospital"
        )

        return NotificationService.create_notification(
            recipient=patient_user,
            notification_type=Notification.NotificationType.APPOINTMENT_REMINDER,
            title="Appointment Reminder - Tomorrow",
            message=message,
            channel=Notification.Channel.BOTH,
            data={
                "appointment_id": str(appointment.id),
                "doctor": appointment.doctor.full_name,
                "date": str(appointment.appointment_date),
                "time": appointment.appointment_time.strftime("%H:%M"),
            },
        )

    @staticmethod
    def send_follow_up_reminder(appointment):
        """Send a follow-up appointment reminder."""
        patient_user = appointment.patient.user
        if not patient_user:
            return None

        message = (
            f"Dear {appointment.patient.full_name},\n\n"
            f"Your follow-up appointment with {appointment.doctor.full_name} "
            f"is scheduled for {appointment.follow_up_date}.\n\n"
            f"Please contact our reception to confirm your slot.\n\n"
            f"Best regards,\nMediCore Hospital"
        )

        return NotificationService.create_notification(
            recipient=patient_user,
            notification_type=Notification.NotificationType.FOLLOW_UP_REMINDER,
            title="Follow-up Appointment Reminder",
            message=message,
            channel=Notification.Channel.BOTH,
            data={
                "appointment_id": str(appointment.id),
                "follow_up_date": str(appointment.follow_up_date),
            },
        )

    @staticmethod
    def send_lab_result_notification(lab_result):
        """Notify the ordering doctor when a lab result is ready."""
        doctor_user = lab_result.lab_order.ordered_by
        if not doctor_user:
            return None

        message = (
            f"Lab results are now available:\n"
            f"  Test: {lab_result.lab_order.test_name}\n"
            f"  Patient: {lab_result.lab_order.patient.full_name}\n"
            f"  Result Status: {lab_result.get_result_status_display()}\n"
        )

        return NotificationService.create_notification(
            recipient=doctor_user,
            notification_type=Notification.NotificationType.LAB_RESULT_READY,
            title=f"Lab Result Ready: {lab_result.lab_order.test_name}",
            message=message,
            channel=Notification.Channel.IN_APP,
            priority=(
                Notification.Priority.HIGH
                if lab_result.result_status == "CRITICAL"
                else Notification.Priority.NORMAL
            ),
            data={
                "lab_order_id": str(lab_result.lab_order.id),
                "result_status": lab_result.result_status,
            },
        )

    @staticmethod
    def send_low_stock_alert(low_stock_items):
        """
        Notify pharmacy staff about low-stock medicines.

        Args:
            low_stock_items: List of dicts with name, current_stock, reorder_level.
        """
        pharmacists = User.objects.filter(
            role=User.Role.PHARMACIST, is_active=True,
        )
        items_text = "\n".join(
            f"  - {item['name']}: {item['current_stock']} (reorder at {item['reorder_level']})"
            for item in low_stock_items
        )
        message = (
            f"The following medicines are below their reorder level:\n\n"
            f"{items_text}\n\n"
            f"Please arrange restocking as soon as possible."
        )

        for pharmacist in pharmacists:
            NotificationService.create_notification(
                recipient=pharmacist,
                notification_type=Notification.NotificationType.LOW_STOCK_ALERT,
                title=f"Low Stock Alert: {len(low_stock_items)} items",
                message=message,
                channel=Notification.Channel.BOTH,
                priority=Notification.Priority.HIGH,
                data={"items": low_stock_items},
            )

    @staticmethod
    def send_expiring_stock_alert(expiring_items):
        """Notify pharmacy staff about stock batches expiring soon."""
        pharmacists = User.objects.filter(
            role=User.Role.PHARMACIST, is_active=True,
        )
        items_text = "\n".join(
            f"  - {item['medicine']} (Batch {item['batch']}): expires {item['expiry_date']}, qty {item['quantity']}"
            for item in expiring_items
        )
        message = (
            f"The following stock batches are expiring within 90 days:\n\n"
            f"{items_text}\n\n"
            f"Please review and take necessary action."
        )

        for pharmacist in pharmacists:
            NotificationService.create_notification(
                recipient=pharmacist,
                notification_type=Notification.NotificationType.EXPIRING_STOCK,
                title=f"Expiring Stock Alert: {len(expiring_items)} batches",
                message=message,
                channel=Notification.Channel.IN_APP,
                priority=Notification.Priority.NORMAL,
                data={"items": expiring_items},
            )

    @staticmethod
    def send_payment_confirmation(payment):
        """Notify patient when a payment is successfully processed."""
        patient_user = payment.invoice.patient.user
        if not patient_user:
            return None

        message = (
            f"Dear {payment.invoice.patient.full_name},\n\n"
            f"We have received your payment:\n"
            f"  Invoice: {payment.invoice.invoice_number}\n"
            f"  Amount: ${payment.amount}\n"
            f"  Payment Method: {payment.get_payment_method_display()}\n"
            f"  Reference: {payment.payment_number}\n\n"
            f"Remaining balance: ${payment.invoice.balance_due}\n\n"
            f"Thank you,\nMediCore Hospital"
        )

        return NotificationService.create_notification(
            recipient=patient_user,
            notification_type=Notification.NotificationType.PAYMENT_RECEIVED,
            title=f"Payment Received - {payment.payment_number}",
            message=message,
            channel=Notification.Channel.BOTH,
            data={
                "payment_id": str(payment.id),
                "invoice_number": payment.invoice.invoice_number,
                "amount": str(payment.amount),
            },
        )
