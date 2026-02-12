"""
Celery tasks for sending notifications via Firebase.
"""
from celery import shared_task
from django.contrib.auth import get_user_model

from apps.accounts.firebase_auth import send_firebase_notification

User = get_user_model()


@shared_task
def send_booking_notification(booking_id, notification_type):
    """
    Send booking-related notification.
    
    Args:
        booking_id: Booking ID
        notification_type: Type of notification
    """
    from apps.bookings.models import Booking
    from .models import Notification, DeviceToken
    
    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
        return f"Booking {booking_id} not found"
    
    # Define notification content based on type
    notification_content = {
        'booking_created': {
            'user': booking.user,
            'title': 'Booking Confirmed',
            'message': f'Your booking for {booking.service.name} has been created. We are finding a professional for you.',
        },
        'booking_accepted': {
            'user': booking.user,
            'title': 'Professional Assigned',
            'message': f'A professional has accepted your booking for {booking.service.name}.',
        },
        'booking_completed': {
            'user': booking.user,
            'title': 'Service Completed',
            'message': f'Your {booking.service.name} service has been completed. Please leave a review!',
        },
        'booking_cancelled': {
            'user': booking.user,
            'title': 'Booking Cancelled',
            'message': f'Your booking for {booking.service.name} has been cancelled.',
        },
        'booking_reminder': {
            'user': booking.user,
            'title': 'Booking Reminder',
            'message': f'Reminder: Your {booking.service.name} is scheduled for today.',
        },
        'new_job_request': {
            'user': booking.professional.user if booking.professional else None,
            'title': 'New Job Request',
            'message': f'You have a new job request for {booking.service.name}.',
        },
    }
    
    content = notification_content.get(notification_type)
    if not content or not content['user']:
        return f"Unknown notification type or no user: {notification_type}"
    
    user = content['user']
    
    # Create notification record
    notification = Notification.objects.create(
        user=user,
        notification_type=notification_type,
        title=content['title'],
        message=content['message'],
        data={'booking_id': booking.booking_id}
    )
    
    # Send push notification
    tokens = DeviceToken.objects.filter(
        user=user,
        is_active=True
    ).values_list('token', flat=True)
    
    if tokens:
        result = send_firebase_notification(
            tokens=list(tokens),
            title=content['title'],
            body=content['message'],
            data={'booking_id': str(booking.booking_id), 'type': notification_type}
        )
        
        if result:
            notification.push_sent = True
            notification.save(update_fields=['push_sent'])
    
    return f"Notification sent for booking {booking.booking_id}"


@shared_task
def send_payment_notification(payment_id, notification_type):
    """
    Send payment-related notification.
    """
    from apps.payments.models import Payment
    from .models import Notification, DeviceToken
    
    try:
        payment = Payment.objects.get(id=payment_id)
    except Payment.DoesNotExist:
        return f"Payment {payment_id} not found"
    
    user = payment.booking.user
    
    notification_content = {
        'payment_success': {
            'title': 'Payment Successful',
            'message': f'Your payment of ₹{payment.amount} for {payment.booking.service.name} was successful.',
        },
        'payment_failed': {
            'title': 'Payment Failed',
            'message': f'Your payment for {payment.booking.service.name} failed. Please try again.',
        },
        'refund_processed': {
            'title': 'Refund Processed',
            'message': f'A refund of ₹{payment.amount} has been initiated for your booking.',
        },
    }
    
    content = notification_content.get(notification_type)
    if not content:
        return f"Unknown notification type: {notification_type}"
    
    # Create notification
    notification = Notification.objects.create(
        user=user,
        notification_type=notification_type,
        title=content['title'],
        message=content['message'],
        data={'payment_id': payment.order_id}
    )
    
    # Send push
    tokens = DeviceToken.objects.filter(
        user=user,
        is_active=True
    ).values_list('token', flat=True)
    
    if tokens:
        send_firebase_notification(
            tokens=list(tokens),
            title=content['title'],
            body=content['message'],
            data={'payment_id': payment.order_id, 'type': notification_type}
        )
        notification.push_sent = True
        notification.save(update_fields=['push_sent'])
    
    return f"Payment notification sent: {notification_type}"


@shared_task
def send_review_notification(review_id):
    """
    Send notification when professional receives a review.
    """
    from apps.reviews.models import Review
    from .models import Notification, DeviceToken
    
    try:
        review = Review.objects.get(id=review_id)
    except Review.DoesNotExist:
        return f"Review {review_id} not found"
    
    user = review.professional.user
    
    notification = Notification.objects.create(
        user=user,
        notification_type='new_review',
        title='New Review Received',
        message=f'You received a {review.rating}-star review!',
        data={'review_id': review.id, 'rating': review.rating}
    )
    
    tokens = DeviceToken.objects.filter(
        user=user,
        is_active=True
    ).values_list('token', flat=True)
    
    if tokens:
        send_firebase_notification(
            tokens=list(tokens),
            title=notification.title,
            body=notification.message,
            data={'review_id': str(review.id), 'type': 'new_review'}
        )
        notification.push_sent = True
        notification.save(update_fields=['push_sent'])
    
    return f"Review notification sent to professional"


@shared_task
def send_bulk_notification(user_ids, title, message, notification_type='system', data=None):
    """
    Send notification to multiple users.
    """
    from .models import Notification, DeviceToken
    
    users = User.objects.filter(id__in=user_ids)
    
    for user in users:
        notification = Notification.objects.create(
            user=user,
            notification_type=notification_type,
            title=title,
            message=message,
            data=data or {}
        )
        
        tokens = DeviceToken.objects.filter(
            user=user,
            is_active=True
        ).values_list('token', flat=True)
        
        if tokens:
            send_firebase_notification(
                tokens=list(tokens),
                title=title,
                body=message,
                data=data or {}
            )
            notification.push_sent = True
            notification.save(update_fields=['push_sent'])
    
    return f"Bulk notification sent to {len(user_ids)} users"
