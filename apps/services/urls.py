"""
URL patterns for the services app.
"""
from django.urls import path
from .views import (
    CategoryListView,
    CategoryDetailView,
    ServiceListView,
    ServiceDetailView,
    FeaturedServicesView,
    FeaturedCategoriesView,
    ServicesByCategoryView,
    # Admin views
    CategoryCreateView,
    CategoryUpdateView,
    CategoryDeleteView,
    ServiceCreateView,
    ServiceUpdateView,
    ServiceDeleteView,
)

urlpatterns = [
    # Categories
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('categories/featured/', FeaturedCategoriesView.as_view(), name='featured-categories'),
    path('categories/<uuid:pk>/', CategoryDetailView.as_view(), name='category-detail'),
    path('categories/slug/<slug:slug>/', CategoryDetailView.as_view(), name='category-detail-slug'),
    path('categories/<uuid:category_id>/services/', ServicesByCategoryView.as_view(), name='services-by-category'),
    
    # Services
    path('', ServiceListView.as_view(), name='service-list'),
    path('featured/', FeaturedServicesView.as_view(), name='featured-services'),
    path('<uuid:pk>/', ServiceDetailView.as_view(), name='service-detail'),
    
    # Admin - Categories
    path('admin/categories/create/', CategoryCreateView.as_view(), name='category-create'),
    path('admin/categories/<uuid:pk>/update/', CategoryUpdateView.as_view(), name='category-update'),
    path('admin/categories/<uuid:pk>/delete/', CategoryDeleteView.as_view(), name='category-delete'),
    
    # Admin - Services
    path('admin/services/create/', ServiceCreateView.as_view(), name='service-create'),
    path('admin/services/<uuid:pk>/update/', ServiceUpdateView.as_view(), name='service-update'),
    path('admin/services/<uuid:pk>/delete/', ServiceDeleteView.as_view(), name='service-delete'),
]

