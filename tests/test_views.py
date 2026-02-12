"""
API View tests for Urban Company Backend.

Tests cover:
- User registration
- OTP send/verify
- Phone login
- Current user operations
- Professional profile operations
- Password change
"""
import pytest
import allure
from rest_framework import status


# ============== Registration Tests ==============

@allure.feature('Authentication')
@allure.story('User Registration')
class TestRegistrationView:
    """Tests for user registration endpoint."""
    
    @pytest.mark.django_db
    @allure.title('Register new user successfully')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_register_user_success(self, api_client, user_data):
        """Test successful user registration."""
        # Add password_confirm field required by serializer
        user_data['password_confirm'] = user_data['password']
        response = api_client.post('/api/v1/auth/register/', user_data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['success'] is True
        assert 'otp_debug' in response.data['data']
    
    @pytest.mark.django_db
    @allure.title('Register user without phone fails')
    @allure.severity(allure.severity_level.NORMAL)
    def test_register_user_without_phone(self, api_client):
        """Test registration fails without phone number."""
        data = {'password': 'test123', 'password_confirm': 'test123', 'full_name': 'Test'}
        response = api_client.post('/api/v1/auth/register/', data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    @pytest.mark.django_db
    @allure.title('Register professional user')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_register_professional(self, api_client, professional_data):
        """Test professional user registration."""
        # Add password_confirm field required by serializer
        professional_data['password_confirm'] = professional_data['password']
        response = api_client.post('/api/v1/auth/register/', professional_data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['data']['role'] == 'professional'


# ============== OTP Tests ==============

@allure.feature('Authentication')
@allure.story('OTP Verification')
class TestOTPViews:
    """Tests for OTP endpoints."""
    
    @pytest.mark.django_db
    @allure.title('Send OTP successfully')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_send_otp(self, api_client, user_data):
        """Test sending OTP to phone."""
        data = {'phone': user_data['phone']}
        response = api_client.post('/api/v1/auth/otp/send/', data, format='json')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
        assert 'expires_in_seconds' in response.data['data']
    
    @pytest.mark.django_db
    @allure.title('Verify OTP successfully')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_verify_otp(self, api_client, otp, user):
        """Test verifying OTP."""
        data = {
            'phone': user.phone,
            'otp': otp.otp
        }
        response = api_client.post('/api/v1/auth/otp/verify/', data, format='json')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
        assert 'tokens' in response.data['data']
    
    @pytest.mark.django_db
    @allure.title('Verify invalid OTP fails')
    @allure.severity(allure.severity_level.NORMAL)
    def test_verify_invalid_otp(self, api_client, otp, user):
        """Test verifying with wrong OTP fails."""
        data = {
            'phone': user.phone,
            'otp': '000000'  # Wrong OTP
        }
        response = api_client.post('/api/v1/auth/otp/verify/', data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST


# ============== Login Tests ==============

@allure.feature('Authentication')
@allure.story('User Login')
class TestLoginViews:
    """Tests for login endpoints."""
    
    @pytest.mark.django_db
    @allure.title('Phone login successful')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_phone_login_success(self, api_client, user):
        """Test successful phone/password login."""
        data = {
            'phone': user.phone,
            'password': 'testpass123'
        }
        response = api_client.post('/api/v1/auth/login/phone/', data, format='json')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
        assert 'tokens' in response.data['data']
        assert 'access' in response.data['data']['tokens']
        assert 'refresh' in response.data['data']['tokens']
    
    @pytest.mark.django_db
    @allure.title('Phone login with wrong password fails')
    @allure.severity(allure.severity_level.NORMAL)
    def test_phone_login_wrong_password(self, api_client, user):
        """Test login with wrong password fails."""
        data = {
            'phone': user.phone,
            'password': 'wrongpassword'
        }
        response = api_client.post('/api/v1/auth/login/phone/', data, format='json')
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    @pytest.mark.django_db
    @allure.title('Phone login with non-existent user fails')
    @allure.severity(allure.severity_level.NORMAL)
    def test_phone_login_nonexistent_user(self, api_client):
        """Test login with non-existent phone number fails."""
        data = {
            'phone': '+919999999999',
            'password': 'somepass'
        }
        response = api_client.post('/api/v1/auth/login/phone/', data, format='json')
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# ============== Current User Tests ==============

@allure.feature('User Profile')
@allure.story('Current User Operations')
class TestCurrentUserView:
    """Tests for current user endpoint."""
    
    @pytest.mark.django_db
    @allure.title('Get current user profile')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_current_user(self, authenticated_client, user):
        """Test getting current user profile."""
        response = authenticated_client.get('/api/v1/users/me/')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
        assert response.data['data']['phone'] == user.phone
    
    @pytest.mark.django_db
    @allure.title('Get current user without auth fails')
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_current_user_unauthenticated(self, api_client):
        """Test getting current user without authentication fails."""
        response = api_client.get('/api/v1/users/me/')
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    @pytest.mark.django_db
    @allure.title('Update current user profile')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_update_current_user(self, authenticated_client, user):
        """Test updating current user profile."""
        data = {'full_name': 'Updated Name'}
        response = authenticated_client.patch('/api/v1/users/me/', data, format='json')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
        
        user.refresh_from_db()
        assert user.full_name == 'Updated Name'


# ============== Professional Profile Tests ==============

@allure.feature('Professional')
@allure.story('Professional Profile')
class TestProfessionalViews:
    """Tests for professional endpoints."""
    
    @pytest.mark.django_db
    @allure.title('Get professional profile')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_professional_profile(self, professional_client, professional):
        """Test getting professional profile."""
        response = professional_client.get('/api/v1/professionals/me/')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
    
    @pytest.mark.django_db
    @allure.title('Regular user cannot access professional profile')
    @allure.severity(allure.severity_level.NORMAL)
    def test_regular_user_cannot_access_professional_profile(self, authenticated_client):
        """Test regular user cannot access professional endpoints."""
        response = authenticated_client.get('/api/v1/professionals/me/')
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    @pytest.mark.django_db
    @allure.title('Toggle professional availability')
    @allure.severity(allure.severity_level.NORMAL)
    def test_toggle_availability(self, professional_client, professional):
        """Test toggling professional availability."""
        data = {'is_available': False}
        response = professional_client.post('/api/v1/professionals/me/availability/', data, format='json')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['data']['is_available'] is False


# ============== Password Change Tests ==============

@allure.feature('User Profile')
@allure.story('Password Management')
class TestPasswordChangeView:
    """Tests for password change endpoint."""
    
    @pytest.mark.django_db
    @allure.title('Change password successfully')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_change_password_success(self, authenticated_client, user):
        """Test changing password successfully."""
        # Use actual field names from PasswordChangeSerializer
        data = {
            'old_password': 'testpass123',
            'new_password': 'NewPass456!',
            'new_password_confirm': 'NewPass456!'
        }
        response = authenticated_client.post('/api/v1/auth/password/change/', data, format='json')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
        
        # Verify new password works
        user.refresh_from_db()
        assert user.check_password('NewPass456!')
    
    @pytest.mark.django_db
    @allure.title('Change password with wrong current password fails')
    @allure.severity(allure.severity_level.NORMAL)
    def test_change_password_wrong_current(self, authenticated_client):
        """Test changing password with wrong current password fails."""
        data = {
            'old_password': 'wrongpassword',
            'new_password': 'NewPass456!',
            'new_password_confirm': 'NewPass456!'
        }
        response = authenticated_client.post('/api/v1/auth/password/change/', data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST


# ============== Admin Professional List Tests ==============

@allure.feature('Admin')
@allure.story('Professional Management')
class TestAdminProfessionalListView:
    """Tests for admin professional list endpoint."""
    
    @pytest.mark.django_db
    @allure.title('Admin can list all professionals')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_admin_list_professionals(self, admin_client, professional):
        """Test admin can list all professionals."""
        response = admin_client.get('/api/v1/professionals/admin/all/')
        
        assert response.status_code == status.HTTP_200_OK
        # Response can be paginated or direct - handle both formats
        if 'count' in response.data:
            assert response.data['count'] >= 1
        elif 'results' in response.data:
            assert len(response.data['results']) >= 1
        else:
            # Direct data response
            assert len(response.data.get('data', response.data)) >= 1
    
    @pytest.mark.django_db
    @allure.title('Admin can filter professionals by verification')
    @allure.severity(allure.severity_level.NORMAL)
    def test_admin_filter_by_verified(self, admin_client, professional):
        """Test admin can filter professionals by verification status."""
        response = admin_client.get('/api/v1/professionals/admin/all/?is_verified=true')
        
        assert response.status_code == status.HTTP_200_OK
        # Get data from response - handle different response formats
        data = response.data.get('data', response.data.get('results', response.data))
        if isinstance(data, list):
            for prof in data:
                assert prof.get('is_verified') is True
    
    @pytest.mark.django_db
    @allure.title('Regular user cannot access admin list')
    @allure.severity(allure.severity_level.NORMAL)
    def test_regular_user_cannot_access_admin_list(self, authenticated_client):
        """Test regular user cannot access admin endpoints."""
        response = authenticated_client.get('/api/v1/professionals/admin/all/')
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
