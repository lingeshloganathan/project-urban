"""
Model tests for Urban Company Backend.

Tests cover:
- User model and UserManager
- Professional model
- OTP model
- Category model
- Service model
- Booking model
- Review model
"""
import pytest
import allure
from datetime import timedelta
from decimal import Decimal
from django.utils import timezone
from django.core.exceptions import ValidationError


# ============== User Model Tests ==============

@allure.feature('Accounts')
@allure.story('User Model')
class TestUserModel:
    """Tests for User model."""
    
    @pytest.mark.django_db
    @allure.title('Create user with phone number')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_user(self, create_user):
        """Test creating a regular user."""
        user = create_user(full_name='New User')
        
        assert user.phone.startswith('+91')
        assert user.full_name == 'New User'
        assert user.role == 'user'
        assert user.is_active is True
        assert user.is_staff is False
        assert user.is_superuser is False
    
    @pytest.mark.django_db
    @allure.title('Create superuser')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_superuser(self, db):
        """Test creating a superuser."""
        from apps.accounts.models import User
        import uuid
        
        phone = f'+91{uuid.uuid4().int % 10000000000:010d}'
        superuser = User.objects.create_superuser(
            phone=phone,
            password='superpass123'
        )
        
        assert superuser.is_staff is True
        assert superuser.is_superuser is True
        assert superuser.role == 'admin'
    
    @pytest.mark.django_db
    @allure.title('User without phone raises error')
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_user_without_phone_raises_error(self, db):
        """Test that creating a user without phone raises ValueError."""
        from apps.accounts.models import User
        
        with pytest.raises(ValueError, match='phone number must be set'):
            User.objects.create_user(phone='', password='test123')
    
    @pytest.mark.django_db
    @allure.title('User string representation')
    @allure.severity(allure.severity_level.MINOR)
    def test_user_str(self, user):
        """Test user string representation."""
        str_repr = str(user)
        assert user.phone in str_repr
        assert 'user' in str_repr
    
    @pytest.mark.django_db
    @allure.title('Get full name returns name or phone')
    @allure.severity(allure.severity_level.MINOR)
    def test_get_full_name(self, user):
        """Test get_full_name method."""
        assert user.get_full_name() == 'Test User'
        
        user.full_name = ''
        user.save()
        assert user.get_full_name() == user.phone


# ============== Professional Model Tests ==============

@allure.feature('Accounts')
@allure.story('Professional Model')
class TestProfessionalModel:
    """Tests for Professional model."""
    
    @pytest.mark.django_db
    @allure.title('Create professional profile')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_professional(self, professional):
        """Test creating a professional profile."""
        assert professional.is_verified is True
        assert professional.is_available is True
        assert professional.experience_years == 5
        assert professional.average_rating == Decimal('0.00')
        assert professional.total_jobs_completed == 0
    
    @pytest.mark.django_db
    @allure.title('Professional string representation')
    @allure.severity(allure.severity_level.MINOR)
    def test_professional_str(self, professional):
        """Test professional string representation."""
        assert 'Professional' in str(professional)


# ============== OTP Model Tests ==============

@allure.feature('Accounts')
@allure.story('OTP Model')
class TestOTPModel:
    """Tests for OTP model."""
    
    @pytest.mark.django_db
    @allure.title('Create OTP')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_otp(self, otp, user):
        """Test creating an OTP."""
        assert otp.phone == user.phone
        assert otp.otp == '123456'
        assert otp.is_used is False
        assert otp.expires_at > timezone.now()
    
    @pytest.mark.django_db
    @allure.title('OTP string representation')
    @allure.severity(allure.severity_level.MINOR)
    def test_otp_str(self, otp, user):
        """Test OTP string representation."""
        str_repr = str(otp)
        assert user.phone in str_repr or 'OTP' in str_repr


# ============== Category Model Tests ==============

@allure.feature('Services')
@allure.story('Category Model')
class TestCategoryModel:
    """Tests for Category model."""
    
    @pytest.mark.django_db
    @allure.title('Create category')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_category(self, category):
        """Test creating a category."""
        assert category.name.startswith('Plumbing')
        assert category.slug.startswith('plumbing')
        assert category.is_active is True
    
    @pytest.mark.django_db
    @allure.title('Category auto generates slug')
    @allure.severity(allure.severity_level.NORMAL)
    def test_category_auto_slug(self, db):
        """Test category auto-generates slug from name."""
        from apps.services.models import Category
        import uuid
        
        unique_name = f'Electrical Services {uuid.uuid4().hex[:6]}'
        category = Category.objects.create(
            name=unique_name,
            description='All electrical work'
        )
        
        assert 'electrical-services' in category.slug
    
    @pytest.mark.django_db
    @allure.title('Category string representation')
    @allure.severity(allure.severity_level.MINOR)
    def test_category_str(self, category):
        """Test category string representation."""
        assert 'Plumbing' in str(category)
    
    @pytest.mark.django_db
    @allure.title('Category service count property')
    @allure.severity(allure.severity_level.NORMAL)
    def test_category_service_count(self, category, service):
        """Test service_count property."""
        assert category.service_count == 1


# ============== Service Model Tests ==============

@allure.feature('Services')
@allure.story('Service Model')
class TestServiceModel:
    """Tests for Service model."""
    
    @pytest.mark.django_db
    @allure.title('Create service')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_service(self, service):
        """Test creating a service."""
        assert 'Tap Repair' in service.name
        assert 'tap-repair' in service.slug
        assert service.price == Decimal('500.00')
        assert service.duration_minutes == 60
        assert service.is_active is True
    
    @pytest.mark.django_db
    @allure.title('Service effective price without discount')
    @allure.severity(allure.severity_level.NORMAL)
    def test_effective_price_no_discount(self, service):
        """Test effective_price returns regular price when no discount."""
        assert service.effective_price == Decimal('500.00')
    
    @pytest.mark.django_db
    @allure.title('Service effective price with discount')
    @allure.severity(allure.severity_level.NORMAL)
    def test_effective_price_with_discount(self, service):
        """Test effective_price returns discounted price when available."""
        service.discounted_price = Decimal('400.00')
        service.save()
        
        assert service.effective_price == Decimal('400.00')
    
    @pytest.mark.django_db
    @allure.title('Service discount percentage calculation')
    @allure.severity(allure.severity_level.NORMAL)
    def test_discount_percentage(self, service):
        """Test discount_percentage calculation."""
        service.discounted_price = Decimal('400.00')
        service.save()
        
        assert service.discount_percentage == 20


# ============== Booking Model Tests ==============

@allure.feature('Bookings')
@allure.story('Booking Model')
class TestBookingModel:
    """Tests for Booking model."""
    
    @pytest.mark.django_db
    @allure.title('Create booking')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_booking(self, booking):
        """Test creating a booking."""
        assert booking.status == 'pending'
        assert booking.booking_id is not None
        assert booking.booking_id != ''
        assert booking.service_price == Decimal('500.00')
    
    @pytest.mark.django_db
    @allure.title('Booking generates unique ID')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_booking_generates_unique_id(self, booking):
        """Test booking auto-generates a unique booking_id."""
        assert len(booking.booking_id) > 0
    
    @pytest.mark.django_db
    @allure.title('Booking is cancellable check')
    @allure.severity(allure.severity_level.NORMAL)
    def test_is_cancellable(self, booking):
        """Test is_cancellable property."""
        assert booking.is_cancellable is True
        
        booking.status = 'completed'
        assert booking.is_cancellable is False
    
    @pytest.mark.django_db
    @allure.title('Booking is completable check')
    @allure.severity(allure.severity_level.NORMAL)
    def test_is_completable(self, booking):
        """Test is_completable property."""
        assert booking.is_completable is False
        
        booking.status = 'in_progress'
        assert booking.is_completable is True
    
    @pytest.mark.django_db
    @allure.title('Booking status transition validation')
    @allure.severity(allure.severity_level.NORMAL)
    def test_can_transition_to(self, booking):
        """Test valid status transitions."""
        # From pending
        assert booking.can_transition_to('searching') is True
        assert booking.can_transition_to('cancelled') is True
        assert booking.can_transition_to('completed') is False
        
        # From in_progress
        booking.status = 'in_progress'
        assert booking.can_transition_to('completed') is True
        assert booking.can_transition_to('pending') is False


# ============== Review Model Tests ==============

@allure.feature('Reviews')
@allure.story('Review Model')
class TestReviewModel:
    """Tests for Review model."""
    
    @pytest.mark.django_db
    @allure.title('Create review')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_review(self, booking):
        """Test creating a review."""
        from apps.reviews.models import Review
        
        booking.status = 'completed'
        booking.save()
        
        review = Review.objects.create(
            booking=booking,
            user=booking.user,
            professional=booking.professional,
            rating=5,
            comment='Excellent service!'
        )
        
        assert review.rating == 5
        assert review.comment == 'Excellent service!'
        assert review.is_approved is True
    
    @pytest.mark.django_db
    @allure.title('Review rating validation - min value')
    @allure.severity(allure.severity_level.NORMAL)
    def test_review_rating_min_validation(self, booking):
        """Test review rating minimum validation."""
        from apps.reviews.models import Review
        
        booking.status = 'completed'
        booking.save()
        
        review = Review(
            booking=booking,
            user=booking.user,
            professional=booking.professional,
            rating=0,  # Invalid - below minimum
            comment='Test'
        )
        
        with pytest.raises(ValidationError):
            review.full_clean()
    
    @pytest.mark.django_db
    @allure.title('Review rating validation - max value')
    @allure.severity(allure.severity_level.NORMAL)
    def test_review_rating_max_validation(self, booking):
        """Test review rating maximum validation."""
        from apps.reviews.models import Review
        
        booking.status = 'completed'
        booking.save()
        
        review = Review(
            booking=booking,
            user=booking.user,
            professional=booking.professional,
            rating=6,  # Invalid - above maximum
            comment='Test'
        )
        
        with pytest.raises(ValidationError):
            review.full_clean()
