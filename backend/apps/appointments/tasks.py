"""
Celery tasks for the appointments app.
"""

import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_appointment_reminders(self):
    """
    Send reminders for tomorrow's appointments.
    Runs daily at 8 AM via Celery Beat.
    """
    from apps.notifications.services import NotificationService

    from .models import Appointment

    tomorrow = timezone.now().date() + timedelta(days=1)
    appointments = Appointment.objects.filter(
        appointment_date=tomorrow,
        status__in=[Appointment.Status.SCHEDULED, Appointment.Status.CONFIRMED],
    ).select_related("patient", "doctor", "doctor__user")

    sent_count = 0
    for appointment in appointments:
        try:
            NotificationService.send_appointment_reminder(appointment)
            sent_count += 1
        except Exception as exc:
            logger.error(
                f"Failed to send reminder for appointment {appointment.id}: {exc}"
            )

    logger.info(f"Sent {sent_count} appointment reminders for {tomorrow}")
    return {"date": str(tomorrow), "reminders_sent": sent_count}


@shared_task(bind=True, max_retries=3)
def mark_no_shows(self):
    """
    Mark appointments as no-show if they were not checked in
    within 30 minutes after the scheduled time.
    """
    from .models import Appointment

    now = timezone.now()
    cutoff = now - timedelta(minutes=30)

    stale_appointments = Appointment.objects.filter(
        appointment_date=now.date(),
        status__in=[Appointment.Status.SCHEDULED, Appointment.Status.CONFIRMED],
        appointment_time__lt=cutoff.time(),
    )

    count = stale_appointments.update(status=Appointment.Status.NO_SHOW)
    logger.info(f"Marked {count} appointments as no-show")
    return {"no_shows_marked": count}


@shared_task(bind=True, max_retries=3)
def send_follow_up_reminders(self):
    """
    Send reminders for follow-up appointments due in 3 days.
    """
    from apps.notifications.services import NotificationService

    from .models import Appointment

    target_date = timezone.now().date() + timedelta(days=3)
    appointments = Appointment.objects.filter(
        follow_up_required=True,
        follow_up_date=target_date,
        status=Appointment.Status.COMPLETED,
    ).select_related("patient", "doctor", "doctor__user")

    sent_count = 0
    for appointment in appointments:
        try:
            NotificationService.send_follow_up_reminder(appointment)
            sent_count += 1
        except Exception as exc:
            logger.error(
                f"Failed to send follow-up reminder for appointment {appointment.id}: {exc}"
            )

    logger.info(f"Sent {sent_count} follow-up reminders for {target_date}")
    return {"date": str(target_date), "follow_up_reminders_sent": sent_count}
