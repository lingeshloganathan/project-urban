"""
Celery tasks for the bookings app.
"""
from celery import shared_task
from django.utils import timezone

from .models import Booking, BookingAssignment


@shared_task
def auto_cancel_expired_bookings():
    """
    Automatically cancel bookings that have no professional assigned
    within a certain time after scheduled time.
    """
    # Find bookings still searching 30 minutes after scheduled time
    cutoff_time = timezone.now() - timezone.timedelta(minutes=30)
    
    expired_bookings = Booking.objects.filter(
        status='searching',
        scheduled_at__lt=cutoff_time
    )
    
    for booking in expired_bookings:
        booking.status = 'cancelled'
        booking.cancelled_at = timezone.now()
        booking.cancelled_by = 'system'
        booking.cancellation_reason = 'No professional available'
        booking.save(update_fields=[
            'status', 'cancelled_at', 'cancelled_by', 'cancellation_reason'
        ])
        
        # Expire all pending assignments
        BookingAssignment.objects.filter(
            booking=booking,
            status='pending'
        ).update(status='expired')
    
    return f"Cancelled {expired_bookings.count()} expired bookings"


@shared_task
def expire_old_assignments():
    """
    Expire booking assignments that have passed their expiry time.
    """
    expired = BookingAssignment.objects.filter(
        status='pending',
        expires_at__lt=timezone.now()
    ).update(status='expired')
    
    return f"Expired {expired} assignments"


@shared_task
def send_booking_reminder(booking_id):
    """
    Send reminder notification for upcoming booking.
    """
    try:
        booking = Booking.objects.get(id=booking_id)
        
        if booking.status in ['accepted']:
            # Send reminder notification
            from apps.notifications.tasks import send_booking_notification
            send_booking_notification.delay(
                booking_id=booking_id,
                notification_type='booking_reminder'
            )
            return f"Sent reminder for booking {booking.booking_id}"
        
        return f"Booking {booking.booking_id} not in remindable status"
    
    except Booking.DoesNotExist:
        return f"Booking {booking_id} not found"
