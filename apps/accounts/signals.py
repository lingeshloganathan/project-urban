"""
Signals for the accounts app.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from .models import Professional

User = get_user_model()


@receiver(post_save, sender=User)
def create_professional_profile(sender, instance, created, **kwargs):
    """
    Automatically create a Professional profile when a user
    with role='professional' is created.
    """
    if created and instance.role == 'professional':
        Professional.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def update_professional_on_user_change(sender, instance, **kwargs):
    """
    Handle role changes - create or delete professional profile.
    """
    if instance.role == 'professional':
        Professional.objects.get_or_create(user=instance)
    # Note: We don't delete professional profile on role change
    # to preserve historical data
