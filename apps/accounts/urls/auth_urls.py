"""
Authentication URL patterns.
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.views import (
    RegisterView,
    LoginView,
    PhoneLoginView,
    FirebaseAuthView,
    OTPSendView,
    OTPVerifyView,
    ChangePasswordView,
    CurrentUserView,
    AdminStatsView,
    AdminUserListView,
)

urlpatterns = [
    # Registration
    path('register/', RegisterView.as_view(), name='register'),
    
    # JWT Login
    path('login/', LoginView.as_view(), name='login'),
    path('login/phone/', PhoneLoginView.as_view(), name='phone-login'),
    path('refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    
    # Firebase Authentication
    path('firebase/', FirebaseAuthView.as_view(), name='firebase-auth'),
    
    # OTP
    path('otp/send/', OTPSendView.as_view(), name='otp-send'),
    path('otp/verify/', OTPVerifyView.as_view(), name='otp-verify'),
    
    # Password
    path('password/change/', ChangePasswordView.as_view(), name='password-change'),

    # Profile
    path('profile/', CurrentUserView.as_view(), name='profile'),

    # Admin
    path('admin/stats/', AdminStatsView.as_view(), name='admin-stats'),
    path('admin/users/', AdminUserListView.as_view(), name='admin-users'),
]
