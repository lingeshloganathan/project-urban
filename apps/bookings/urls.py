"""
URL patterns for the bookings app.
"""
from django.urls import path
from .views import (
    BookingCreateView,
    UserBookingListView,
    BookingDetailView,
    BookingCancelView,
    ProfessionalJobRequestsView,
    ProfessionalJobsView,
    AcceptJobView,
    RejectJobView,
    StartJobView,
    CompleteJobView,
    AdminBookingListView,
)

urlpatterns = [
    # User booking endpoints
    path('create', BookingCreateView.as_view(), name='booking-create'),
    path('my/', UserBookingListView.as_view(), name='user-bookings'),
    path('<uuid:pk>/', BookingDetailView.as_view(), name='booking-detail'),
    path('<uuid:pk>/cancel/', BookingCancelView.as_view(), name='booking-cancel'),
    
    # Professional job endpoints
    path('professional/requests/', ProfessionalJobRequestsView.as_view(), name='professional-requests'),
    path('professional/jobs/', ProfessionalJobsView.as_view(), name='professional-jobs'),
    path('professional/requests/<uuid:pk>/accept/', AcceptJobView.as_view(), name='accept-job'),
    path('professional/requests/<uuid:pk>/reject/', RejectJobView.as_view(), name='reject-job'),
    path('professional/jobs/<uuid:pk>/start/', StartJobView.as_view(), name='start-job'),
    path('professional/jobs/<uuid:pk>/complete/', CompleteJobView.as_view(), name='complete-job'),

    # Admin endpoints
    path('admin/all/', AdminBookingListView.as_view(), name='admin-bookings'),
]
