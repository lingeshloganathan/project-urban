"""
Utility functions for the accounts app.
"""
import re
from rest_framework import serializers


def validate_indian_phone(phone):
    """
    Validate Indian phone number.
    Expected format: +91XXXXXXXXXX (10 digits after +91)
    """
    pattern = r'^\+91[6-9]\d{9}$'
    
    if not phone:
        raise serializers.ValidationError("Phone number is required.")
    
    if not re.match(pattern, phone):
        raise serializers.ValidationError(
            "Invalid phone number. Use format: +91XXXXXXXXXX (10 digits starting with 6-9)"
        )
    
    return phone
