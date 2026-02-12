"""
Serializers for the notifications app.
"""
from rest_framework import serializers
from .models import Notification, DeviceToken, NotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for notification details."""

    class Meta:
        model = Notification
        fields = [
            'id', 'notification_type', 'title', 'message',
            'data', 'is_read', 'read_at', 'created_at'
        ]


class DeviceTokenSerializer(serializers.ModelSerializer):
    """Serializer for device tokens."""

    class Meta:
        model = DeviceToken
        fields = ['id', 'token', 'platform', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class DeviceTokenCreateSerializer(serializers.Serializer):
    """Serializer for registering a device token."""
    token = serializers.CharField(max_length=500)
    platform = serializers.ChoiceField(choices=['android', 'ios', 'web'])


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    """Serializer for notification preferences."""

    class Meta:
        model = NotificationPreference
        fields = [
            'push_enabled', 'push_booking_updates', 'push_promotions',
            'email_enabled', 'email_booking_updates', 'email_promotions',
            'sms_enabled', 'sms_booking_updates'
        ]


class MarkReadSerializer(serializers.Serializer):
    """Serializer for marking notifications as read."""
    notification_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False
    )
    mark_all = serializers.BooleanField(default=False)
