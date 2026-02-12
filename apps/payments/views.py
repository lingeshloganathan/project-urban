"""
Views for the payments app.
"""
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone

from apps.core.permissions import IsUser, IsAdmin
from apps.core.exceptions import PaymentFailedError
from apps.bookings.models import Booking

from .models import Payment, Refund
from .serializers import (
    PaymentSerializer,
    PaymentCreateSerializer,
    PaymentVerifySerializer,
    RefundSerializer,
    RefundCreateSerializer,
)
from .razorpay_client import (
    create_razorpay_order,
    verify_razorpay_payment,
    create_refund as create_razorpay_refund,
)


class InitiatePaymentView(APIView):
    """Initiate a payment for a booking."""
    permission_classes = [permissions.IsAuthenticated, IsUser]

    def post(self, request):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        booking_id = serializer.validated_data['booking_id']
        
        try:
            booking = Booking.objects.get(
                booking_id=booking_id,
                user=request.user
            )
        except Booking.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Booking not found'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check if payment already exists
        if hasattr(booking, 'payment'):
            payment = booking.payment
            if payment.status == 'completed':
                return Response({
                    'success': False,
                    'error': {'message': 'Payment already completed'}
                }, status=status.HTTP_400_BAD_REQUEST)
        else:
            # Create new payment
            payment = Payment.objects.create(
                booking=booking,
                amount=booking.total_amount,
            )
        
        # Create Razorpay order
        result = create_razorpay_order(payment)
        
        if not result['success']:
            raise PaymentFailedError(result.get('error', 'Payment initiation failed'))
        
        return Response({
            'success': True,
            'data': {
                'payment': PaymentSerializer(payment).data,
                'razorpay': {
                    'key_id': result['key_id'],
                    'order_id': result['order_id'],
                    'amount': result['amount'],
                    'currency': result['currency'],
                },
                'payment_methods': [
                    {
                        'id': 'upi',
                        'name': 'UPI',
                        'description': 'Pay using UPI apps like GPay, PhonePe, Paytm',
                        'icon': 'upi'
                    },
                    {
                        'id': 'netbanking',
                        'name': 'Net Banking',
                        'description': 'Pay using your bank account',
                        'icon': 'bank'
                    },
                    {
                        'id': 'card',
                        'name': 'Credit/Debit Card',
                        'description': 'Pay using Visa, Mastercard, Rupay',
                        'icon': 'card'
                    },
                    {
                        'id': 'wallet',
                        'name': 'Wallets',
                        'description': 'Pay using Paytm, Mobikwik, Freecharge',
                        'icon': 'wallet'
                    }
                ]
            }
        })


class VerifyPaymentView(APIView):
    """Verify Razorpay payment after completion."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PaymentVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Verify signature
        is_valid = verify_razorpay_payment(
            data['razorpay_payment_id'],
            data['razorpay_order_id'],
            data['razorpay_signature']
        )
        
        if not is_valid:
            return Response({
                'success': False,
                'error': {'message': 'Payment verification failed'}
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Find and update payment
        try:
            payment = Payment.objects.get(razorpay_order_id=data['razorpay_order_id'])
        except Payment.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Payment not found'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        payment.razorpay_payment_id = data['razorpay_payment_id']
        payment.razorpay_signature = data['razorpay_signature']
        payment.status = 'completed'
        payment.paid_at = timezone.now()
        payment.save()
        
        return Response({
            'success': True,
            'message': 'Payment verified successfully',
            'data': PaymentSerializer(payment).data
        })


class PaymentDetailView(generics.RetrieveAPIView):
    """Get payment details."""
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Payment.objects.all()
        return Payment.objects.filter(booking__user=user)


class UserPaymentsView(generics.ListAPIView):
    """List user's payments."""
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated, IsUser]

    def get_queryset(self):
        return Payment.objects.filter(
            booking__user=self.request.user
        ).select_related('booking')


class RefundListView(generics.ListAPIView):
    """List refunds for a payment."""
    serializer_class = RefundSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        payment_id = self.kwargs.get('payment_id')
        user = self.request.user
        
        if user.role == 'admin':
            return Refund.objects.filter(payment_id=payment_id)
        
        return Refund.objects.filter(
            payment_id=payment_id,
            payment__booking__user=user
        )


class CreateRefundView(APIView):
    """Create a refund (admin only)."""
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def post(self, request):
        serializer = RefundCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        try:
            payment = Payment.objects.get(id=data['payment_id'])
        except Payment.DoesNotExist:
            return Response({
                'success': False,
                'error': {'message': 'Payment not found'}
            }, status=status.HTTP_404_NOT_FOUND)
        
        if payment.status != 'completed':
            return Response({
                'success': False,
                'error': {'message': 'Only completed payments can be refunded'}
            }, status=status.HTTP_400_BAD_REQUEST)
        
        refund_amount = data.get('amount', payment.refundable_amount)
        
        if refund_amount > payment.refundable_amount:
            return Response({
                'success': False,
                'error': {'message': f'Maximum refundable amount is {payment.refundable_amount}'}
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create refund record
        refund = Refund.objects.create(
            payment=payment,
            amount=refund_amount,
            reason=data['reason'],
            initiated_by=request.user,
        )
        
        # Process refund via Razorpay
        result = create_razorpay_refund(payment, refund_amount)
        
        if result['success']:
            refund.razorpay_refund_id = result['refund_id']
            refund.status = 'completed'
            refund.processed_at = timezone.now()
            refund.save()
            
            # Update payment status
            if payment.refundable_amount == 0:
                payment.status = 'refunded'
            else:
                payment.status = 'partially_refunded'
            payment.save(update_fields=['status'])
        else:
            refund.status = 'failed'
            refund.notes = result.get('error', 'Refund failed')
            refund.save()
        
        return Response({
            'success': result['success'],
            'message': 'Refund processed successfully' if result['success'] else 'Refund processing failed',
            'data': RefundSerializer(refund).data
        }, status=status.HTTP_201_CREATED if result['success'] else status.HTTP_400_BAD_REQUEST)
