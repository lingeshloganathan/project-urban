"""
Custom pagination classes for the Urban Company Backend.
"""
from rest_framework.pagination import PageNumberPagination, CursorPagination


class StandardResultsSetPagination(PageNumberPagination):
    """
    Standard pagination for most endpoints.
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class LargeResultsSetPagination(PageNumberPagination):
    """
    Pagination for endpoints with potentially large datasets.
    """
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 200


class SmallResultsSetPagination(PageNumberPagination):
    """
    Pagination for endpoints with smaller datasets.
    """
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50


class BookingCursorPagination(CursorPagination):
    """
    Cursor-based pagination for bookings.
    Better for real-time data where items may be added/removed.
    """
    page_size = 20
    ordering = '-created_at'
    cursor_query_param = 'cursor'


class NotificationCursorPagination(CursorPagination):
    """
    Cursor-based pagination for notifications.
    """
    page_size = 30
    ordering = '-created_at'
    cursor_query_param = 'cursor'
