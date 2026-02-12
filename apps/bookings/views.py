"""
Views for the bookings app.
"""
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.db.models import Q

from apps.core.permissions import IsUser, IsProfessional, IsOwnerOrAdmin
from apps.core.exceptions import InvalidStatusTransitionError

from .models import Booking, BookingAssignment
from .serializers import (
    BookingCreateSerializer,
    BookingListSerializer,
    BookingDetailSerializer,
    BookingCancelSerializer,
    BookingAssignmentSerializer,
    ProfessionalJobListSerializer,
    JobActionSerializer,
)
from .services import (
    find_available_professionals,
    create_booking_assignments,
    accept_booking,
    reject_booking,
    start_booking,
    complete_booking,
    cancel_booking,
)


# ============== User Booking Views ==============

class BookingCreateView(generics.CreateAPIView):
    """Create a new booking."""
    serializer_class = BookingCreateSerializer
    permission_classes = [permissions.IsAuthenticated, IsUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        
        # Find and assign professionals
        professionals = find_available_professionals(booking)
        if professionals:
            create_booking_assignments(booking, professionals)
        
        return Response({
            'success': True,
            'message': 'Booking created successfully',
            'data': BookingDetailSerializer(booking).data
        }, status=status.HTTP_201_CREATED)


class UserBookingListView(generics.ListAPIView):
    """List user's bookings."""
    serializer_class = BookingListSerializer
    permission_classes = [permissions.IsAuthenticated, IsUser]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status']
    ordering_fields = ['created_at', 'scheduled_at']
    ordering = ['-created_at']

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        ).select_related('service', 'professional__user')


class BookingDetailView(generics.RetrieveAPIView):
    """Get booking details."""
    serializer_class = BookingDetailSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Booking.objects.all()
        elif user.role == 'professional':
            return Booking.objects.filter(professional__user=user)
        return Booking.objects.filter(user=user)


class BookingCancelView(APIView):
    """Cancel a booking."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        user = request.user
        
        try:
            if user.role == 'admin':
                booking = Booking.objects.get(pk=pk)
            elif user.role == 'professional':
                booking = Booking.objects.get(pk=pk, professional__user=user)
            else:
                booking = Booking.objects.get(pk=pk, user=user)
        except Booking.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Booking not found'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = BookingCancelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        cancelled_by = 'user' if user.role == 'user' else (
            'professional' if user.role == 'professional' else 'system'
        )
        
        result = cancel_booking(
            booking,
            cancelled_by=cancelled_by,
            reason=serializer.validated_data.get('reason', '')
        )
        
        if not result:
            raise InvalidStatusTransitionError('Booking cannot be cancelled')
        
        return Response({
            'success': True,
            'message': 'Booking cancelled successfully',
            'data': BookingDetailSerializer(booking).data
        })


# ============== Professional Views ==============

class ProfessionalJobRequestsView(generics.ListAPIView):
    """List all pending, searching, and cancelled bookings for the professional."""
    serializer_class = BookingDetailSerializer
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def get_queryset(self):
        return Booking.objects.filter(
            status__in=['pending', 'searching', 'cancelled']
        ).select_related('service', 'service__category', 'user').order_by('-created_at')


class ProfessionalJobsView(generics.ListAPIView):
    """List professional's accepted/ongoing jobs."""
    serializer_class = ProfessionalJobListSerializer
    permission_classes = [permissions.IsAuthenticated, IsProfessional]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status']
    ordering = ['-scheduled_at']

    def get_queryset(self):
        professional = self.request.user.professional_profile
        return Booking.objects.filter(
            professional=professional
        ).exclude(
            status__in=['pending', 'searching']
        ).select_related('service', 'user')


class AcceptJobView(APIView):
    """Accept a job by booking ID."""
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def post(self, request, pk):
        professional = request.user.professional_profile
        
        try:
            booking = Booking.objects.get(
                pk=pk,
                status__in=['pending', 'searching'],
                professional__isnull=True
            )
        except Booking.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Booking not found or already taken'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Assign professional to this booking
        booking.professional = professional
        booking.status = 'accepted'
        booking.save()
        
        return Response({
            'success': True,
            'message': 'Job accepted successfully',
            'data': ProfessionalJobListSerializer(booking).data
        })


class RejectJobView(APIView):
    """Reject a job request."""
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def post(self, request, pk):
        professional = request.user.professional_profile
        
        try:
            assignment = BookingAssignment.objects.get(
                pk=pk,
                professional=professional,
                status='pending'
            )
        except BookingAssignment.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Job request not found'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        reject_booking(assignment)
        
        return Response({
            'success': True,
            'message': 'Job rejected'
        })


class StartJobView(APIView):
    """Start a job (professional arrived)."""
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def post(self, request, pk):
        professional = request.user.professional_profile
        
        try:
            booking = Booking.objects.get(
                pk=pk,
                professional=professional,
                status='accepted'
            )
        except Booking.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Booking not found or cannot be started'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        result = start_booking(booking)
        
        if not result:
            raise InvalidStatusTransitionError('Booking cannot be started')
        
        return Response({
            'success': True,
            'message': 'Job started',
            'data': ProfessionalJobListSerializer(booking).data
        })


class CompleteJobView(APIView):
    """Complete a job."""
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def post(self, request, pk):
        professional = request.user.professional_profile
        serializer = JobActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            booking = Booking.objects.get(
                pk=pk,
                professional=professional,
                status='in_progress'
            )
        except Booking.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Booking not found or cannot be completed'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        result = complete_booking(
            booking,
            otp=serializer.validated_data.get('otp')
        )
        
        if not result:
            raise InvalidStatusTransitionError('Booking cannot be completed')
        
        return Response({
            'success': True,
            'message': 'Job completed successfully',
            'data': ProfessionalJobListSerializer(booking).data
        })
