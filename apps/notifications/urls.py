"""
URL patterns for the notifications app.
"""
from django.urls import path
from .views import (
    NotificationListView,
    UnreadNotificationCountView,
    MarkNotificationsReadView,
    RegisterDeviceTokenView,
    DeactivateDeviceTokenView,
    NotificationPreferenceView,
)

urlpatterns = [
    path('', NotificationListView.as_view(), name='notification-list'),
    path('unread-count/', UnreadNotificationCountView.as_view(), name='unread-count'),
    path('mark-read/', MarkNotificationsReadView.as_view(), name='mark-read'),
    path('device-tokens/register/', RegisterDeviceTokenView.as_view(), name='register-device-token'),
    path('device-tokens/deactivate/', DeactivateDeviceTokenView.as_view(), name='deactivate-device-token'),
    path('preferences/', NotificationPreferenceView.as_view(), name='notification-preferences'),
]
