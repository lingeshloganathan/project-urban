"""
Notification models for the Urban Company Backend.
"""
import uuid
from django.db import models
from django.conf import settings


class Notification(models.Model):
    """
    Notification model for storing all notifications.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    TYPE_CHOICES = [
        # Booking notifications
        ('booking_created', 'Booking Created'),
        ('booking_accepted', 'Booking Accepted'),
        ('booking_started', 'Booking Started'),
        ('booking_completed', 'Booking Completed'),
        ('booking_cancelled', 'Booking Cancelled'),
        ('booking_reminder', 'Booking Reminder'),
        
        # Professional notifications
        ('new_job_request', 'New Job Request'),
        ('job_expired', 'Job Request Expired'),
        
        # Payment notifications
        ('payment_success', 'Payment Successful'),
        ('payment_failed', 'Payment Failed'),
        ('refund_processed', 'Refund Processed'),
        
        # Review notifications
        ('new_review', 'New Review Received'),
        
        # System notifications
        ('system', 'System Notification'),
        ('promotional', 'Promotional'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    
    notification_type = models.CharField(
        max_length=50,
        choices=TYPE_CHOICES
    )
    
    title = models.CharField(max_length=255)
    message = models.TextField()
    
    # Related objects (optional)
    data = models.JSONField(default=dict, blank=True)
    
    # Status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Delivery status
    push_sent = models.BooleanField(default=False)
    email_sent = models.BooleanField(default=False)
    sms_sent = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} - {self.title}'


class DeviceToken(models.Model):
    """
    FCM device tokens for push notifications.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    PLATFORM_CHOICES = [
        ('android', 'Android'),
        ('ios', 'iOS'),
        ('web', 'Web'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='device_tokens'
    )
    
    token = models.CharField(max_length=500, unique=True)
    platform = models.CharField(max_length=10, choices=PLATFORM_CHOICES)
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Device Token'
        verbose_name_plural = 'Device Tokens'

    def __str__(self):
        return f'{self.user} - {self.platform}'


class NotificationPreference(models.Model):
    """
    User preferences for notifications.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notification_preferences'
    )
    
    # Push notifications
    push_enabled = models.BooleanField(default=True)
    push_booking_updates = models.BooleanField(default=True)
    push_promotions = models.BooleanField(default=True)
    
    # Email notifications
    email_enabled = models.BooleanField(default=True)
    email_booking_updates = models.BooleanField(default=True)
    email_promotions = models.BooleanField(default=False)
    
    # SMS notifications
    sms_enabled = models.BooleanField(default=True)
    sms_booking_updates = models.BooleanField(default=True)
    
    # Timestamps
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Notification Preference'
        verbose_name_plural = 'Notification Preferences'

    def __str__(self):
        return f'Preferences for {self.user}'
