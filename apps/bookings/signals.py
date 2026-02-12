"""
Signals for the bookings app.
"""
import logging
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Booking

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Booking)
def booking_status_changed(sender, instance, created, **kwargs):
    """
    Handle booking status changes for notifications.
    """
    # Import here to avoid circular imports
    from apps.notifications.tasks import send_booking_notification
    
    def safe_send_notification(booking_id, notification_type):
        """Safely send notification, ignore if broker unavailable."""
        try:
            send_booking_notification.delay(
                booking_id=booking_id,
                notification_type=notification_type
            )
        except Exception as e:
            logger.warning(f"Could not send notification (broker unavailable): {e}")
    
    if created:
        # New booking created
        safe_send_notification(instance.id, 'booking_created')
    else:
        # Check if status changed
        if instance.status == 'accepted':
            safe_send_notification(instance.id, 'booking_accepted')
        elif instance.status == 'completed':
            safe_send_notification(instance.id, 'booking_completed')
        elif instance.status == 'cancelled':
            safe_send_notification(instance.id, 'booking_cancelled')
