import { useEffect, useState } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import { serviceService } from '../services/serviceService';
import { useCart } from '../context/CartContext';
import { toast } from 'react-hot-toast';
import { FiSearch, FiFilter, FiStar, FiClock, FiShoppingCart } from 'react-icons/fi';
import './Services.css';

const Services = () => {
    const [searchParams] = useSearchParams();
    const [services, setServices] = useState([]);
    const [categories, setCategories] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchQuery, setSearchQuery] = useState('');
    const [selectedCategory, setSelectedCategory] = useState(searchParams.get('category') || '');
    const { addToCart, getItemCount, getSubtotal } = useCart();

    useEffect(() => {
        fetchCategories();
        fetchServices();
    }, [selectedCategory]);

    const fetchCategories = async () => {
        try {
            const response = await serviceService.getCategories();
            if (response.success) {
                setCategories(response.data || []);
            }
        } catch (error) {
            console.error('Failed to fetch categories:', error);
        }
    };

    const fetchServices = async () => {
        setLoading(true);
        try {
            const params = {};
            if (selectedCategory) {
                // If it looks like a UUID, send as category ID; otherwise send as slug
                const isUUID = /^[0-9a-f]{8}-/.test(selectedCategory);
                if (isUUID) {
                    params.category = selectedCategory;
                } else {
                    params.category__slug = selectedCategory;
                }
            }
            if (searchQuery) params.search = searchQuery;

            const response = await serviceService.getServices(params);
            if (response.success) {
                setServices(response.data || []);
            }
        } catch (error) {
            toast.error('Failed to load services');
        } finally {
            setLoading(false);
        }
    };

    const handleSearch = (e) => {
        e.preventDefault();
        fetchServices();
    };

    const handleAddToCart = (service) => {
        addToCart(service);
        toast.success(`${service.name} added to cart`);
    };

    const cartCount = getItemCount();

    return (
        <div className="services-page">
            {/* Page Header */}
            <div className="page-header">
                <div className="container">
                    <h1 className="page-title">Our Services</h1>
                    <p className="page-subtitle">Browse and book from our wide range of professional services</p>

                    <form onSubmit={handleSearch} className="search-section">
                        <div className="search-input-wrapper">
                            <FiSearch className="search-icon" />
                            <input
                                type="text"
                                placeholder="Search for services..."
                                className="search-input"
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                            />
                        </div>
                        <button type="submit" className="btn btn-primary btn-sm">
                            Search
                        </button>
                    </form>
                </div>
            </div>

            <div className="container">
                <div className="services-layout">
                    {/* Filters Sidebar */}
                    <aside className="filters-sidebar">
                        <div className="filter-header">
                            <FiFilter />
                            <h3>Filters</h3>
                        </div>

                        <div className="filter-section">
                            <h4 className="filter-title">Categories</h4>
                            <div className="filter-options">
                                <button
                                    className={`filter-option ${selectedCategory === '' ? 'active' : ''}`}
                                    onClick={() => setSelectedCategory('')}
                                >
                                    All Services
                                </button>
                                {categories.map((category) => (
                                    <button
                                        key={category.id}
                                        className={`filter-option ${selectedCategory === category.id.toString() || selectedCategory === category.slug ? 'active' : ''}`}
                                        onClick={() => setSelectedCategory(category.slug || category.id.toString())}
                                    >
                                        {category.name}
                                    </button>
                                ))}
                            </div>
                        </div>
                    </aside>

                    {/* Services Content */}
                    <div className="services-content">
                        {loading ? (
                            <div className="loading-state">
                                <div className="spinner"></div>
                                <p>Loading services...</p>
                            </div>
                        ) : services.length > 0 ? (
                            <div>
                                {services.map((service) => (
                                    <div key={service.id} className="service-list-card">
                                        <div className="service-list-info">
                                            <div className="service-list-rating">
                                                <FiStar className="star" style={{ fill: '#FBBF24' }} />
                                                <span className="rating-num">4.8</span>
                                            </div>
                                            <h3 className="service-list-name">{service.name}</h3>
                                            <div className="service-list-meta">
                                                <span><FiClock size={14} /> {service.duration_minutes || 60} min</span>
                                                {service.category_name && <span>• {service.category_name}</span>}
                                            </div>
                                            <div className="service-list-price">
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
                                            <Link to={`/service/${service.id}`} className="service-list-details-link">
                                                View Details
                                            </Link>
                                        </div>

                                        <div className="service-list-actions">
                                            <div className="service-list-image">
                                                {service.image ? (
                                                    <img src={service.image} alt={service.name} />
                                                ) : (
                                                    <span style={{ fontSize: '2rem', color: 'var(--text-muted)' }}>🔧</span>
                                                )}
                                            </div>
                                            <button
                                                className="btn btn-outline btn-sm"
                                                onClick={() => handleAddToCart(service)}
                                                style={{ marginTop: 'var(--spacing-3)' }}
                                            >
                                                Add
                                            </button>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="empty-state">
                                <p>No services found</p>
                                <button
                                    onClick={() => { setSearchQuery(''); setSelectedCategory(''); }}
                                    className="btn btn-secondary"
                                >
                                    Clear Filters
                                </button>
                            </div>
                        )}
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

export default Services;
