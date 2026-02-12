"""
Razorpay payment gateway integration.
"""
import hmac
import hashlib
import razorpay
from decimal import Decimal
from django.conf import settings
from django.utils import timezone


def get_razorpay_client():
    """Get Razorpay client instance."""
    return razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )


def create_razorpay_order(payment):
    """
    Create a Razorpay order for a payment.
    
    Args:
        payment: Payment instance
        
    Returns:
        dict with order details or error
    """
    try:
        client = get_razorpay_client()
        
        # Amount in paise (Razorpay uses smallest currency unit)
        amount_paise = int(payment.amount * 100)
        
        order_data = {
            'amount': amount_paise,
            'currency': payment.currency,
            'receipt': payment.order_id,
            'notes': {
                'booking_id': payment.booking.booking_id,
                'service': payment.booking.service.name,
            }
        }
        
        order = client.order.create(data=order_data)
        
        # Update payment with Razorpay order ID
        payment.razorpay_order_id = order['id']
        payment.status = 'processing'
        payment.save(update_fields=['razorpay_order_id', 'status'])
        
        return {
            'success': True,
            'order_id': order['id'],
            'amount': amount_paise,
            'currency': payment.currency,
            'key_id': settings.RAZORPAY_KEY_ID,
            'order': order
        }
        
    except Exception as e:
        payment.status = 'failed'
        payment.error_message = str(e)
        payment.save(update_fields=['status', 'error_message'])
        
        return {
            'success': False,
            'error': str(e)
        }


def verify_razorpay_payment(payment_id, order_id, signature):
    """
    Verify Razorpay payment signature.
    
    Args:
        payment_id: Razorpay payment ID
        order_id: Razorpay order ID
        signature: Payment signature from Razorpay
        
    Returns:
        bool indicating if signature is valid
    """
    try:
        client = get_razorpay_client()
        
        params = {
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        }
        
        client.utility.verify_payment_signature(params)
        return True
        
    except razorpay.errors.SignatureVerificationError:
        return False
    except Exception:
        return False


def capture_payment(payment):
    """
    Capture an authorized payment.
    
    Args:
        payment: Payment instance with razorpay_payment_id
        
    Returns:
        dict with capture result
    """
    try:
        client = get_razorpay_client()
        
        amount_paise = int(payment.amount * 100)
        
        result = client.payment.capture(
            payment.razorpay_payment_id,
            amount_paise,
            {'currency': payment.currency}
        )
        
        return {
            'success': True,
            'result': result
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def fetch_payment_details(payment_id):
    """
    Fetch payment details from Razorpay.
    
    Args:
        payment_id: Razorpay payment ID
        
    Returns:
        Payment details dict or None
    """
    try:
        client = get_razorpay_client()
        return client.payment.fetch(payment_id)
    except Exception:
        return None


def create_refund(payment, amount=None, notes=None):
    """
    Create a refund for a payment.
    
    Args:
        payment: Payment instance
        amount: Refund amount (default: full refund)
        notes: Optional notes dict
        
    Returns:
        dict with refund result
    """
    try:
        client = get_razorpay_client()
        
        # Default to full refund
        if amount is None:
            amount = payment.refundable_amount
        
        amount_paise = int(amount * 100)
        
        refund_data = {
            'amount': amount_paise,
            'speed': 'normal',  # or 'optimum' for instant refunds
        }
        
        if notes:
            refund_data['notes'] = notes
        
        result = client.payment.refund(
            payment.razorpay_payment_id,
            refund_data
        )
        
        return {
            'success': True,
            'refund_id': result['id'],
            'result': result
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def verify_webhook_signature(payload, signature):
    """
    Verify Razorpay webhook signature.
    
    Args:
        payload: Raw request body
        signature: X-Razorpay-Signature header value
        
    Returns:
        bool indicating if signature is valid
    """
    try:
        expected_signature = hmac.new(
            settings.RAZORPAY_WEBHOOK_SECRET.encode('utf-8'),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(expected_signature, signature)
        
    except Exception:
        return False
