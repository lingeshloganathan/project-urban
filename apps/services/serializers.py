"""
Serializers for the services app.
"""
from rest_framework import serializers
from .models import Category, Service


class ServiceListSerializer(serializers.ModelSerializer):
    """Serializer for service list view."""
    category_name = serializers.CharField(source='category.name', read_only=True)
    effective_price = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        read_only=True
    )
    discount_percentage = serializers.IntegerField(read_only=True)

    class Meta:
        model = Service
        fields = [
            'id', 'name', 'slug', 'short_description', 'price',
            'discounted_price', 'effective_price', 'discount_percentage',
            'duration_minutes', 'image', 'is_featured', 'category_name'
        ]


class ServiceDetailSerializer(serializers.ModelSerializer):
    """Serializer for service detail view."""
    category = serializers.StringRelatedField()
    effective_price = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        read_only=True
    )
    discount_percentage = serializers.IntegerField(read_only=True)
    professional_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Service
        fields = [
            'id', 'name', 'slug', 'description', 'short_description',
            'price', 'discounted_price', 'effective_price', 'discount_percentage',
            'duration_minutes', 'image', 'is_featured', 'inclusions', 'exclusions',
            'category', 'professional_count', 'created_at'
        ]


class CategoryListSerializer(serializers.ModelSerializer):
    """Serializer for category list view."""
    service_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'icon', 'image',
            'is_featured', 'service_count'
        ]


class CategoryDetailSerializer(serializers.ModelSerializer):
    """Serializer for category detail view with services."""
    services = ServiceListSerializer(many=True, read_only=True)
    service_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'icon', 'image',
            'is_featured', 'service_count', 'services'
        ]


class ServiceAdminSerializer(serializers.ModelSerializer):
    """Serializer for admin service management."""

    class Meta:
        model = Service
        fields = '__all__'


class CategoryAdminSerializer(serializers.ModelSerializer):
    """Serializer for admin category management."""

    class Meta:
        model = Category
        fields = '__all__'
