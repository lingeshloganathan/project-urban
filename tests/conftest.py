"""
Pytest configuration and fixtures for Urban Company Backend tests.
"""
import os
import sys
import django
import uuid

# Configure Django settings before imports
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

django.setup()

import pytest
from datetime import timedelta
from decimal import Decimal
from django.utils import timezone
from rest_framework.test import APIClient


def generate_unique_phone():
    """Generate a unique phone number for testing."""
    return f'+91{uuid.uuid4().int % 10000000000:010d}'


def generate_unique_suffix():
    """Generate a unique suffix for names."""
    return uuid.uuid4().hex[:8]


@pytest.fixture
def api_client():
    """Return an API client instance."""
    return APIClient()


@pytest.fixture
def user_data():
    """Return sample user data for testing."""
    return {
        'phone': generate_unique_phone(),
        'password': 'testpass123',
        'full_name': 'Test User',
        'role': 'user',
    }


@pytest.fixture
def professional_data():
    """Return sample professional data for testing."""
    return {
        'phone': generate_unique_phone(),
        'password': 'testpass123',
        'full_name': 'Test Professional',
        'role': 'professional',
    }


@pytest.fixture
def admin_data():
    """Return sample admin data for testing."""
    return {
        'phone': generate_unique_phone(),
        'password': 'adminpass123',
        'full_name': 'Test Admin',
        'role': 'admin',
    }


@pytest.fixture
def create_user(db):
    """Factory fixture to create users."""
    from apps.accounts.models import User
    
    created_users = []
    
    def _create_user(phone=None, password='testpass123', **kwargs):
        if phone is None:
            phone = generate_unique_phone()
        user = User.objects.create_user(phone=phone, password=password, **kwargs)
        user.is_active = True
        user.is_phone_verified = True
        user.save()
        created_users.append(user)
        return user
    
    return _create_user


@pytest.fixture
def user(create_user):
    """Create and return a regular user."""
    return create_user(role='user', full_name='Test User')


@pytest.fixture
def professional_user(db, create_user):
    """Create and return a professional user with profile."""
    from apps.accounts.models import Professional
    
    user = create_user(role='professional', full_name='Test Professional')
    
    # Check if professional profile already exists (from signal)
    if not hasattr(user, 'professional_profile') or not Professional.objects.filter(user=user).exists():
        Professional.objects.create(
            user=user,
            is_verified=True,
            is_available=True,
            experience_years=5,
            bio='Experienced professional'
        )
    else:
        # Update existing profile
        prof = user.professional_profile
        prof.is_verified = True
        prof.is_available = True
        prof.experience_years = 5
        prof.bio = 'Experienced professional'
        prof.save()
    
    return user


@pytest.fixture
def professional(professional_user):
    """Return the professional profile."""
    return professional_user.professional_profile


@pytest.fixture
def admin_user(create_user):
    """Create and return an admin user."""
    return create_user(
        role='admin', 
        full_name='Test Admin',
        is_staff=True,
        is_superuser=True
    )


@pytest.fixture
def category(db):
    """Create and return a service category."""
    from apps.services.models import Category
    
    unique_suffix = generate_unique_suffix()
    return Category.objects.create(
        name=f'Plumbing_{unique_suffix}',
        slug=f'plumbing-{unique_suffix}',
        description='All plumbing services',
        is_active=True
    )


@pytest.fixture
def service(category):
    """Create and return a service."""
    from apps.services.models import Service
    
    unique_suffix = generate_unique_suffix()
    return Service.objects.create(
        category=category,
        name=f'Tap Repair_{unique_suffix}',
        slug=f'tap-repair-{unique_suffix}',
        description='Professional tap repair service',
        price=Decimal('500.00'),
        duration_minutes=60,
        is_active=True
    )


@pytest.fixture
def booking(user, professional, service):
    """Create and return a booking."""
    from apps.bookings.models import Booking
    
    return Booking.objects.create(
        user=user,
        professional=professional,
        service=service,
        status='pending',
        scheduled_at=timezone.now() + timedelta(days=1),
        estimated_duration_minutes=60,
        address='123 Test Street',
        city='Test City',
        pincode='123456',
        service_price=service.price,
        total_amount=service.price
    )


@pytest.fixture
def otp(user):
    """Create and return an OTP for the user."""
    from apps.accounts.models import OTP
    
    return OTP.objects.create(
        phone=user.phone,
        otp='123456',
        expires_at=timezone.now() + timedelta(minutes=10)
    )


@pytest.fixture
def authenticated_client(api_client, user):
    """Return an API client authenticated as a regular user."""
    from rest_framework_simplejwt.tokens import RefreshToken
    
    refresh = RefreshToken.for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def professional_client(api_client, professional_user):
    """Return an API client authenticated as a professional."""
    from rest_framework_simplejwt.tokens import RefreshToken
    
    refresh = RefreshToken.for_user(professional_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def admin_client(api_client, admin_user):
    """Return an API client authenticated as an admin."""
    from rest_framework_simplejwt.tokens import RefreshToken
    
    refresh = RefreshToken.for_user(admin_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client
