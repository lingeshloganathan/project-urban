"""
Views for the notifications app.
"""
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from apps.core.pagination import NotificationCursorPagination

from .models import Notification, DeviceToken, NotificationPreference
from .serializers import (
    NotificationSerializer,
    DeviceTokenSerializer,
    DeviceTokenCreateSerializer,
    NotificationPreferenceSerializer,
    MarkReadSerializer,
)


class NotificationListView(generics.ListAPIView):
    """List user's notifications."""
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = NotificationCursorPagination

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


class UnreadNotificationCountView(APIView):
    """Get count of unread notifications."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        
        return Response({
            'success': True,
            'data': {'unread_count': count}
        })


class MarkNotificationsReadView(APIView):
    """Mark notifications as read."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = MarkReadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        now = timezone.now()
        
        if data.get('mark_all'):
            count = Notification.objects.filter(
                user=request.user,
                is_read=False
            ).update(is_read=True, read_at=now)
        else:
            notification_ids = data.get('notification_ids', [])
            count = Notification.objects.filter(
                user=request.user,
                id__in=notification_ids,
                is_read=False
            ).update(is_read=True, read_at=now)
        
        return Response({
            'success': True,
            'message': f'{count} notifications marked as read'
        })


class RegisterDeviceTokenView(APIView):
    """Register a device token for push notifications."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = DeviceTokenCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        token = serializer.validated_data['token']
        platform = serializer.validated_data['platform']
        
        # Deactivate old tokens with same token (might be from different user)
        DeviceToken.objects.filter(token=token).update(is_active=False)
        
        # Create or update token for current user
        device_token, created = DeviceToken.objects.update_or_create(
            user=request.user,
            token=token,
            defaults={
                'platform': platform,
                'is_active': True
            }
        )
        
        return Response({
            'success': True,
            'message': 'Device token registered',
            'data': DeviceTokenSerializer(device_token).data
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class DeactivateDeviceTokenView(APIView):
    """Deactivate a device token."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        token = request.data.get('token')
        
        if not token:
            return Response({
                'success': False,
                'error': {'message': 'Token is required'}
            }, status=status.HTTP_400_BAD_REQUEST)
        
        DeviceToken.objects.filter(
            user=request.user,
            token=token
        ).update(is_active=False)
        
        return Response({
            'success': True,
            'message': 'Device token deactivated'
        })


class NotificationPreferenceView(generics.RetrieveUpdateAPIView):
    """Get or update notification preferences."""
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        obj, created = NotificationPreference.objects.get_or_create(
            user=self.request.user
        )
        return obj

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'success': True,
            'message': 'Preferences updated',
            'data': serializer.data
        })
