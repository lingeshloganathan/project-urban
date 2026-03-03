import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { serviceService } from '../services/serviceService';
import { useCart } from '../context/CartContext';
import { toast } from 'react-hot-toast';
import { FiArrowLeft, FiStar, FiClock, FiCheck, FiX, FiShoppingCart } from 'react-icons/fi';
import './ServiceDetail.css';

const ServiceDetail = () => {
    const { id } = useParams();
    const [service, setService] = useState(null);
    const [loading, setLoading] = useState(true);
    const [quantity, setQuantity] = useState(1);
    const { addToCart, getItemCount, getSubtotal } = useCart();

    useEffect(() => {
        fetchService();
    }, [id]);

    const fetchService = async () => {
        setLoading(true);
        try {
            const response = await serviceService.getService(id);
            if (response.success) {
                setService(response.data);
            }
        } catch (error) {
            toast.error('Failed to load service details');
        } finally {
            setLoading(false);
        }
    };

    const handleAddToCart = () => {
        if (service) {
            addToCart(service, quantity);
            toast.success(`${service.name} added to cart`);
        }
    };

    const cartCount = getItemCount();

    if (loading) {
        return (
            <div className="service-detail-page">
                <div className="container">
                    <div className="loading-state">
                        <div className="spinner"></div>
                        <p>Loading service details...</p>
                    </div>
                </div>
            </div>
        );
    }

    if (!service) {
        return (
            <div className="service-detail-page">
                <div className="container">
                    <div className="empty-state">
                        <p>Service not found</p>
                        <Link to="/services" className="btn btn-primary">Browse Services</Link>
                    </div>
                </div>
            </div>
        );
    }

    const effectivePrice = service.effective_price || service.discounted_price || service.price;
    const hasDiscount = service.discounted_price && service.discounted_price < service.price;

    return (
        <div className="service-detail-page">
            <div className="container">
                {/* Back button */}
                <Link to="/services" className="back-link">
                    <FiArrowLeft /> Back to Services
                </Link>

                <div className="detail-layout">
                    {/* Image Section */}
                    <div className="detail-image-section">
                        <div className="detail-image">
                            {service.image ? (
                                <img src={service.image} alt={service.name} />
                            ) : (
                                <div className="detail-image-placeholder">
                                    <span>🔧</span>
                                </div>
                            )}
                        </div>
                    </div>

                    {/* Info Section */}
                    <div className="detail-info">
                        <span className="detail-category">{service.category_name || 'Service'}</span>
                        <h1 className="detail-name">{service.name}</h1>

                        <div className="detail-rating">
                            <FiStar style={{ fill: '#FBBF24', color: '#FBBF24' }} />
                            <span className="rating-value">4.8</span>
                            <span className="rating-count">(120+ reviews)</span>
                        </div>

                        <div className="detail-pricing">
                            {hasDiscount ? (
                                <>
                                    <span className="detail-price">₹{effectivePrice}</span>
                                    <span className="detail-price-original">₹{service.price}</span>
                                    <span className="badge badge-success">
                                        {service.discount_percentage || Math.round((1 - service.discounted_price / service.price) * 100)}% Off
                                    </span>
                                </>
                            ) : (
                                <span className="detail-price">₹{service.price}</span>
                            )}
                        </div>

                        <div className="detail-meta">
                            <span><FiClock size={16} /> {service.duration_minutes || 60} minutes</span>
                        </div>

                        <div className="detail-description">
                            <h3>Description</h3>
                            <p>{service.description || service.short_description || 'Professional service by our verified experts.'}</p>
                        </div>

                        {/* Inclusions */}
                        {service.inclusions && service.inclusions.length > 0 && (
                            <div className="detail-list">
                                <h3>What's Included</h3>
                                <ul>
                                    {service.inclusions.map((item, idx) => (
                                        <li key={idx}><FiCheck className="list-icon success" /> {item}</li>
                                    ))}
                                </ul>
                            </div>
                        )}

                        {/* Exclusions */}
                        {service.exclusions && service.exclusions.length > 0 && (
                            <div className="detail-list">
                                <h3>What's Not Included</h3>
                                <ul>
                                    {service.exclusions.map((item, idx) => (
                                        <li key={idx}><FiX className="list-icon error" /> {item}</li>
                                    ))}
                                </ul>
                            </div>
                        )}

                        {/* Quantity & Add to Cart */}
                        <div className="detail-actions">
                            <div className="quantity-control">
                                <button
                                    className="qty-btn"
                                    onClick={() => setQuantity(Math.max(1, quantity - 1))}
                                >−</button>
                                <span className="qty-value">{quantity}</span>
                                <button
                                    className="qty-btn"
                                    onClick={() => setQuantity(quantity + 1)}
                                >+</button>
                            </div>
                            <button className="btn btn-primary btn-lg" onClick={handleAddToCart}>
                                <FiShoppingCart /> Add to Cart — ₹{(effectivePrice * quantity).toLocaleString()}
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            {/* Sticky Cart Bar */}
            {cartCount > 0 && (
                <div className="sticky-cart-bar">
                    <div className="container sticky-cart-content">
                        <div className="sticky-cart-total">
                            {cartCount} item{cartCount > 1 ? 's' : ''} •
                            <strong>₹{getSubtotal().toLocaleString()}</strong>
                        </div>
                        <Link to="/cart" className="btn btn-primary">
                            <FiShoppingCart /> View Cart
                        </Link>
                    </div>
                </div>
            )}
        </div>
    );
};

export default ServiceDetail;
