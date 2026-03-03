"""
Views for the accounts app.
"""
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework import status, generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from apps.core.permissions import IsUser, IsProfessional, IsOwnerOrAdmin
from apps.core.exceptions import OTPExpiredError, OTPInvalidError
from apps.core.utils import generate_otp

from .models import Professional, OTP
from .serializers import (
    UserRegistrationSerializer,
    UserSerializer,
    UserUpdateSerializer,
    ProfessionalSerializer,
    ProfessionalUpdateSerializer,
    ProfessionalSkillsSerializer,
    CustomTokenObtainPairSerializer,
    PhoneLoginSerializer,
    OTPSendSerializer,
    OTPVerifySerializer,
    FirebaseAuthSerializer,
    PasswordChangeSerializer,
    CurrentUserSerializer
)
from .firebase_auth import verify_firebase_token

User = get_user_model()


# ============== Authentication Views ==============

class RegisterView(generics.CreateAPIView):
    """User registration endpoint - sends OTP for verification."""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # User is not verified yet
        user.is_phone_verified = False
        user.is_active = False  # Account inactive until OTP verified
        user.save(update_fields=['is_phone_verified', 'is_active'])
        
        # Generate and save OTP
        otp_code = generate_otp()
        expires_at = timezone.now() + timedelta(minutes=10)
        
        OTP.objects.create(
            phone=user.phone,
            otp=otp_code,
            expires_at=expires_at
        )
        
        # TODO: Send OTP via SMS in production
        # For development, return OTP in response
        
        return Response({
            'success': True,
            'message': 'Registration initiated. Please verify OTP to complete.',
            'data': {
                'phone': user.phone,
                'role': user.role,
                'expires_in_seconds': 600,
                # Remove this in production:
                'otp_debug': otp_code
            }
        }, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    """JWT token login endpoint."""
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]


class PhoneLoginView(APIView):
    """Phone/password login endpoint."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PhoneLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        phone = serializer.validated_data['phone']
        password = serializer.validated_data['password']
        
        try:
            user = User.objects.get(phone=phone)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Invalid phone or password'}
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        if not user.check_password(password):
            return Response({
                'success': False,
                'error': {'message': 'Invalid phone or password'}
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        if not user.is_active:
            return Response({
                'success': False,
                'error': {'message': 'Account is disabled'}
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'success': True,
            'data': {
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }
        })


class FirebaseAuthView(APIView):
    """
    Firebase token authentication endpoint.
    Creates/updates user based on Firebase token.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = FirebaseAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        firebase_token = serializer.validated_data['firebase_token']
        role = serializer.validated_data.get('role', 'user')
        
        # Verify Firebase token
        decoded_token = verify_firebase_token(firebase_token)
        if not decoded_token:
            return Response({
                'success': False,
                'error': {'message': 'Invalid Firebase token'}
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        firebase_uid = decoded_token.get('uid')
        phone = decoded_token.get('phone_number')
        email = decoded_token.get('email')
        
        # Get or create user
        user, created = User.objects.get_or_create(
            firebase_uid=firebase_uid,
            defaults={
                'phone': phone or f'firebase_{firebase_uid[:10]}',
                'email': email,
                'role': role,
                'is_phone_verified': bool(phone),
            }
        )
        
        if created and role == 'professional':
            Professional.objects.create(user=user)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'success': True,
            'message': 'Login successful' if not created else 'Registration successful',
            'data': {
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                },
                'is_new_user': created
            }
        }, status=status.HTTP_200_OK if not created else status.HTTP_201_CREATED)


# ============== OTP Views ==============

class OTPSendView(APIView):
    """Send OTP to phone number."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = OTPSendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        phone = serializer.validated_data['phone']
        
        # Generate OTP
        otp_code = generate_otp()
        expires_at = timezone.now() + timedelta(minutes=10)
        
        # Save OTP
        OTP.objects.create(
            phone=phone,
            otp=otp_code,
            expires_at=expires_at
        )
        
        # TODO: Send OTP via Firebase/SMS service
        # For development, return OTP in response
        # In production, remove this and send via SMS
        
        return Response({
            'success': True,
            'message': 'OTP sent successfully',
            'data': {
                'expires_in_seconds': 600,
                # Remove this in production:
                'otp_debug': otp_code if True else None  # Set to False in prod
            }
        })


class OTPVerifyView(APIView):
    """Verify OTP and complete registration/authentication."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        phone = serializer.validated_data['phone']
        otp_code = serializer.validated_data['otp']
        
        # Find OTP
        try:
            otp = OTP.objects.filter(
                phone=phone,
                is_used=False
            ).latest('created_at')
        except OTP.DoesNotExist:
            raise OTPInvalidError()
        
        # Check expiry
        if timezone.now() > otp.expires_at:
            raise OTPExpiredError()
        
        # Verify OTP
        if otp.otp != otp_code:
            raise OTPInvalidError()
        
        # Mark OTP as used
        otp.is_used = True
        otp.save()
        
        # Get user (should exist from registration)
        try:
            user = User.objects.get(phone=phone)
            is_new_user = not user.is_active  # Was inactive = new registration
        except User.DoesNotExist:
            # Create user if somehow doesn't exist (edge case)
            user = User.objects.create(phone=phone, is_phone_verified=True, is_active=True)
            is_new_user = True
        
        # Activate user and mark phone as verified
        user.is_phone_verified = True
        user.is_active = True
        user.save(update_fields=['is_phone_verified', 'is_active'])
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'success': True,
            'message': 'Phone verified successfully. Registration complete.',
            'data': {
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                },
                'is_new_user': is_new_user
            }
        })


# ============== User Views ==============

class CurrentUserView(generics.RetrieveUpdateAPIView):
    """Get or update current user profile."""
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return UserUpdateSerializer
        return CurrentUserSerializer

    def get_object(self):
        return self.request.user

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'success': True,
            'message': 'Profile updated successfully',
            'data': UserSerializer(instance).data
        })


class PasswordChangeView(APIView):
    """Change password for authenticated user."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        
        return Response({
            'success': True,
            'message': 'Password changed successfully'
        })


# ============== Professional Views ==============

class CurrentProfessionalView(generics.RetrieveUpdateAPIView):
    """Get or update current professional profile."""
    permission_classes = [permissions.IsAuthenticated, IsProfessional]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return ProfessionalUpdateSerializer
        return ProfessionalSerializer

    def get_object(self):
        return self.request.user.professional_profile

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'success': True,
            'message': 'Professional profile updated successfully',
            'data': ProfessionalSerializer(instance).data
        })


class ProfessionalDetailView(generics.RetrieveAPIView):
    """Get professional details by ID (public)."""
    queryset = Professional.objects.filter(is_verified=True)
    serializer_class = ProfessionalSerializer
    permission_classes = [permissions.AllowAny]


class ProfessionalSkillsView(APIView):
    """Add or remove skills for professional."""
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def post(self, request):
        """Add skills to professional profile."""
        serializer = ProfessionalSkillsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        professional = request.user.professional_profile
        skill_ids = serializer.validated_data['skill_ids']
        
        from apps.services.models import Service
        services = Service.objects.filter(id__in=skill_ids, is_active=True)
        professional.skills.add(*services)
        
        return Response({
            'success': True,
            'message': 'Skills added successfully',
            'data': ProfessionalSerializer(professional).data
        })

    def delete(self, request):
        """Remove skills from professional profile."""
        serializer = ProfessionalSkillsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        professional = request.user.professional_profile
        skill_ids = serializer.validated_data['skill_ids']
        
        professional.skills.remove(*skill_ids)
        
        return Response({
            'success': True,
            'message': 'Skills removed successfully',
            'data': ProfessionalSerializer(professional).data
        })


class ProfessionalAvailabilityView(APIView):
    """Toggle professional availability."""
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def post(self, request):
        professional = request.user.professional_profile
        is_available = request.data.get('is_available')
        
        if is_available is not None:
            professional.is_available = is_available
            professional.save(update_fields=['is_available'])
        
        return Response({
            'success': True,
            'message': f"Availability set to {'available' if professional.is_available else 'unavailable'}",
            'data': {'is_available': professional.is_available}
        })


# ============== Admin Views ==============

class AdminProfessionalListView(generics.ListAPIView):
    """List all professionals (Admin only)."""
    from apps.core.permissions import IsAdmin
    queryset = Professional.objects.all().select_related('user')
    serializer_class = ProfessionalSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        
        # Optional filters
        is_verified = request.query_params.get('is_verified')
        is_available = request.query_params.get('is_available')
        
        if is_verified is not None:
            queryset = queryset.filter(is_verified=is_verified.lower() == 'true')
        if is_available is not None:
            queryset = queryset.filter(is_available=is_available.lower() == 'true')
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'count': queryset.count(),
            'data': serializer.data
        })

class ChangePasswordView(APIView):
    """Change password for authenticated users."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        from .serializers import PasswordChangeSerializer
        
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        # Update password
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password'])
        
        return Response({
            'success': True,
            'message': 'Password changed successfully'
        })


class AdminStatsView(APIView):
    """Admin dashboard statistics — counts of users, professionals, services, categories."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not request.user.role == 'admin':
            return Response({'success': False, 'error': 'Admin only'}, status=status.HTTP_403_FORBIDDEN)

        from apps.services.models import Category, Service

        total_users = User.objects.filter(role='user').count()
        total_professionals = User.objects.filter(role='professional').count()
        total_services = Service.objects.count()
        total_categories = Category.objects.count()
        total_bookings = 0
        try:
            from apps.bookings.models import Booking
            total_bookings = Booking.objects.count()
        except Exception:
            pass

        return Response({
            'success': True,
            'data': {
                'total_users': total_users,
                'total_professionals': total_professionals,
                'total_services': total_services,
                'total_categories': total_categories,
                'total_bookings': total_bookings,
            }
        })


class AdminUserListView(APIView):
    """List all users with details and gender counts (Admin only)."""
    from apps.core.permissions import IsAdmin
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def get(self, request):
        users = User.objects.filter(role='user').order_by('-created_at')

        # Gender counts
        male_count = users.filter(gender='male').count()
        female_count = users.filter(gender='female').count()
        other_count = users.filter(gender='other').count()
        not_specified = users.filter(gender__isnull=True).count() + users.filter(gender='').count()

        # Serialize user data
        user_list = []
        for u in users:
            user_list.append({
                'id': str(u.id),
                'phone': u.phone,
                'full_name': u.full_name or '',
                'email': u.email or '',
                'gender': u.gender or 'Not specified',
                'is_active': u.is_active,
                'is_phone_verified': u.is_phone_verified,
                'created_at': u.created_at.strftime('%Y-%m-%d %H:%M'),
            })

        return Response({
            'success': True,
            'data': {
                'users': user_list,
                'total': users.count(),
                'gender_counts': {
                    'male': male_count,
                    'female': female_count,
                    'other': other_count,
                    'not_specified': not_specified,
                }
            }
        })
