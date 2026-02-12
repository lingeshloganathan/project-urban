"""
Admin configuration for the reviews app.
"""
from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin configuration for Review model."""
    
    list_display = [
        'booking', 'user', 'professional', 'rating',
        'is_approved', 'is_hidden', 'created_at'
    ]
    list_filter = ['rating', 'is_approved', 'is_hidden', 'created_at']
    list_editable = ['is_approved', 'is_hidden']
    search_fields = [
        'booking__booking_id', 'user__phone', 'user__full_name',
        'professional__user__phone', 'comment'
    ]
    readonly_fields = ['created_at', 'updated_at']
    raw_id_fields = ['booking', 'user', 'professional']
    
    fieldsets = (
        ('Booking', {'fields': ('booking', 'user', 'professional')}),
        ('Ratings', {'fields': ('rating', 'punctuality_rating', 'quality_rating', 'behavior_rating')}),
        ('Content', {'fields': ('comment', 'images')}),
        ('Response', {'fields': ('response', 'responded_at')}),
        ('Moderation', {'fields': ('is_approved', 'is_hidden')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
