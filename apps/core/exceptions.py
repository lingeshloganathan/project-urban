"""
Custom exceptions and exception handler for the Urban Company Backend.
"""
from rest_framework.views import exception_handler
from rest_framework.exceptions import APIException
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Custom exception handler that provides consistent error response format.
    """
    response = exception_handler(exc, context)

    if response is not None:
        # Standardize error response format
        custom_response_data = {
            'success': False,
            'error': {
                'code': getattr(exc, 'default_code', 'error'),
                'message': str(exc.detail) if hasattr(exc, 'detail') else str(exc),
                'status_code': response.status_code,
            }
        }
        
        # Include field errors for validation errors
        if response.status_code == 400 and isinstance(response.data, dict):
            custom_response_data['error']['fields'] = response.data
        
        response.data = custom_response_data

    return response


class BookingNotAvailableError(APIException):
    """Raised when a booking slot is not available."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'The requested booking slot is not available.'
    default_code = 'booking_not_available'


class ProfessionalNotFoundError(APIException):
    """Raised when no professional is found for a booking."""
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = 'No professional is available for this service.'
    default_code = 'professional_not_found'


class PaymentFailedError(APIException):
    """Raised when payment processing fails."""
    status_code = status.HTTP_402_PAYMENT_REQUIRED
    default_detail = 'Payment processing failed.'
    default_code = 'payment_failed'


class InvalidStatusTransitionError(APIException):
    """Raised when an invalid status transition is attempted."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Invalid status transition.'
    default_code = 'invalid_status_transition'


class OTPExpiredError(APIException):
    """Raised when OTP has expired."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'OTP has expired. Please request a new one.'
    default_code = 'otp_expired'


class OTPInvalidError(APIException):
    """Raised when OTP is invalid."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Invalid OTP.'
    default_code = 'otp_invalid'


class AlreadyReviewedError(APIException):
    """Raised when user tries to review same booking twice."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'You have already reviewed this booking.'
    default_code = 'already_reviewed'


class BookingNotCompletedError(APIException):
    """Raised when trying to review incomplete booking."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'You can only review completed bookings.'
    default_code = 'booking_not_completed'
