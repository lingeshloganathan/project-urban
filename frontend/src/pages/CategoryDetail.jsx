import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { serviceService } from '../services/serviceService';
import { useCart } from '../context/CartContext';
import { toast } from 'react-hot-toast';
import { FiArrowLeft, FiStar, FiClock, FiShoppingCart } from 'react-icons/fi';
import './CategoryDetail.css';

const CategoryDetail = () => {
    const { slug } = useParams();
    const [category, setCategory] = useState(null);
    const [loading, setLoading] = useState(true);
    const { addToCart, getItemCount, getSubtotal } = useCart();

    useEffect(() => {
        fetchCategory();
    }, [slug]);

    const fetchCategory = async () => {
        setLoading(true);
        try {
            const response = await serviceService.getCategoryBySlug(slug);
            setCategory(response);
        } catch (error) {
            console.error('Failed to fetch category:', error);
            toast.error('Failed to load category');
        } finally {
            setLoading(false);
        }
    };

    const handleAddToCart = (service) => {
        addToCart(service);
        toast.success(`${service.name} added to cart`);
    };

    const cartCount = getItemCount();

    if (loading) {
        return (
            <div className="category-detail-page">
                <div className="container">
                    <div className="loading-state"><div className="spinner"></div><p>Loading...</p></div>
                </div>
            </div>
        );
    }

    if (!category) {
        return (
            <div className="category-detail-page">
                <div className="container">
                    <div className="empty-state"><p>Category not found</p></div>
                </div>
            </div>
        );
    }

    return (
        <div className="category-detail-page">
            {/* Header */}
            <div className="cat-detail-header">
                <div className="container">
                    <Link to="/" className="back-link">
                        <FiArrowLeft size={18} /> Back to Home
                    </Link>
                    <div className="cat-header-content">
                        <div className="cat-header-icon">
                            {category.image ? (
                                <img src={category.image} alt={category.name} />
                            ) : (
                                <span className="cat-emoji">{category.icon || '🛠️'}</span>
                            )}
                        </div>
                        <div className="cat-header-info">
                            <h1 className="cat-header-title">{category.name}</h1>
                            {category.description && (
                                <p className="cat-header-desc">{category.description}</p>
                            )}
                            <span className="cat-service-count">
                                {category.services?.length || 0} service{(category.services?.length || 0) !== 1 ? 's' : ''} available
                            </span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Services List */}
            <div className="container">
                <div className="cat-services-section">
                    <h2 className="cat-section-title">Available Services</h2>

                    {category.services && category.services.length > 0 ? (
                        <div className="cat-services-grid">
                            {category.services.map((service) => (
                                <div key={service.id} className="cat-service-card">
                                    <div className="cat-service-image">
                                        {service.image ? (
                                            <img src={service.image} alt={service.name} />
                                        ) : (
                                            <span className="service-placeholder-icon">🔧</span>
                                        )}
                                    </div>
                                    <div className="cat-service-body">
                                        <div className="cat-service-rating">
                                            <FiStar style={{ fill: '#FBBF24', stroke: '#FBBF24' }} size={14} />
                                            <span>4.8</span>
                                        </div>
                                        <h3 className="cat-service-name">{service.name}</h3>
                                        <p className="cat-service-desc">
                                            {service.short_description || service.description || ''}
                                        </p>
                                        <div className="cat-service-meta">
                                            <FiClock size={14} />
                                            <span>{service.duration_minutes || 60} min</span>
                                        </div>
                                        <div className="cat-service-footer">
                                            <div className="cat-service-price">
                                                {service.discounted_price && service.discounted_price < service.price ? (
                                                    <>
                                                        <span className="price-current">₹{service.effective_price || service.discounted_price}</span>
                                                        <span className="price-original">₹{service.price}</span>
                                                        <span className="badge badge-success">
                                                            {service.discount_percentage || Math.round((1 - service.discounted_price / service.price) * 100)}% Off
                                                        </span>
                                                    </>
                                                ) : (
                                                    <span className="price-current">₹{service.price}</span>
                                                )}
                                            </div>
                                            <div className="cat-service-actions">
                                                <Link to={`/service/${service.id}`} className="btn btn-outline btn-sm">
                                                    Details
                                                </Link>
                                                <button
                                                    className="btn btn-primary btn-sm"
                                                    onClick={() => handleAddToCart(service)}
                                                >
                                                    Add
                                                </button>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="empty-state"><p>No services available in this category</p></div>
                    )}
                </div>
            </div>

            {/* Sticky Cart */}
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

export default CategoryDetail;
