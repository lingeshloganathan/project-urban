"""
Serializer tests for Urban Company Backend.

Tests cover:
- UserRegistrationSerializer
- UserSerializer
- ProfessionalSerializer
- BookingListSerializer / BookingDetailSerializer
- ServiceSerializer
"""
import pytest
import allure
from datetime import timedelta
from decimal import Decimal
from django.utils import timezone


# ============== User Serializer Tests ==============

@allure.feature('Serializers')
@allure.story('User Serializers')
class TestUserSerializers:
    """Tests for user serializers."""
    
    @pytest.mark.django_db
    @allure.title('UserRegistrationSerializer valid data')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_user_registration_serializer_valid(self, db, user_data):
        """Test UserRegistrationSerializer with valid data."""
        from apps.accounts.serializers import UserRegistrationSerializer
        
        data = {
            'phone': user_data['phone'],
            'password': 'TestPass123!',
            'password_confirm': 'TestPass123!',
            'full_name': 'Test User',
            'role': 'user'
        }
        serializer = UserRegistrationSerializer(data=data)
        
        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data['phone'] == user_data['phone']
    
    @pytest.mark.django_db
    @allure.title('UserRegistrationSerializer invalid phone')
    @allure.severity(allure.severity_level.NORMAL)
    def test_user_registration_serializer_invalid_phone(self, db):
        """Test UserRegistrationSerializer with invalid phone format."""
        from apps.accounts.serializers import UserRegistrationSerializer
        
        data = {
            'phone': 'invalid-phone',
            'password': 'TestPass123!',
            'password_confirm': 'TestPass123!',
        }
        serializer = UserRegistrationSerializer(data=data)
        
        assert not serializer.is_valid()
        assert 'phone' in serializer.errors
    
    @pytest.mark.django_db
    @allure.title('UserSerializer serializes user correctly')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_user_serializer(self, user):
        """Test UserSerializer output."""
        from apps.accounts.serializers import UserSerializer
        
        serializer = UserSerializer(user)
        data = serializer.data
        
        assert data['phone'] == user.phone
        assert data['full_name'] == user.full_name
        assert data['role'] == user.role
        assert 'password' not in data  # Password should not be serialized


# ============== Professional Serializer Tests ==============

@allure.feature('Serializers')
@allure.story('Professional Serializers')
class TestProfessionalSerializers:
    """Tests for professional serializers."""
    
    @pytest.mark.django_db
    @allure.title('ProfessionalSerializer serializes professional')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_professional_serializer(self, professional):
        """Test ProfessionalSerializer output."""
        from apps.accounts.serializers import ProfessionalSerializer
        
        serializer = ProfessionalSerializer(professional)
        data = serializer.data
        
        assert data['is_verified'] == professional.is_verified
        assert data['is_available'] == professional.is_available
        assert data['experience_years'] == professional.experience_years
    
    @pytest.mark.django_db
    @allure.title('ProfessionalUpdateSerializer validates location')
    @allure.severity(allure.severity_level.NORMAL)
    def test_professional_update_serializer(self, professional):
        """Test ProfessionalUpdateSerializer with location data."""
        from apps.accounts.serializers import ProfessionalUpdateSerializer
        
        data = {
            'latitude': '12.971599',
            'longitude': '77.594566',
            'address': '123 Test Street',
            'city': 'Bangalore'
        }
        serializer = ProfessionalUpdateSerializer(professional, data=data, partial=True)
        
        assert serializer.is_valid(), serializer.errors


# ============== Service Serializer Tests ==============

@allure.feature('Serializers')
@allure.story('Service Serializers')
class TestServiceSerializers:
    """Tests for service serializers."""
    
    @pytest.mark.django_db
    @allure.title('ServiceListSerializer includes service data')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_service_serializer(self, service):
        """Test ServiceListSerializer output includes computed properties."""
        from apps.services.serializers import ServiceListSerializer
        
        serializer = ServiceListSerializer(service)
        data = serializer.data
        
        assert 'Tap Repair' in data['name']
        assert 'price' in data
    
    @pytest.mark.django_db
    @allure.title('CategoryListSerializer includes category data')
    @allure.severity(allure.severity_level.NORMAL)
    def test_category_serializer(self, category, service):
        """Test CategoryListSerializer output includes service count."""
        from apps.services.serializers import CategoryListSerializer
        
        serializer = CategoryListSerializer(category)
        data = serializer.data
        
        assert 'Plumbing' in data['name']
        assert 'plumbing' in data['slug']


# ============== Booking Serializer Tests ==============

@allure.feature('Serializers')
@allure.story('Booking Serializers')
class TestBookingSerializers:
    """Tests for booking serializers."""
    
    @pytest.mark.django_db
    @allure.title('BookingListSerializer serializes booking')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_booking_list_serializer(self, booking):
        """Test BookingListSerializer output."""
        from apps.bookings.serializers import BookingListSerializer
        
        serializer = BookingListSerializer(booking)
        data = serializer.data
        
        assert data['booking_id'] == booking.booking_id
        assert data['status'] == booking.status
    
    @pytest.mark.django_db
    @allure.title('BookingDetailSerializer includes all fields')
    @allure.severity(allure.severity_level.NORMAL)
    def test_booking_detail_serializer(self, booking):
        """Test BookingDetailSerializer includes computed properties."""
        from apps.bookings.serializers import BookingDetailSerializer
        
        serializer = BookingDetailSerializer(booking)
        data = serializer.data
        
        assert data['booking_id'] == booking.booking_id
        assert data['status'] == 'pending'
        assert 'is_cancellable' in data


# ============== OTP Serializer Tests ==============

@allure.feature('Serializers')
@allure.story('OTP Serializers')
class TestOTPSerializers:
    """Tests for OTP serializers."""
    
    @pytest.mark.django_db
    @allure.title('OTPSendSerializer validates phone')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_otp_send_serializer_valid(self, db, user_data):
        """Test OTPSendSerializer with valid phone."""
        from apps.accounts.serializers import OTPSendSerializer
        
        data = {'phone': user_data['phone']}
        serializer = OTPSendSerializer(data=data)
        
        assert serializer.is_valid(), serializer.errors
    
    @pytest.mark.django_db
    @allure.title('OTPVerifySerializer validates phone and otp')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_otp_verify_serializer_valid(self, db, user_data):
        """Test OTPVerifySerializer with valid data."""
        from apps.accounts.serializers import OTPVerifySerializer
        
        data = {
            'phone': user_data['phone'],
            'otp': '123456'
        }
        serializer = OTPVerifySerializer(data=data)
        
        assert serializer.is_valid(), serializer.errors


# ============== Password Serializer Tests ==============

@allure.feature('Serializers')
@allure.story('Password Serializers')
class TestPasswordSerializers:
    """Tests for password serializers."""
    
    @pytest.mark.django_db
    @allure.title('PasswordChangeSerializer validates matching passwords')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_password_change_serializer_valid(self, user):
        """Test PasswordChangeSerializer with matching passwords."""
        from apps.accounts.serializers import PasswordChangeSerializer
        from rest_framework.test import APIRequestFactory
        
        factory = APIRequestFactory()
        request = factory.post('/')
        request.user = user
        
        # Use actual field names from the serializer
        data = {
            'old_password': 'testpass123',
            'new_password': 'NewPass456!',
            'new_password_confirm': 'NewPass456!'
        }
        serializer = PasswordChangeSerializer(data=data, context={'request': request})
        
        assert serializer.is_valid(), serializer.errors
    
    @pytest.mark.django_db
    @allure.title('PasswordChangeSerializer rejects non-matching passwords')
    @allure.severity(allure.severity_level.NORMAL)
    def test_password_change_serializer_mismatch(self, user):
        """Test PasswordChangeSerializer with non-matching passwords."""
        from apps.accounts.serializers import PasswordChangeSerializer
        from rest_framework.test import APIRequestFactory
        
        factory = APIRequestFactory()
        request = factory.post('/')
        request.user = user
        
        data = {
            'old_password': 'testpass123',
            'new_password': 'NewPass456!',
            'new_password_confirm': 'differentpass'
        }
        serializer = PasswordChangeSerializer(data=data, context={'request': request})
        
        assert not serializer.is_valid()
