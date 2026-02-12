"""
URL patterns for the payments app.
"""
from django.urls import path
from .views import (
    InitiatePaymentView,
    VerifyPaymentView,
    PaymentDetailView,
    UserPaymentsView,
    RefundListView,
    CreateRefundView,
)
from .webhooks import razorpay_webhook

urlpatterns = [
    # Payment endpoints
    path('initiate/', InitiatePaymentView.as_view(), name='payment-initiate'),
    path('verify/', VerifyPaymentView.as_view(), name='payment-verify'),
    path('my/', UserPaymentsView.as_view(), name='user-payments'),
    path('<uuid:pk>/', PaymentDetailView.as_view(), name='payment-detail'),
    
    # Refund endpoints
    path('<uuid:payment_id>/refunds/', RefundListView.as_view(), name='refund-list'),
    path('refunds/create/', CreateRefundView.as_view(), name='refund-create'),
    
    # Webhook
    path('webhooks/razorpay/', razorpay_webhook, name='razorpay-webhook'),
]
