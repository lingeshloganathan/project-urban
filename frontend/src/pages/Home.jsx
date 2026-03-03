import { Link } from 'react-router-dom';
import { useEffect, useState } from 'react';
import { FiSearch, FiArrowRight } from 'react-icons/fi';
import { serviceService } from '../services/serviceService';
import './Home.css';

const Home = () => {
    const [categories, setCategories] = useState([]);
    const [featuredServices, setFeaturedServices] = useState([]);
    const [searchQuery, setSearchQuery] = useState('');

    useEffect(() => {
        fetchCategories();
        fetchFeaturedServices();
    }, []);

    const fetchCategories = async () => {
        try {
            const response = await serviceService.getCategories();
            if (response.success) {
                setCategories(response.data || []);
            }
        } catch (error) {
            console.error('Failed to fetch categories:', error);
            // Use fallback categories
            setCategories(fallbackCategories);
        }
    };

    const fetchFeaturedServices = async () => {
        try {
            const response = await serviceService.getServices({ is_featured: true });
            if (response.success) {
                setFeaturedServices(response.data || []);
            }
        } catch (error) {
            console.error('Failed to fetch featured services:', error);
            setFeaturedServices(fallbackServices);
        }
    };

    const fallbackCategories = [
        { id: 1, name: 'AC & Appliance Repair', slug: 'ac-appliance', icon: '❄️' },
        { id: 2, name: "Men's Salon & Massage", slug: 'mens-salon', icon: '💈' },
        { id: 3, name: 'Painting & Waterproofing', slug: 'painting', icon: '🎨' },
        { id: 4, name: 'Native Smart Lock', slug: 'smart-lock', icon: '🔒' },
        { id: 5, name: 'Native Water Purifier', slug: 'water-purifier', icon: '💧' },
        { id: 6, name: 'Cleaning & Pest Control', slug: 'cleaning', icon: '🧹' },
    ];

    const fallbackServices = [
        { id: 1, name: 'AC Service & Repair', category_name: 'Appliance', price: 799, duration_minutes: 60, short_description: 'Complete AC servicing including gas top-up and cleaning' },
        { id: 2, name: 'Full Home Cleaning', category_name: 'Cleaning', price: 1499, duration_minutes: 120, short_description: 'Deep cleaning of your entire home by trained professionals' },
        { id: 3, name: 'Plumbing Repair', category_name: 'Plumbing', price: 299, duration_minutes: 45, short_description: 'Expert plumbing for leaks, blockages, and installations' },
    ];

    const displayCategories = categories.length > 0 ? categories : fallbackCategories;
    const displayServices = featuredServices.length > 0 ? featuredServices : fallbackServices;

    const howItWorks = [
        { num: 1, title: 'Browse Services', desc: 'Choose from a wide range of home services' },
        { num: 2, title: 'Book Instantly', desc: 'Schedule at your convenience with just a tap' },
        { num: 3, title: 'Verified Pro Arrives', desc: 'Background verified professional at your door' },
        { num: 4, title: 'Pay Securely', desc: 'Pay online with 100% payment security' },
    ];

    return (
        <div className="home">
            {/* Hero / Search Section */}
            <section className="home-hero">
                <div className="container">
                    <div className="hero-content fade-in">
                        <h1 className="hero-greeting">Quality Home Services</h1>
                        <p className="hero-subtitle">
                            Book verified professionals for all your home service needs
                        </p>

                        <Link to="/search" className="search-bar">
                            <FiSearch className="search-icon" />
                            <span className="search-input" style={{ textAlign: 'left', color: 'var(--text-muted)' }}>
                                Search for services...
                            </span>
                        </Link>
                    </div>
                </div>
            </section>

            {/* Our Services */}
            <section className="section">
                <div className="container">
                    <div className="section-header">
                        <h2 className="section-title">Our Category of Service</h2>
                        <Link to="/services" className="section-link">
                            View All <FiArrowRight style={{ verticalAlign: 'middle' }} />
                        </Link>
                    </div>

                    <div className="categories-scroll">
                        {displayCategories.map((cat) => (
                            <Link
                                to={`/category/${cat.slug || cat.id}`}
                                key={cat.id}
                                className="category-card"
                            >
                                <div className="category-card-image">
                                    {cat.image ? (
                                        <img src={cat.image} alt={cat.name} />
                                    ) : (
                                        <span className="category-emoji">{cat.icon || '🛠️'}</span>
                                    )}
                                </div>
                                <div className="category-card-info">
                                    <p className="category-card-name">{cat.name}</p>
                                </div>
                            </Link>
                        ))}
                    </div>
                </div>
            </section>

            {/* Featured Services */}
            {displayServices.length > 0 && (
                <section className="section" style={{ background: 'var(--bg-primary)' }}>
                    <div className="container">
                        <div className="section-header">
                            <h2 className="section-title">Popular Services</h2>
                            <Link to="/services" className="section-link">
                                View All <FiArrowRight style={{ verticalAlign: 'middle' }} />
                            </Link>
                        </div>

                        <div className="featured-grid">
                            {displayServices.slice(0, 6).map((service) => (
                                <Link to={`/service/${service.id}`} key={service.id} className="service-card">
                                    <div className="service-card-image">
                                        {service.image ? (
                                            <img src={service.image} alt={service.name} />
                                        ) : (
                                            <span style={{ fontSize: '2rem', color: 'var(--text-muted)' }}>🔧</span>
                                        )}
                                        {service.is_featured && (
                                            <span className="service-card-badge badge badge-primary">Featured</span>
                                        )}
                                    </div>
                                    <div className="service-card-body">
                                        <div className="service-card-category">
                                            {service.category_name || 'Service'}
                                        </div>
                                        <h3 className="service-card-name">{service.name}</h3>
                                        <p className="service-card-desc">
                                            {service.short_description || service.description || 'Professional service by verified experts'}
                                        </p>
                                        <div className="service-card-footer">
                                            <div className="service-card-price">
                                                {service.discounted_price && service.discounted_price < service.price ? (
                                                    <>
                                                        <span className="price-original">₹{service.price}</span>
                                                        <span className="price-current">₹{service.effective_price || service.discounted_price}</span>
                                                    </>
                                                ) : (
                                                    <span className="price-current">₹{service.price}</span>
                                                )}
                                            </div>
                                            <span className="service-card-duration">
                                                ⏱ {service.duration_minutes || 60} min
                                            </span>
                                        </div>
                                    </div>
                                </Link>
                            ))}
                        </div>
                    </div>
                </section>
            )}

            {/* How It Works */}
            <section className="section">
                <div className="container">
                    <div className="section-header">
                        <h2 className="section-title">How It Works</h2>
                    </div>
                    <div className="how-works-grid">
                        {howItWorks.map((item) => (
                            <div className="how-works-card" key={item.num}>
                                <div className="how-works-number">{item.num}</div>
                                <h3>{item.title}</h3>
                                <p>{item.desc}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* CTA */}
            <section className="cta-section">
                <div className="container">
                    <div className="cta-card">
                        <h2>Ready to Get Started?</h2>
                        <p>Book a service today and experience hassle-free home maintenance</p>
                        <div className="cta-actions">
                            <Link to="/services" className="btn-white">
                                Browse Services
                            </Link>
                            <Link to="/register" className="btn-outline-white">
                                Sign Up as Professional
                            </Link>
                        </div>
                    </div>
                </div>
            </section>
        </div>
    );
};

export default Home;
