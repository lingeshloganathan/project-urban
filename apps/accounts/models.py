"""
User and Professional models for the Urban Company Backend.
"""
import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import RegexValidator


class UserManager(BaseUserManager):
    """Custom user manager for User model."""

    def create_user(self, phone, password=None, **extra_fields):
        """Create and save a regular user."""
        if not phone:
            raise ValueError('The phone number must be set')
        
        extra_fields.setdefault('role', 'user')
        user = self.model(phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None, **extra_fields):
        """Create and save a superuser."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(phone, password, **extra_fields)


class User(AbstractUser):
    """
    Custom User model with phone authentication and role-based access.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    ROLE_CHOICES = [
        ('user', 'User'),
        ('professional', 'Professional'),
        ('admin', 'Admin'),
    ]

    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )

    # Override username to make it optional
    username = models.CharField(max_length=150, blank=True, null=True)
    
    # Phone as primary identifier
    phone = models.CharField(
        validators=[phone_regex],
        max_length=17,
        unique=True,
        help_text='Phone number for authentication'
    )
    
    # Role-based access
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='user'
    )
    
    # Email (optional for phone-first auth)
    email = models.EmailField(blank=True, null=True)
    
    # Profile fields
    full_name = models.CharField(max_length=255, blank=True)
    
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, null=True)
    
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    
    # Phone verification
    is_phone_verified = models.BooleanField(default=False)
    
    # Firebase UID for Firebase Authentication
    firebase_uid = models.CharField(max_length=128, blank=True, null=True, unique=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Soft delete
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.phone} ({self.role})'

    def get_full_name(self):
        return self.full_name or self.phone

    def get_short_name(self):
        return self.full_name.split()[0] if self.full_name else self.phone


class Professional(models.Model):
    """
    Professional profile for service providers.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='professional_profile'
    )
    
    # Verification
    is_verified = models.BooleanField(default=False)
    verification_documents = models.JSONField(default=dict, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    
    # Skills - Many-to-Many with Service
    skills = models.ManyToManyField(
        'services.Service',
        blank=True,
        related_name='professionals'
    )

    #profile image
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    
    # Location (stored as lat/lng for simplicity without PostGIS)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    
    # Availability
    is_available = models.BooleanField(default=True)
    availability_radius_km = models.PositiveIntegerField(default=10)
    
    # Stats
    average_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00
    )
    total_jobs_completed = models.PositiveIntegerField(default=0)
    total_earnings = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    
    # Experience
    experience_years = models.PositiveIntegerField(default=0)
    bio = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Professional'
        verbose_name_plural = 'Professionals'
        ordering = ['-average_rating', '-total_jobs_completed']

    def __str__(self):
        return f'{self.user.full_name or self.user.phone} - Professional'

    def update_rating(self, new_rating):
        """Update average rating after a new review."""
        from apps.reviews.models import Review
        reviews = Review.objects.filter(professional=self)
        total = reviews.count()
        if total > 0:
            avg = reviews.aggregate(models.Avg('rating'))['rating__avg']
            self.average_rating = round(avg, 2)
            self.save(update_fields=['average_rating'])


class OTP(models.Model):
    """
    OTP model for phone verification.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone = models.CharField(max_length=17)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()

    class Meta:
        verbose_name = 'OTP'
        verbose_name_plural = 'OTPs'
        ordering = ['-created_at']

    def __str__(self):
        return f'OTP for {self.phone}'
