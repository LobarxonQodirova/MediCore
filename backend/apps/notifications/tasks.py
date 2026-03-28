"""
Celery tasks for the notifications app.
"""

import logging

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def process_pending_notifications(self):
    """
    Process and send pending email notifications.
    Runs every 5 minutes via Celery Beat.
    """
    from .models import Notification

    pending = Notification.objects.filter(
        is_sent=True,
        is_email_sent=False,
        channel__in=[Notification.Channel.EMAIL, Notification.Channel.BOTH],
    ).select_related("recipient")[:50]  # Process 50 at a time

    sent_count = 0
    for notification in pending:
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
            sent_count += 1
        except Exception as exc:
            logger.error(
                f"Failed to send email for notification {notification.id}: {exc}"
            )

    logger.info(f"Processed {sent_count} pending email notifications.")
    return {"emails_sent": sent_count, "pending_processed": len(pending)}


@shared_task
def cleanup_old_notifications():
    """
    Delete read notifications older than 90 days.
    Keeps unread and recent notifications.
    """
    from datetime import timedelta

    from .models import Notification

    cutoff = timezone.now() - timedelta(days=90)
    deleted, _ = Notification.objects.filter(
        is_read=True,
        created_at__lt=cutoff,
    ).delete()

    logger.info(f"Cleaned up {deleted} old read notifications.")
    return {"deleted_count": deleted}


@shared_task
def send_bulk_notification(user_ids, title, message, notification_type="SYSTEM"):
    """
    Send a notification to multiple users at once.

    Args:
        user_ids: List of user UUIDs to notify.
        title: Notification title.
        message: Notification body.
        notification_type: Type of notification.
    """
    from django.contrib.auth import get_user_model

    from .models import Notification

    User = get_user_model()
    users = User.objects.filter(id__in=user_ids, is_active=True)

    notifications = [
        Notification(
            recipient=user,
            notification_type=notification_type,
            title=title,
            message=message,
            is_sent=True,
            sent_at=timezone.now(),
        )
        for user in users
    ]

    created = Notification.objects.bulk_create(notifications)
    logger.info(f"Sent bulk notification to {len(created)} users: {title}")
    return {"notifications_created": len(created)}
