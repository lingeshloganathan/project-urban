"""
Admin configuration for the services app.
"""
from django.contrib import admin
from .models import Category, Service


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin configuration for Category model."""
    
    list_display = ['name', 'slug', 'is_active', 'is_featured', 'display_order', 'service_count']
    list_filter = ['is_active', 'is_featured', 'created_at']
    list_editable = ['is_active', 'is_featured', 'display_order']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['display_order', 'name']

    @admin.display(description='Services')
    def service_count(self, obj):
        return obj.services.filter(is_active=True).count()


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    """Admin configuration for Service model."""
    
    list_display = [
        'name', 'category', 'price', 'discounted_price', 
        'duration_minutes', 'is_active', 'is_featured', 'display_order'
    ]
    list_filter = ['category', 'is_active', 'is_featured', 'created_at']
    list_editable = ['price', 'discounted_price', 'is_active', 'is_featured', 'display_order']
    search_fields = ['name', 'description', 'short_description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['category', 'display_order', 'name']
    
    fieldsets = (
        (None, {'fields': ('category', 'name', 'slug')}),
        ('Description', {'fields': ('description', 'short_description')}),
        ('Pricing', {'fields': ('price', 'discounted_price')}),
        ('Duration', {'fields': ('duration_minutes',)}),
        ('Media', {'fields': ('image',)}),
        ('Display', {'fields': ('display_order', 'is_active', 'is_featured')}),
        ('Metadata', {'fields': ('inclusions', 'exclusions')}),
    )
