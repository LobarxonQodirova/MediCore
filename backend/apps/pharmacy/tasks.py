"""
Celery tasks for the pharmacy app.
"""

import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def check_low_stock(self):
    """
    Check for medicines below their reorder level and send alerts.
    Runs every 6 hours via Celery Beat.
    """
    from apps.notifications.services import NotificationService

    from .models import Medicine

    medicines = Medicine.objects.filter(is_active=True)
    low_stock_items = []

    for medicine in medicines:
        if medicine.is_low_stock:
            low_stock_items.append({
                "name": medicine.name,
                "current_stock": medicine.current_stock,
                "reorder_level": medicine.reorder_level,
            })

    if low_stock_items:
        try:
            NotificationService.send_low_stock_alert(low_stock_items)
        except Exception as exc:
            logger.error(f"Failed to send low stock alert: {exc}")
            raise self.retry(exc=exc, countdown=300)

    logger.info(f"Low stock check completed. {len(low_stock_items)} items below reorder level.")
    return {"low_stock_count": len(low_stock_items), "items": low_stock_items}


@shared_task(bind=True, max_retries=3)
def check_expiring_stock(self):
    """
    Check for medicine batches expiring within 90 days.
    """
    from apps.notifications.services import NotificationService

    from .models import MedicineStock

    threshold = timezone.now().date() + timedelta(days=90)
    expiring = MedicineStock.objects.filter(
        is_expired=False,
        expiry_date__lte=threshold,
        quantity_available__gt=0,
    ).select_related("medicine")

    expiring_items = [
        {
            "medicine": stock.medicine.name,
            "batch": stock.batch_number,
            "expiry_date": str(stock.expiry_date),
            "quantity": stock.quantity_available,
        }
        for stock in expiring
    ]

    if expiring_items:
        try:
            NotificationService.send_expiring_stock_alert(expiring_items)
        except Exception as exc:
            logger.error(f"Failed to send expiring stock alert: {exc}")

    logger.info(f"Expiring stock check completed. {len(expiring_items)} batches expiring soon.")
    return {"expiring_count": len(expiring_items)}


@shared_task
def mark_expired_stock():
    """Mark stock batches that have passed their expiry date."""
    from .models import MedicineStock

    today = timezone.now().date()
    expired = MedicineStock.objects.filter(
        is_expired=False,
        expiry_date__lte=today,
    ).update(is_expired=True)

    logger.info(f"Marked {expired} stock batches as expired.")
    return {"expired_count": expired}
