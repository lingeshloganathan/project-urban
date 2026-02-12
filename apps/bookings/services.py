"""
Business logic for booking assignment.
"""
from datetime import timedelta
from decimal import Decimal
from math import radians, cos, sin, asin, sqrt
from django.utils import timezone
from django.db.models import Q

from apps.accounts.models import Professional
from .models import Booking, BookingAssignment


def haversine(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees).
    Returns distance in kilometers.
    """
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371  # Radius of earth in kilometers
    
    return c * r


def find_available_professionals(booking, max_distance_km=20, limit=10):
    """
    Find available professionals for a booking.
    
    Args:
        booking: Booking instance
        max_distance_km: Maximum search radius
        limit: Maximum number of professionals to return
        
    Returns:
        List of (professional, distance_km) tuples sorted by distance
    """
    service = booking.service
    
    # Get professionals with matching skill who are available and verified
    professionals = Professional.objects.filter(
        is_verified=True,
        is_available=True,
        skills=service,
    ).exclude(
        # Exclude professionals who already received this booking request
        booking_requests__booking=booking
    ).select_related('user')
    
    # Calculate distances
    results = []
    for prof in professionals:
        if prof.latitude and prof.longitude and booking.latitude and booking.longitude:
            distance = haversine(
                booking.latitude, booking.longitude,
                prof.latitude, prof.longitude
            )
            
            # Only include if within service radius
            if distance <= min(max_distance_km, prof.availability_radius_km):
                results.append((prof, round(distance, 2)))
    
    # Sort by distance
    results.sort(key=lambda x: x[1])
    
    return results[:limit]


def create_booking_assignments(booking, professionals, expiry_minutes=5):
    """
    Create booking assignment requests for professionals.
    
    Args:
        booking: Booking instance
        professionals: List of (professional, distance_km) tuples
        expiry_minutes: Time before assignment expires
        
    Returns:
        List of created BookingAssignment instances
    """
    expires_at = timezone.now() + timedelta(minutes=expiry_minutes)
    assignments = []
    
    for prof, distance in professionals:
        assignment = BookingAssignment.objects.create(
            booking=booking,
            professional=prof,
            distance_km=Decimal(str(distance)),
            expires_at=expires_at
        )
        assignments.append(assignment)
    
    # Update booking status
    if assignments:
        booking.status = 'searching'
        booking.save(update_fields=['status'])
    
    return assignments


def accept_booking(assignment):
    """
    Accept a booking assignment.
    
    Args:
        assignment: BookingAssignment instance
        
    Returns:
        Updated Booking instance or None if already assigned
    """
    booking = assignment.booking
    
    # Check if booking is still available
    if booking.status != 'searching':
        return None
    
    # Check if assignment is still valid
    if assignment.is_expired:
        assignment.status = 'expired'
        assignment.save(update_fields=['status'])
        return None
    
    # Accept the assignment
    assignment.status = 'accepted'
    assignment.responded_at = timezone.now()
    assignment.save(update_fields=['status', 'responded_at'])
    
    # Assign professional to booking
    booking.professional = assignment.professional
    booking.status = 'accepted'
    booking.save(update_fields=['professional', 'status'])
    
    # Expire all other pending assignments
    BookingAssignment.objects.filter(
        booking=booking,
        status='pending'
    ).update(status='expired')
    
    return booking


def reject_booking(assignment, auto_reassign=True):
    """
    Reject a booking assignment.
    
    Args:
        assignment: BookingAssignment instance
        auto_reassign: Whether to find new professionals
        
    Returns:
        Updated BookingAssignment instance
    """
    assignment.status = 'rejected'
    assignment.responded_at = timezone.now()
    assignment.save(update_fields=['status', 'responded_at'])
    
    booking = assignment.booking
    
    # Check if there are other pending assignments
    pending_count = BookingAssignment.objects.filter(
        booking=booking,
        status='pending'
    ).count()
    
    if pending_count == 0 and auto_reassign:
        # Try to find more professionals
        professionals = find_available_professionals(booking, max_distance_km=30, limit=5)
        if professionals:
            create_booking_assignments(booking, professionals)
    
    return assignment


def start_booking(booking, otp=None):
    """
    Start a booking (professional arrived).
    
    Args:
        booking: Booking instance
        otp: Optional OTP for verification
        
    Returns:
        Updated Booking instance
    """
    if booking.status != 'accepted':
        return None
    
    booking.status = 'in_progress'
    booking.started_at = timezone.now()
    booking.save(update_fields=['status', 'started_at'])
    
    return booking


def complete_booking(booking, otp=None):
    """
    Complete a booking.
    
    Args:
        booking: Booking instance
        otp: OTP for verification (optional)
        
    Returns:
        Updated Booking instance
    """
    if booking.status != 'in_progress':
        return None
    
    # Verify OTP if set
    if booking.completion_otp and otp != booking.completion_otp:
        return None
    
    booking.status = 'completed'
    booking.completed_at = timezone.now()
    booking.save(update_fields=['status', 'completed_at'])
    
    # Update professional stats
    professional = booking.professional
    if professional:
        professional.total_jobs_completed += 1
        professional.total_earnings += booking.total_amount
        professional.save(update_fields=['total_jobs_completed', 'total_earnings'])
    
    return booking


def cancel_booking(booking, cancelled_by, reason=''):
    """
    Cancel a booking.
    
    Args:
        booking: Booking instance
        cancelled_by: 'user', 'professional', or 'system'
        reason: Cancellation reason
        
    Returns:
        Updated Booking instance or None if not cancellable
    """
    if not booking.is_cancellable:
        return None
    
    booking.status = 'cancelled'
    booking.cancelled_at = timezone.now()
    booking.cancelled_by = cancelled_by
    booking.cancellation_reason = reason
    booking.save(update_fields=[
        'status', 'cancelled_at', 'cancelled_by', 'cancellation_reason'
    ])
    
    # Expire all pending assignments
    BookingAssignment.objects.filter(
        booking=booking,
        status='pending'
    ).update(status='expired')
    
    return booking
