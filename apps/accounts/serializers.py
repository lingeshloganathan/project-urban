"""
Serializers for the accounts app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Professional, OTP
from .utils import validate_indian_phone

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = ['phone', 'email', 'full_name', 'password', 'password_confirm', 'role', 'profile_image']
        extra_kwargs = {
            'email': {'required': False},
            'full_name': {'required': False},
            'role': {'required': False},
            'profile_image': {'required': False},
        }

    def validate_phone(self, value):
        """Validate phone number format."""
        return validate_indian_phone(value)

    def validate(self, attrs):
        if attrs.get('password') != attrs.get('password_confirm'):
            raise serializers.ValidationError({
                'password_confirm': "Passwords don't match."
            })
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        
        # Create professional profile if role is professional
        if validated_data.get('role') == 'professional':
            Professional.objects.get_or_create(user=user)
        
        return user


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user details."""
    
    class Meta:
        model = User
        fields = [
            'id', 'phone', 'email', 'full_name', 'profile_image',
            'role', 'is_phone_verified', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'phone', 'role', 'is_phone_verified', 'created_at', 'updated_at']

class CurrentUserSerializer(serializers.ModelSerializer):
    """Serializer for current user profile."""

    class Meta:
        model = User
        fields = ['phone', 'email', 'full_name', 'profile_image', 'role', 'is_phone_verified', 'created_at', 'updated_at']

class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile."""
    
    class Meta:
        model = User
        fields = ['email', 'full_name', 'profile_image']


class ProfessionalSerializer(serializers.ModelSerializer):
    """Serializer for professional details."""
    user = UserSerializer(read_only=True)
    skills = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = Professional
        fields = [
            'id', 'user', 'is_verified', 'skills', 'profile_image','latitude', 'longitude',
            'address', 'city', 'is_available', 'availability_radius_km',
            'average_rating', 'total_jobs_completed', 'experience_years',
            'bio', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'profile_image', 'is_verified', 'average_rating', 'total_jobs_completed',
            'created_at', 'updated_at'
        ]


class ProfessionalUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating professional profile."""
    
    class Meta:
        model = Professional
        fields = [
            'profile_image', 'latitude', 'longitude', 'address', 'city',
            'is_available', 'availability_radius_km',
            'experience_years', 'bio'
        ]


class ProfessionalSkillsSerializer(serializers.Serializer):
    """Serializer for adding/removing skills."""
    skill_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1
    )


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT token serializer with additional claims."""
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Add custom claims
        token['phone'] = user.phone
        token['role'] = user.role
        token['full_name'] = user.full_name or ''
        
        return token

    def validate(self, attrs):
        # Use phone as username field
        phone = attrs.get('phone') or attrs.get(self.username_field)
        password = attrs.get('password')

        if phone and password:
            try:
                user = User.objects.get(phone=phone)
            except User.DoesNotExist:
                raise serializers.ValidationError('Invalid phone or password.')

            if not user.check_password(password):
                raise serializers.ValidationError('Invalid phone or password.')

            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')

            attrs[self.username_field] = phone

        return super().validate(attrs)


class PhoneLoginSerializer(serializers.Serializer):
    """Serializer for phone/password login."""
    phone = serializers.CharField(max_length=17)
    password = serializers.CharField(write_only=True)

    def validate_phone(self, value):
        """Validate phone number format."""
        return validate_indian_phone(value)


class OTPSendSerializer(serializers.Serializer):
    """Serializer for sending OTP."""
    phone = serializers.CharField(max_length=17)

    def validate_phone(self, value):
        """Validate phone number format."""
        return validate_indian_phone(value)


class OTPVerifySerializer(serializers.Serializer):
    """Serializer for verifying OTP."""
    phone = serializers.CharField(max_length=17)
    otp = serializers.CharField(max_length=6)

    def validate_phone(self, value):
        """Validate phone number format."""
        return validate_indian_phone(value)


class FirebaseAuthSerializer(serializers.Serializer):
    """Serializer for Firebase token authentication."""
    firebase_token = serializers.CharField()
    role = serializers.ChoiceField(
        choices=['user', 'professional'],
        required=False,
        default='user'
    )


class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for password change."""
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({
                'new_password_confirm': "New passwords don't match."
            })
        return attrs

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect.')
        return value
