"""
Admin configuration for the bookings app.
"""
from django.contrib import admin
from .models import Booking, BookingAssignment


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Admin configuration for Booking model."""
    
    list_display = [
        'booking_id', 'user', 'service', 'professional', 'status',
        'scheduled_at', 'total_amount', 'created_at'
    ]
    list_filter = ['status', 'created_at', 'scheduled_at', 'city']
    search_fields = ['booking_id', 'user__phone', 'user__full_name', 'service__name']
    readonly_fields = ['booking_id', 'created_at', 'updated_at']
    raw_id_fields = ['user', 'professional', 'service']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Booking Info', {'fields': ('booking_id', 'user', 'professional', 'service')}),
        ('Status', {'fields': ('status',)}),
        ('Scheduling', {'fields': ('scheduled_at', 'estimated_duration_minutes')}),
        ('Location', {'fields': ('address', 'address_line2', 'city', 'pincode', 'latitude', 'longitude')}),
        ('Pricing', {'fields': ('service_price', 'discount_amount', 'total_amount')}),
        ('Notes', {'fields': ('notes',)}),
        ('Lifecycle', {'fields': ('started_at', 'completed_at', 'cancelled_at', 'cancelled_by', 'cancellation_reason')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(BookingAssignment)
class BookingAssignmentAdmin(admin.ModelAdmin):
    """Admin configuration for BookingAssignment model."""
    
    list_display = ['booking', 'professional', 'status', 'distance_km', 'sent_at', 'expires_at']
    list_filter = ['status', 'sent_at']
    search_fields = ['booking__booking_id', 'professional__user__phone']
    raw_id_fields = ['booking', 'professional']
