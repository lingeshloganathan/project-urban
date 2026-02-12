import { Link } from 'react-router-dom';
import { FiSearch, FiCheck, FiStar } from 'react-icons/fi';
import './Home.css';

const Home = () => {
    const categories = [
        { id: 1, name: 'Plumbing', icon: '🔧', services: 25 },
        { id: 2, name: 'Electrical', icon: '⚡', services: 30 },
        { id: 3, name: 'Cleaning', icon: '🧹', services: 20 },
        { id: 4, name: 'Painting', icon: '🎨', services: 15 },
        { id: 5, name: 'Carpentry', icon: '🪓', services: 18 },
        { id: 6, name: 'AC Service', icon: '❄️', services: 12 },
    ];

    const features = [
        { title: 'Browse Services', description: 'Choose from a wide range of home services' },
        { title: 'Book Instant', description: 'Schedule services at your convenience' },
        { title: 'Verified Professionals', description: 'All professionals are background verified' },
        { title: 'Secure Payments', description: 'Pay online with 100% security' },
    ];

    return (
        <div className="home">
            {/* Hero Section */}
            <section className="hero">
                <div className="container">
                    <div className="hero-content fade-in">
                        <h1 className="hero-title">
                            Quality Home Services
                            <br />
                            <span className="text-gradient">At Your Doorstep</span>
                        </h1>
                        <p className="hero-subtitle">
                            Book verified professionals for all your home service needs
                        </p>

                        {/* Search Bar */}
                        <div className="search-bar glass">
                            <FiSearch className="search-icon" />
                            <input
                                type="text"
                                placeholder="Search for services (plumbing, cleaning, etc.)"
                                className="search-input"
                            />
                            <Link to="/services" className="btn btn-primary">
                                Search
                            </Link>
                        </div>
                    </div>
                </div>
            </section>

            {/* Categories Section */}
            <section className="categories-section">
                <div className="container">
                    <h2 className="section-title text-center">Popular Categories</h2>
                    <div className="grid md:grid-cols-3 lg:grid-cols-6 gap-4">
                        {categories.map((category) => (
                            <Link to={`/services?category=${category.id}`} key={category.id}>
                                <div className="category-card card">
                                    <div className="category-icon">{category.icon}</div>
                                    <h3 className="category-name">{category.name}</h3>
                                    <p className="category-count">{category.services} services</p>
                                </div>
                            </Link>
                        ))}
                    </div>
                </div>
            </section>

            {/* How It Works */}
            <section className="how-it-works">
                <div className="container">
                    <h2 className="section-title text-center">How It Works</h2>
                    <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
                        {features.map((feature, index) => (
                            <div className="feature-card glass" key={index}>
                                <div className="feature-number">{index + 1}</div>
                                <h3 className="feature-title">{feature.title}</h3>
                                <p className="feature-description">{feature.description}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Why Choose Us */}
            <section className="why-choose-us">
                <div className="container">
                    <h2 className="section-title text-center">Why Choose UrbanCo</h2>
                    <div className="grid md:grid-cols-3 gap-6">
                        <div className="benefit-card glass-elevated">
                            <FiCheck className="benefit-icon" />
                            <h3>Verified Professionals</h3>
                            <p>All professionals are background verified and trained</p>
                        </div>
                        <div className="benefit-card glass-elevated">
                            <FiStar className="benefit-icon" />
                            <h3>Quality Service</h3>
                            <p>Rated 4.8/5 by millions of satisfied customers</p>
                        </div>
                        <div className="benefit-card glass-elevated">
                            <FiCheck className="benefit-icon" />
                            <h3>Best Prices</h3>
                            <p>Transparent pricing with no hidden charges</p>
                        </div>
                    </div>
                </div>
            </section>

            {/* CTA Section */}
            <section className="cta-section">
                <div className="container">
                    <div className="cta-card glass-elevated text-center">
                        <h2 className="cta-title">Ready to Get Started?</h2>
                        <p className="cta-description">
                            Book a service today and experience hassle-free home maintenance
                        </p>
                        <div className="cta-actions">
                            <Link to="/services" className="btn btn-primary btn-lg">
                                Browse Services
                            </Link>
                            <Link to="/register" className="btn btn-secondary btn-lg">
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
