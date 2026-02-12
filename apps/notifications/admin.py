"""
Admin configuration for the notifications app.
"""
from django.contrib import admin
from .models import Notification, DeviceToken, NotificationPreference


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin configuration for Notification model."""
    
    list_display = [
        'user', 'notification_type', 'title', 'is_read',
        'push_sent', 'email_sent', 'created_at'
    ]
    list_filter = ['notification_type', 'is_read', 'push_sent', 'created_at']
    search_fields = ['user__phone', 'user__full_name', 'title', 'message']
    readonly_fields = ['created_at']
    raw_id_fields = ['user']
    date_hierarchy = 'created_at'


@admin.register(DeviceToken)
class DeviceTokenAdmin(admin.ModelAdmin):
    """Admin configuration for DeviceToken model."""
    
    list_display = ['user', 'platform', 'is_active', 'created_at', 'updated_at']
    list_filter = ['platform', 'is_active', 'created_at']
    search_fields = ['user__phone', 'user__full_name', 'token']
    raw_id_fields = ['user']


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    """Admin configuration for NotificationPreference model."""
    
    list_display = ['user', 'push_enabled', 'email_enabled', 'sms_enabled']
    list_filter = ['push_enabled', 'email_enabled', 'sms_enabled']
    search_fields = ['user__phone', 'user__full_name']
    raw_id_fields = ['user']
