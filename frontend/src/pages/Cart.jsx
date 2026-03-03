import { Link, useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import { FiArrowLeft, FiTrash2, FiMinus, FiPlus, FiTag, FiShield, FiPhone } from 'react-icons/fi';
import { useState } from 'react';
import { toast } from 'react-hot-toast';
import './Cart.css';

const Cart = () => {
    const { items, updateQuantity, removeFromCart, getSubtotal, getTaxes, getTotal } = useCart();
    const { user, isAuthenticated } = useAuth();
    const navigate = useNavigate();
    const [promoCode, setPromoCode] = useState('');
    const [promoApplied, setPromoApplied] = useState(false);

    const handleApplyPromo = () => {
        if (!promoCode.trim()) {
            toast.error('Please enter a promo code');
            return;
        }
        // Placeholder - promo logic
        toast.success('Promo code applied!');
        setPromoApplied(true);
    };

    const handleCheckout = () => {
        if (!isAuthenticated) {
            toast.error('Please login to proceed');
            navigate('/login');
            return;
        }
        navigate('/checkout');
    };

    if (items.length === 0) {
        return (
            <div className="cart-page">
                <div className="container">
                    <div className="cart-empty">
                        <div className="cart-empty-icon">🛒</div>
                        <h2>Your cart is empty</h2>
                        <p>Browse our services and add items to your cart</p>
                        <Link to="/services" className="btn btn-primary">
                            Browse Services
                        </Link>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="cart-page">
            <div className="container">
                <Link to="/services" className="back-link">
                    <FiArrowLeft /> Continue Shopping
                </Link>

                <h1 className="cart-title">Your Cart</h1>

                <div className="cart-layout">
                    {/* Cart Items */}
                    <div className="cart-items-section">
                        {items.map((item) => (
                            <div key={item.id} className="cart-item-card">
                                <div className="cart-item-image">
                                    {item.image ? (
                                        <img src={item.image} alt={item.name} />
                                    ) : (
                                        <span>🔧</span>
                                    )}
                                </div>
                                <div className="cart-item-info">
                                    <span className="cart-item-category">{item.category_name}</span>
                                    <h3 className="cart-item-name">{item.name}</h3>
                                    <div className="cart-item-meta">
                                        <span>₹{item.price.toLocaleString()}</span>
                                        <span>• {item.duration_minutes || 60} min</span>
                                    </div>
                                </div>
                                <div className="cart-item-actions">
                                    <div className="quantity-control">
                                        <button className="qty-btn" onClick={() => updateQuantity(item.id, item.quantity - 1)}>
                                            <FiMinus size={14} />
                                        </button>
                                        <span className="qty-value">{item.quantity}</span>
                                        <button className="qty-btn" onClick={() => updateQuantity(item.id, item.quantity + 1)}>
                                            <FiPlus size={14} />
                                        </button>
                                    </div>
                                    <span className="cart-item-total">₹{(item.price * item.quantity).toLocaleString()}</span>
                                    <button className="btn-icon" onClick={() => removeFromCart(item.id)} title="Remove">
                                        <FiTrash2 size={16} style={{ color: 'var(--error)' }} />
                                    </button>
                                </div>
                            </div>
                        ))}

                        {/* Verified Customer */}
                        {isAuthenticated && (
                            <div className="verified-badge-card">
                                <FiShield className="verified-icon" />
                                <div>
                                    <strong>Verified Customer</strong>
                                    <span><FiPhone size={12} /> {user?.phone || 'N/A'}</span>
                                </div>
                            </div>
                        )}
                    </div>

                    {/* Order Summary */}
                    <div className="cart-summary">
                        {/* Promo Code */}
                        <div className="promo-section">
                            <h3><FiTag /> Apply Promo Code</h3>
                            <div className="promo-input-group">
                                <input
                                    type="text"
                                    className="input"
                                    placeholder="Enter code (e.g. FOXE20)"
                                    value={promoCode}
                                    onChange={(e) => setPromoCode(e.target.value)}
                                />
                                <button className="btn btn-outline btn-sm" onClick={handleApplyPromo}>
                                    Apply
                                </button>
                            </div>
                        </div>

                        {/* Payment Summary */}
                        <div className="payment-summary">
                            <h3>Payment Summary</h3>
                            <div className="summary-row">
                                <span>Service Total</span>
                                <span>₹{getSubtotal().toLocaleString()}</span>
                            </div>
                            <div className="summary-row">
                                <span>Taxes and fees</span>
                                <span>₹{getTaxes().toLocaleString()}</span>
                            </div>
                            {promoApplied && (
                                <div className="summary-row discount">
                                    <span>Promo Discount</span>
                                    <span>-₹0</span>
                                </div>
                            )}
                            <div className="summary-divider"></div>
                            <div className="summary-row total">
                                <span>Total Amount</span>
                                <span>₹{getTotal().toLocaleString()}</span>
                            </div>
                        </div>

                        <button className="btn btn-success btn-lg w-full" onClick={handleCheckout}>
                            Proceed to Checkout →
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Cart;
