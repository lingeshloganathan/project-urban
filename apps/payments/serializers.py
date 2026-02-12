"""
Serializers for the payments app.
"""
from rest_framework import serializers
from .models import Payment, Refund


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer for payment details."""
    booking_id = serializers.CharField(source='booking.booking_id', read_only=True)
    is_paid = serializers.BooleanField(read_only=True)
    refundable_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = Payment
        fields = [
            'id', 'order_id', 'booking_id', 'razorpay_order_id',
            'amount', 'currency', 'status', 'payment_method',
            'is_paid', 'refundable_amount', 'created_at', 'paid_at'
        ]


class PaymentCreateSerializer(serializers.Serializer):
    """Serializer for initiating payment."""
    booking_id = serializers.CharField()  # Accepts string booking_id like BK20260203...


class PaymentVerifySerializer(serializers.Serializer):
    """Serializer for verifying Razorpay payment."""
    razorpay_payment_id = serializers.CharField()
    razorpay_order_id = serializers.CharField()
    razorpay_signature = serializers.CharField()


class RefundSerializer(serializers.ModelSerializer):
    """Serializer for refund details."""
    payment_order_id = serializers.CharField(source='payment.order_id', read_only=True)

    class Meta:
        model = Refund
        fields = [
            'id', 'payment_order_id', 'razorpay_refund_id',
            'amount', 'status', 'reason', 'created_at', 'processed_at'
        ]


class RefundCreateSerializer(serializers.Serializer):
    """Serializer for creating a refund."""
    payment_id = serializers.IntegerField()
    amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False
    )
    reason = serializers.CharField()
