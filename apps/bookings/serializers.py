"""
Serializers for the bookings app.
"""
from rest_framework import serializers
from django.utils import timezone

from apps.accounts.serializers import UserSerializer, ProfessionalSerializer
from apps.services.serializers import ServiceListSerializer

from .models import Booking, BookingAssignment


class BookingCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a booking."""
    
    class Meta:
        model = Booking
        fields = [
            'service', 'scheduled_at', 'address', 'address_line2',
            'city', 'pincode', 'latitude', 'longitude', 'notes'
        ]

    def validate_scheduled_at(self, value):
        if value < timezone.now():
            raise serializers.ValidationError(
                "Scheduled time must be in the future."
            )
        return value

    def create(self, validated_data):
        user = self.context['request'].user
        service = validated_data['service']
        
        # Calculate pricing
        service_price = service.effective_price
        total_amount = service_price  # Add discount logic if needed
        
        booking = Booking.objects.create(
            user=user,
            service_price=service_price,
            total_amount=total_amount,
            estimated_duration_minutes=service.duration_minutes,
            **validated_data
        )
        
        return booking


class BookingListSerializer(serializers.ModelSerializer):
    """Serializer for booking list view."""
    service_name = serializers.CharField(source='service.name', read_only=True)
    professional_name = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'booking_id', 'service_name', 'status', 'status_display',
            'scheduled_at', 'total_amount', 'professional_name',
            'address', 'city', 'created_at'
        ]

    def get_professional_name(self, obj):
        if obj.professional:
            return obj.professional.user.full_name or obj.professional.user.phone
        return None


class BookingDetailSerializer(serializers.ModelSerializer):
    """Serializer for booking detail view."""
    user = UserSerializer(read_only=True)
    service = ServiceListSerializer(read_only=True)
    professional = ProfessionalSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_cancellable = serializers.BooleanField(read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'booking_id', 'user', 'professional', 'service',
            'status', 'status_display', 'scheduled_at', 'estimated_duration_minutes',
            'address', 'address_line2', 'city', 'pincode', 'latitude', 'longitude',
            'service_price', 'discount_amount', 'total_amount', 'notes',
            'is_cancellable', 'started_at', 'completed_at',
            'cancelled_at', 'cancelled_by', 'cancellation_reason',
            'created_at', 'updated_at'
        ]


class BookingCancelSerializer(serializers.Serializer):
    """Serializer for cancelling a booking."""
    reason = serializers.CharField(required=False, allow_blank=True)


class BookingAssignmentSerializer(serializers.ModelSerializer):
    """Serializer for booking assignments."""
    booking = BookingListSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = BookingAssignment
        fields = [
            'id', 'booking', 'status', 'status_display',
            'distance_km', 'sent_at', 'expires_at'
        ]


class ProfessionalJobListSerializer(serializers.ModelSerializer):
    """Serializer for professional's job list."""
    service = ServiceListSerializer(read_only=True)
    user_name = serializers.SerializerMethodField()
    user_phone = serializers.CharField(source='user.phone', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'booking_id', 'service', 'status', 'status_display',
            'scheduled_at', 'estimated_duration_minutes', 'total_amount',
            'address', 'city', 'user_name', 'user_phone',
            'started_at', 'completed_at', 'created_at'
        ]

    def get_user_name(self, obj):
        return obj.user.full_name or 'Customer'


class JobActionSerializer(serializers.Serializer):
    """Serializer for job actions (accept, start, complete)."""
    otp = serializers.CharField(required=False, max_length=6)
