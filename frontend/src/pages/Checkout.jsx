import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import { bookingService } from '../services/bookingService';
import { toast } from 'react-hot-toast';
import { FiArrowLeft, FiLock, FiSmartphone, FiCreditCard, FiGlobe } from 'react-icons/fi';
import './Checkout.css';

const Checkout = () => {
    const { items, getSubtotal, getTaxes, getTotal, clearCart } = useCart();
    const { user } = useAuth();
    const navigate = useNavigate();
    const [selectedPayment, setSelectedPayment] = useState('upi');
    const [processing, setProcessing] = useState(false);

    const paymentMethods = [
        { id: 'upi', name: 'UPI (PhonePe, GPay)', icon: <FiSmartphone />, desc: 'Pay & Book Payments' },
        { id: 'netbanking', name: 'Netbanking', icon: <FiGlobe />, desc: 'All Major Indian Banks' },
        { id: 'card', name: 'Saved Corporate Card', icon: <FiCreditCard />, desc: 'Pay with Card', badge: 'Main' },
    ];

    const handlePay = async () => {
        setProcessing(true);
        try {
            // Create booking for each cart item
            for (const item of items) {
                const bookingData = {
                    service: item.id,
                    scheduled_at: new Date(Date.now() + 86400000).toISOString(), // Tomorrow
                    address: user?.address || 'Address to be confirmed',
                    city: 'Bangalore',
                    pincode: '560001',
                    notes: `Quantity: ${item.quantity}`,
                };

                await bookingService.createBooking(bookingData);
            }

            clearCart();
            toast.success('Booking confirmed!');
            navigate('/booking-confirmation');
        } catch (error) {
            toast.error(error.response?.data?.message || 'Payment failed. Please try again.');
        } finally {
            setProcessing(false);
        }
    };

    if (items.length === 0) {
        return (
            <div className="checkout-page">
                <div className="container">
                    <div className="cart-empty">
                        <h2>No items to checkout</h2>
                        <Link to="/services" className="btn btn-primary">Browse Services</Link>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="checkout-page">
            <div className="container">
                <Link to="/cart" className="back-link">
                    <FiArrowLeft /> Back to Cart
                </Link>

                <h1 className="checkout-title">Payment & Checkout</h1>

                <div className="checkout-layout">
                    {/* Order Summary */}
                    <div className="checkout-section">
                        <div className="checkout-card">
                            <h3>Order Summary</h3>
                            {items.map((item) => (
                                <div key={item.id} className="order-item">
                                    <div className="order-item-info">
                                        <strong>{item.name}</strong>
                                        <span>{item.quantity} × ₹{item.price.toLocaleString()}</span>
                                    </div>
                                    <span className="order-item-price">₹{(item.price * item.quantity).toLocaleString()}</span>
                                </div>
                            ))}
                            <div className="summary-divider"></div>
                            <div className="order-total-row">
                                <span>Total Amount Payable</span>
                                <span className="order-total-price">₹{getTotal().toLocaleString()}</span>
                            </div>
                        </div>

                        {/* Payment Methods */}
                        <div className="checkout-card">
                            <h3>Payment Methods</h3>
                            <div className="payment-methods">
                                {paymentMethods.map((method) => (
                                    <label key={method.id} className={`payment-method ${selectedPayment === method.id ? 'active' : ''}`}>
                                        <input
                                            type="radio"
                                            name="payment"
                                            value={method.id}
                                            checked={selectedPayment === method.id}
                                            onChange={() => setSelectedPayment(method.id)}
                                        />
                                        <div className="payment-method-icon">{method.icon}</div>
                                        <div className="payment-method-info">
                                            <strong>{method.name}</strong>
                                            <span>{method.desc}</span>
                                        </div>
                                        {method.badge && <span className="badge badge-primary">{method.badge}</span>}
                                        <div className="payment-radio"></div>
                                    </label>
                                ))}
                            </div>

                            {/* Payment Provider Icons */}
                            <div className="payment-providers">
                                <span>💳</span>
                                <span>📱</span>
                                <span>🏦</span>
                                <span>💰</span>
                            </div>
                        </div>
                    </div>

                    {/* Right Summary */}
                    <div className="checkout-summary">
                        <div className="checkout-card">
                            <div className="summary-row">
                                <span>Subtotal</span>
                                <span>₹{getSubtotal().toLocaleString()}</span>
                            </div>
                            <div className="summary-row">
                                <span>Taxes & Fees</span>
                                <span>₹{getTaxes().toLocaleString()}</span>
                            </div>
                            <div className="summary-divider"></div>
                            <div className="summary-row total">
                                <span>Total Amount</span>
                                <span>₹{getTotal().toLocaleString()}</span>
                            </div>
                        </div>

                        <button
                            className="btn btn-primary btn-lg w-full pay-btn"
                            onClick={handlePay}
                            disabled={processing}
                        >
                            <FiLock size={16} />
                            {processing ? 'Processing...' : `Pay & Secure Now`}
                        </button>

                        <p className="checkout-disclaimer">
                            Your payment is encrypted and processed securely. We do not store your full card details.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Checkout;
