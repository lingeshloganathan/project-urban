"""
Booking models for the Urban Company Backend.
"""
import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone

from apps.core.utils import generate_booking_id


class Booking(models.Model):
    """
    Booking model for service appointments.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('searching', 'Searching Professional'),
        ('accepted', 'Accepted'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    CANCELLATION_BY_CHOICES = [
        ('user', 'User'),
        ('professional', 'Professional'),
        ('system', 'System'),
    ]

    # Unique booking ID
    booking_id = models.CharField(max_length=30, unique=True, editable=False)
    
    # Participants
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    professional = models.ForeignKey(
        'accounts.Professional',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='jobs'
    )
    
    # Service
    service = models.ForeignKey(
        'services.Service',
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # Scheduling
    scheduled_at = models.DateTimeField()
    estimated_duration_minutes = models.PositiveIntegerField()
    
    # Location
    address = models.TextField()
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    
    # Pricing
    service_price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_amount = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )
    total_amount = models.DecimalField(max_digits=8, decimal_places=2)
    
    # Notes
    notes = models.TextField(blank=True)
    
    # Cancellation
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancelled_by = models.CharField(
        max_length=20,
        choices=CANCELLATION_BY_CHOICES,
        blank=True
    )
    cancellation_reason = models.TextField(blank=True)
    
    # Completion
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # OTP for verification
    completion_otp = models.CharField(max_length=6, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Booking'
        verbose_name_plural = 'Bookings'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.booking_id} - {self.service.name}'

    def save(self, *args, **kwargs):
        if not self.booking_id:
            self.booking_id = generate_booking_id()
        
        if not self.estimated_duration_minutes:
            self.estimated_duration_minutes = self.service.duration_minutes
        
        super().save(*args, **kwargs)

    @property
    def is_cancellable(self):
        """Check if booking can be cancelled."""
        return self.status in ['pending', 'searching', 'accepted']

    @property
    def is_completable(self):
        """Check if booking can be marked as completed."""
        return self.status == 'in_progress'

    def can_transition_to(self, new_status):
        """Check if status transition is valid."""
        valid_transitions = {
            'pending': ['searching', 'cancelled'],
            'searching': ['accepted', 'cancelled'],
            'accepted': ['in_progress', 'cancelled'],
            'in_progress': ['completed', 'cancelled'],
            'completed': [],
            'cancelled': [],
        }
        return new_status in valid_transitions.get(self.status, [])


class BookingAssignment(models.Model):
    """
    Track booking assignment requests to professionals.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
    ]

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='assignments'
    )
    professional = models.ForeignKey(
        'accounts.Professional',
        on_delete=models.CASCADE,
        related_name='booking_requests'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    distance_km = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True
    )
    
    # Timestamps
    sent_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField()

    class Meta:
        verbose_name = 'Booking Assignment'
        verbose_name_plural = 'Booking Assignments'
        ordering = ['sent_at']
        unique_together = ['booking', 'professional']

    def __str__(self):
        return f'{self.booking.booking_id} -> {self.professional}'

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at and self.status == 'pending'
