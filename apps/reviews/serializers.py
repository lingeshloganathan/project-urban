"""
Serializers for the reviews app.
"""
from rest_framework import serializers
from .models import Review


class ReviewCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a review."""
    
    class Meta:
        model = Review
        fields = [
            'booking', 'rating', 'punctuality_rating',
            'quality_rating', 'behavior_rating', 'comment', 'images'
        ]

    def validate_booking(self, value):
        user = self.context['request'].user
        
        if value.user != user:
            raise serializers.ValidationError("You can only review your own bookings.")
        
        if value.status != 'completed':
            raise serializers.ValidationError("You can only review completed bookings.")
        
        if hasattr(value, 'review'):
            raise serializers.ValidationError("This booking has already been reviewed.")
        
        return value

    def create(self, validated_data):
        booking = validated_data['booking']
        
        return Review.objects.create(
            user=self.context['request'].user,
            professional=booking.professional,
            **validated_data
        )


class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for review details."""
    user_name = serializers.SerializerMethodField()
    service_name = serializers.CharField(source='booking.service.name', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'user_name', 'service_name', 'rating',
            'punctuality_rating', 'quality_rating', 'behavior_rating',
            'comment', 'images', 'response', 'responded_at', 'created_at'
        ]

    def get_user_name(self, obj):
        return obj.user.full_name or 'Anonymous'


class ReviewResponseSerializer(serializers.Serializer):
    """Serializer for professional response to review."""
    response = serializers.CharField(max_length=1000)


class ProfessionalReviewStatsSerializer(serializers.Serializer):
    """Serializer for professional review statistics."""
    average_rating = serializers.DecimalField(max_digits=3, decimal_places=2)
    total_reviews = serializers.IntegerField()
    rating_breakdown = serializers.DictField()
    average_punctuality = serializers.DecimalField(max_digits=3, decimal_places=2, allow_null=True)
    average_quality = serializers.DecimalField(max_digits=3, decimal_places=2, allow_null=True)
    average_behavior = serializers.DecimalField(max_digits=3, decimal_places=2, allow_null=True)
