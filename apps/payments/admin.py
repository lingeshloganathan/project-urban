"""
Admin configuration for the payments app.
"""
from django.contrib import admin
from .models import Payment, Refund


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Admin configuration for Payment model."""
    
    list_display = [
        'order_id', 'booking', 'amount', 'currency', 'status',
        'payment_method', 'created_at', 'paid_at'
    ]
    list_filter = ['status', 'payment_method', 'currency', 'created_at']
    search_fields = ['order_id', 'razorpay_order_id', 'razorpay_payment_id', 'booking__booking_id']
    readonly_fields = ['order_id', 'created_at', 'updated_at']
    raw_id_fields = ['booking']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Order', {'fields': ('order_id', 'booking')}),
        ('Razorpay', {'fields': ('razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature')}),
        ('Amount', {'fields': ('amount', 'currency')}),
        ('Status', {'fields': ('status', 'payment_method', 'error_message')}),
        ('Metadata', {'fields': ('metadata',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at', 'paid_at')}),
    )


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    """Admin configuration for Refund model."""
    
    list_display = ['payment', 'amount', 'status', 'initiated_by', 'created_at', 'processed_at']
    list_filter = ['status', 'created_at']
    search_fields = ['payment__order_id', 'razorpay_refund_id', 'reason']
    readonly_fields = ['created_at', 'processed_at']
    raw_id_fields = ['payment', 'initiated_by']
