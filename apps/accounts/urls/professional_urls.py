"""
Professional URL patterns.
"""
from django.urls import path
from apps.accounts.views import (
    CurrentProfessionalView,
    ProfessionalDetailView,
    ProfessionalSkillsView,
    ProfessionalAvailabilityView,
    AdminProfessionalListView,
)

urlpatterns = [
    path('me/', CurrentProfessionalView.as_view(), name='current-professional'),
    path('me/skills/', ProfessionalSkillsView.as_view(), name='professional-skills'),
    path('me/availability/', ProfessionalAvailabilityView.as_view(), name='professional-availability'),
    path('<uuid:pk>/', ProfessionalDetailView.as_view(), name='professional-detail'),
    
    # Admin endpoints
    path('admin/all/', AdminProfessionalListView.as_view(), name='admin-professional-list'),
]

