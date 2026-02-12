"""
Admin configuration for the accounts app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model

from .models import Professional, OTP

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for User model."""
    
    list_display = ['phone', 'full_name', 'email', 'role', 'is_phone_verified', 'is_active', 'created_at']
    list_filter = ['role', 'is_phone_verified', 'is_active', 'is_staff', 'created_at']
    search_fields = ['phone', 'email', 'full_name']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('phone', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'email', 'profile_image')}),
        ('Role & Verification', {'fields': ('role', 'is_phone_verified', 'firebase_uid')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone', 'password1', 'password2', 'role'),
        }),
    )


@admin.register(Professional)
class ProfessionalAdmin(admin.ModelAdmin):
    """Admin configuration for Professional model."""
    
    list_display = ['user', 'is_verified', 'is_available', 'average_rating', 'total_jobs_completed', 'city']
    list_filter = ['is_verified', 'is_available', 'city', 'created_at']
    search_fields = ['user__phone', 'user__full_name', 'city']
    readonly_fields = ['average_rating', 'total_jobs_completed', 'total_earnings', 'created_at', 'updated_at']
    filter_horizontal = ['skills']
    
    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Verification', {'fields': ('is_verified', 'verification_documents', 'verified_at')}),
        ('Skills', {'fields': ('skills',)}),
        ('Location', {'fields': ('latitude', 'longitude', 'address', 'city', 'availability_radius_km')}),
        ('Availability', {'fields': ('is_available',)}),
        ('Stats', {'fields': ('average_rating', 'total_jobs_completed', 'total_earnings')}),
        ('Profile', {'fields': ('experience_years', 'bio')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    """Admin configuration for OTP model."""
    
    list_display = ['phone', 'otp', 'is_used', 'created_at', 'expires_at']
    list_filter = ['is_used', 'created_at']
    search_fields = ['phone']
    readonly_fields = ['created_at']
