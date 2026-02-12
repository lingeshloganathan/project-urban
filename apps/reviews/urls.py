"""
URL patterns for the reviews app.
"""
from django.urls import path
from .views import (
    CreateReviewView,
    UserReviewsView,
    ProfessionalReviewsView,
    ProfessionalReviewStatsView,
    RespondToReviewView,
    MyReceivedReviewsView,
)

urlpatterns = [
    path('', CreateReviewView.as_view(), name='review-create'),
    path('my/', UserReviewsView.as_view(), name='user-reviews'),
    path('received/', MyReceivedReviewsView.as_view(), name='received-reviews'),
    path('<uuid:pk>/respond/', RespondToReviewView.as_view(), name='review-respond'),
    path('professional/<uuid:professional_id>/', ProfessionalReviewsView.as_view(), name='professional-reviews'),
    path('professional/<uuid:professional_id>/stats/', ProfessionalReviewStatsView.as_view(), name='professional-review-stats'),
]
