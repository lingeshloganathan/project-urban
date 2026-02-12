"""
Signals for the reviews app.
"""
import logging
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Review

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Review)
def update_professional_rating(sender, instance, created, **kwargs):
    """
    Update professional's average rating after a review is created.
    """
    if created:
        instance.professional.update_rating(instance.rating)
        
        # Send notification to professional (gracefully handle broker unavailability)
        try:
            from apps.notifications.tasks import send_review_notification
            send_review_notification.delay(review_id=instance.id)
        except Exception as e:
            logger.warning(f"Could not send review notification (broker unavailable): {e}")
