"""
Webhook handlers for payment gateway callbacks.
"""
import json
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone

from .models import Payment, Refund
from .razorpay_client import verify_webhook_signature


@csrf_exempt
@require_POST
def razorpay_webhook(request):
    """
    Handle Razorpay webhook events.
    
    Events handled:
    - payment.captured
    - payment.failed
    - refund.created
    - refund.processed
    - refund.failed
    """
    # Get signature from headers
    signature = request.headers.get('X-Razorpay-Signature', '')
    
    # Verify signature
    if not verify_webhook_signature(request.body, signature):
        return HttpResponse('Invalid signature', status=400)
    
    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return HttpResponse('Invalid JSON', status=400)
    
    event = payload.get('event')
    payment_entity = payload.get('payload', {}).get('payment', {}).get('entity', {})
    
    # Handle different events
    if event == 'payment.captured':
        handle_payment_captured(payment_entity)
    
    elif event == 'payment.failed':
        handle_payment_failed(payment_entity)
    
    elif event == 'refund.processed':
        refund_entity = payload.get('payload', {}).get('refund', {}).get('entity', {})
        handle_refund_processed(refund_entity)
    
    elif event == 'refund.failed':
        refund_entity = payload.get('payload', {}).get('refund', {}).get('entity', {})
        handle_refund_failed(refund_entity)
    
    return HttpResponse('OK', status=200)


def handle_payment_captured(payment_entity):
    """Handle successful payment capture."""
    order_id = payment_entity.get('order_id')
    payment_id = payment_entity.get('id')
    
    try:
        payment = Payment.objects.get(razorpay_order_id=order_id)
        
        if payment.status != 'completed':
            payment.razorpay_payment_id = payment_id
            payment.status = 'completed'
            payment.paid_at = timezone.now()
            payment.payment_method = payment_entity.get('method', '')
            payment.metadata = payment_entity
            payment.save()
            
            # Trigger notification
            from apps.notifications.tasks import send_payment_notification
            send_payment_notification.delay(
                payment_id=payment.id,
                notification_type='payment_success'
            )
    
    except Payment.DoesNotExist:
        pass  # Log this case in production


def handle_payment_failed(payment_entity):
    """Handle failed payment."""
    order_id = payment_entity.get('order_id')
    
    try:
        payment = Payment.objects.get(razorpay_order_id=order_id)
        
        payment.status = 'failed'
        payment.error_message = payment_entity.get('error_description', 'Payment failed')
        payment.metadata = payment_entity
        payment.save()
    
    except Payment.DoesNotExist:
        pass


def handle_refund_processed(refund_entity):
    """Handle successful refund processing."""
    refund_id = refund_entity.get('id')
    
    try:
        refund = Refund.objects.get(razorpay_refund_id=refund_id)
        
        if refund.status != 'completed':
            refund.status = 'completed'
            refund.processed_at = timezone.now()
            refund.save()
            
            # Update payment status
            payment = refund.payment
            if payment.refundable_amount == 0:
                payment.status = 'refunded'
            else:
                payment.status = 'partially_refunded'
            payment.save(update_fields=['status'])
    
    except Refund.DoesNotExist:
        pass


def handle_refund_failed(refund_entity):
    """Handle failed refund."""
    refund_id = refund_entity.get('id')
    
    try:
        refund = Refund.objects.get(razorpay_refund_id=refund_id)
        
        refund.status = 'failed'
        refund.notes = refund_entity.get('error_description', 'Refund failed')
        refund.save()
    
    except Refund.DoesNotExist:
        pass
