"""
Views for the reviews app.
"""
from django.db.models import Avg, Count
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from apps.core.permissions import IsUser, IsProfessional
from apps.accounts.models import Professional

from .models import Review
from .serializers import (
    ReviewCreateSerializer,
    ReviewSerializer,
    ReviewResponseSerializer,
    ProfessionalReviewStatsSerializer,
)


class CreateReviewView(generics.CreateAPIView):
    """Create a review for a completed booking."""
    serializer_class = ReviewCreateSerializer
    permission_classes = [permissions.IsAuthenticated, IsUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save()
        
        return Response({
            'success': True,
            'message': 'Review submitted successfully',
            'data': ReviewSerializer(review).data
        }, status=status.HTTP_201_CREATED)


class UserReviewsView(generics.ListAPIView):
    """List reviews given by the user."""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated, IsUser]

    def get_queryset(self):
        return Review.objects.filter(
            user=self.request.user
        ).select_related('booking__service', 'professional__user')


class ProfessionalReviewsView(generics.ListAPIView):
    """List reviews for a professional."""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        professional_id = self.kwargs.get('professional_id')
        return Review.objects.filter(
            professional_id=professional_id,
            is_approved=True,
            is_hidden=False
        ).select_related('booking__service', 'user')


class ProfessionalReviewStatsView(APIView):
    """Get review statistics for a professional."""
    permission_classes = [permissions.AllowAny]

    def get(self, request, professional_id):
        try:
            professional = Professional.objects.get(id=professional_id)
        except Professional.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Professional not found'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        reviews = Review.objects.filter(
            professional=professional,
            is_approved=True,
            is_hidden=False
        )
        
        # Calculate statistics
        stats = reviews.aggregate(
            average_rating=Avg('rating'),
            total_reviews=Count('id'),
            average_punctuality=Avg('punctuality_rating'),
            average_quality=Avg('quality_rating'),
            average_behavior=Avg('behavior_rating'),
        )
        
        # Rating breakdown
        rating_breakdown = {}
        for i in range(1, 6):
            count = reviews.filter(rating=i).count()
            rating_breakdown[str(i)] = count
        
        stats['rating_breakdown'] = rating_breakdown
        
        serializer = ProfessionalReviewStatsSerializer(stats)
        
        return Response({
            'success': True,
            'data': serializer.data
        })


class RespondToReviewView(APIView):
    """Respond to a review (professional only)."""
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def post(self, request, pk):
        professional = request.user.professional_profile
        
        try:
            review = Review.objects.get(
                pk=pk,
                professional=professional
            )
        except Review.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Review not found'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        if review.response:
            return Response({
                'success': False,
                'error': {'message': 'You have already responded to this review'}
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ReviewResponseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        review.response = serializer.validated_data['response']
        review.responded_at = timezone.now()
        review.save(update_fields=['response', 'responded_at'])
        
        return Response({
            'success': True,
            'message': 'Response added successfully',
            'data': ReviewSerializer(review).data
        })


class MyReceivedReviewsView(generics.ListAPIView):
    """List reviews received by the current professional."""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def get_queryset(self):
        professional = self.request.user.professional_profile
        return Review.objects.filter(
            professional=professional
        ).select_related('booking__service', 'user')
