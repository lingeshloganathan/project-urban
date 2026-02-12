"""
Views for the services app.
"""
from rest_framework import generics, permissions, filters, status
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from apps.core.permissions import IsAdmin
from .models import Category, Service
from .serializers import (
    CategoryListSerializer,
    CategoryDetailSerializer,
    ServiceListSerializer,
    ServiceDetailSerializer,
    CategoryAdminSerializer,
    ServiceAdminSerializer,
)


class CategoryListView(generics.ListAPIView):
    """List all active categories."""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategoryListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['display_order', 'name', 'created_at']
    ordering = ['display_order', 'name']

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        
        # Separate featured categories
        featured = queryset.filter(is_featured=True)
        regular = queryset.filter(is_featured=False)
        
        return super().list(request, *args, **kwargs)


class CategoryDetailView(generics.RetrieveAPIView):
    """Get category details with its services."""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategoryDetailSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = super().get_queryset()
        # Prefetch active services
        return queryset.prefetch_related(
            'services'
        )


class ServiceListView(generics.ListAPIView):
    """List all active services with filtering."""
    queryset = Service.objects.filter(is_active=True).select_related('category')
    serializer_class = ServiceListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'category__slug', 'is_featured']
    search_fields = ['name', 'description', 'short_description']
    ordering_fields = ['price', 'display_order', 'name', 'created_at']
    ordering = ['display_order', 'name']


class ServiceDetailView(generics.RetrieveAPIView):
    """Get service details."""
    queryset = Service.objects.filter(is_active=True).select_related('category')
    serializer_class = ServiceDetailSerializer
    permission_classes = [permissions.AllowAny]


class FeaturedServicesView(generics.ListAPIView):
    """List featured services."""
    queryset = Service.objects.filter(is_active=True, is_featured=True).select_related('category')
    serializer_class = ServiceListSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None  # Return all featured services


class FeaturedCategoriesView(generics.ListAPIView):
    """List featured categories."""
    queryset = Category.objects.filter(is_active=True, is_featured=True)
    serializer_class = CategoryListSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None  # Return all featured categories


class ServicesByCategoryView(generics.ListAPIView):
    """List services by category ID."""
    serializer_class = ServiceListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        category_id = self.kwargs.get('category_id')
        return Service.objects.filter(
            is_active=True,
            category__id=category_id,
            category__is_active=True
        ).select_related('category')


# ============== Admin Views ==============

class CategoryCreateView(generics.CreateAPIView):
    """Create a new category (Admin only)."""
    queryset = Category.objects.all()
    serializer_class = CategoryAdminSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = serializer.save()
        return Response({
            'success': True,
            'message': 'Category created successfully',
            'data': CategoryAdminSerializer(category).data
        }, status=status.HTTP_201_CREATED)


class CategoryUpdateView(generics.UpdateAPIView):
    """Update a category (Admin only)."""
    queryset = Category.objects.all()
    serializer_class = CategoryAdminSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response({
            'success': True,
            'message': 'Category updated successfully',
            'data': serializer.data
        }, status=status.HTTP_200_OK)


class CategoryDeleteView(generics.DestroyAPIView):
    """Delete a category (Admin only)."""
    queryset = Category.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({
            'success': True,
            'message': 'Category deleted successfully'
        }, status=status.HTTP_200_OK)


class ServiceCreateView(generics.CreateAPIView):
    """Create a new service (Admin only)."""
    queryset = Service.objects.all()
    serializer_class = ServiceAdminSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = serializer.save()
        return Response({
            'success': True,
            'message': 'Service created successfully',
            'data': ServiceAdminSerializer(service).data
        }, status=status.HTTP_201_CREATED)


class ServiceUpdateView(generics.UpdateAPIView):
    """Update a service (Admin only)."""
    queryset = Service.objects.all()
    serializer_class = ServiceAdminSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response({
            'success': True,
            'message': 'Service updated successfully',
            'data': serializer.data
        }, status=status.HTTP_200_OK)


class ServiceDeleteView(generics.DestroyAPIView):
    """Delete a service (Admin only)."""
    queryset = Service.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({
            'success': True,
            'message': 'Service deleted successfully'
        }, status=status.HTTP_200_OK)

