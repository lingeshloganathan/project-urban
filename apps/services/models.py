"""
Category and Service models for the Urban Company Backend.
"""
import uuid
from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    """
    Service category (e.g., Plumbing, Electrical, Cleaning).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.ImageField(upload_to='categories/icons/', null=True, blank=True)
    image = models.ImageField(upload_to='categories/images/', null=True, blank=True)
    
    # Display order
    display_order = models.PositiveIntegerField(default=0)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['display_order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def service_count(self):
        return self.services.filter(is_active=True).count()


class Service(models.Model):
    """
    Individual service offering (e.g., Tap Repair, AC Service).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='services'
    )
    
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, blank=True)
    description = models.TextField()
    short_description = models.CharField(max_length=255, blank=True)
    
    # Pricing
    price = models.DecimalField(max_digits=8, decimal_places=2)
    discounted_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True
    )
    
    # Duration
    duration_minutes = models.PositiveIntegerField(
        default=60,
        help_text='Estimated service duration in minutes'
    )
    
    # Media
    image = models.ImageField(upload_to='services/images/', null=True, blank=True)
    
    # Display
    display_order = models.PositiveIntegerField(default=0)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    
    # Metadata
    inclusions = models.JSONField(
        default=list,
        blank=True,
        help_text='List of what is included in the service'
    )
    exclusions = models.JSONField(
        default=list,
        blank=True,
        help_text='List of what is not included'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Service'
        verbose_name_plural = 'Services'
        ordering = ['category', 'display_order', 'name']
        unique_together = ['category', 'slug']

    def __str__(self):
        return f'{self.name} ({self.category.name})'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def effective_price(self):
        """Return discounted price if available, else regular price."""
        return self.discounted_price if self.discounted_price else self.price

    @property
    def discount_percentage(self):
        """Calculate discount percentage."""
        if self.discounted_price and self.discounted_price < self.price:
            discount = ((self.price - self.discounted_price) / self.price) * 100
            return round(discount, 0)
        return 0

    @property
    def professional_count(self):
        """Number of professionals offering this service."""
        return self.professionals.filter(is_verified=True, is_available=True).count()
