"""
Utility functions for the Urban Company Backend.
"""
import random
import string
from datetime import timedelta
from django.utils import timezone


def generate_otp(length=6):
    """Generate a random numeric OTP."""
    return ''.join(random.choices(string.digits, k=length))


def is_otp_valid(otp_obj, expiry_minutes=10):
    """Check if OTP is still valid (not expired and not used)."""
    if otp_obj.is_used:
        return False
    
    expiry_time = otp_obj.created_at + timedelta(minutes=expiry_minutes)
    return timezone.now() < expiry_time


def generate_booking_id():
    """Generate a unique booking ID."""
    timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f'BK{timestamp}{random_str}'


def generate_payment_order_id():
    """Generate a unique payment order ID."""
    timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f'PAY{timestamp}{random_str}'


def format_phone_number(phone):
    """
    Normalize phone number format.
    Ensures phone starts with country code.
    """
    phone = ''.join(filter(str.isdigit, phone))
    
    if len(phone) == 10:
        return f'+91{phone}'  # Default to India
    elif len(phone) == 12 and phone.startswith('91'):
        return f'+{phone}'
    elif len(phone) == 13 and phone.startswith('+'):
        return phone
    
    return phone


def calculate_service_total(service, quantity=1):
    """Calculate total price for a service."""
    return service.price * quantity


def get_status_display(status, status_choices):
    """Get display value for a status choice."""
    status_dict = dict(status_choices)
    return status_dict.get(status, status)
