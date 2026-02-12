import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { serviceService } from '../services/serviceService';
import { toast } from 'react-hot-toast';
import { FiSearch, FiFilter } from 'react-icons/fi';
import './Services.css';

const Services = () => {
    const [searchParams] = useSearchParams();
    const [services, setServices] = useState([]);
    const [categories, setCategories] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchQuery, setSearchQuery] = useState('');
    const [selectedCategory, setSelectedCategory] = useState(searchParams.get('category') || '');

    useEffect(() => {
        fetchCategories();
        fetchServices();
    }, [selectedCategory]);

    const fetchCategories = async () => {
        try {
            const response = await serviceService.getCategories();
            if (response.success) {
                setCategories(response.data);
            }
        } catch (error) {
            console.error('Failed to fetch categories:', error);
        }
    };

    const fetchServices = async () => {
        setLoading(true);
        try {
            const params = {};
            if (selectedCategory) params.category = selectedCategory;
            if (searchQuery) params.search = searchQuery;

            const response = await serviceService.getServices(params);
            if (response.success) {
                setServices(response.data);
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

    return (
        <div className="services-page">
            <div className="container">
                <div className="services-header">
                    <h1 className="page-title">Our Services</h1>
                    <p className="page-subtitle">Browse and book from our wide range of professional services</p>

                    {/* Search Bar */}
                    <form onSubmit={handleSearch} className="search-section glass">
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
                        <button type="submit" className="btn btn-primary">
                            Search
                        </button>
                    </form>
                </div>

                <div className="services-layout">
                    {/* Filters Sidebar */}
                    <aside className="filters-sidebar glass">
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
                                        className={`filter-option ${selectedCategory === category.id.toString() ? 'active' : ''}`}
                                        onClick={() => setSelectedCategory(category.id.toString())}
                                    >
                                        {category.name}
                                    </button>
                                ))}
                            </div>
                        </div>
                    </aside>

                    {/* Services Grid */}
                    <div className="services-content">
                        {loading ? (
                            <div className="loading-state">
                                <div className="spinner"></div>
                                <p>Loading services...</p>
                            </div>
                        ) : services.length > 0 ? (
                            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                                {services.map((service) => (
                                    <div key={service.id} className="service-card card">
                                        {service.image && (
                                            <div className="service-image">
                                                <img src={service.image} alt={service.name} />
                                                {service.is_featured && <span className="badge badge-info featured-badge">Featured</span>}
                                            </div>
                                        )}
                                        <div className="service-content">
                                            <div className="service-category">
                                                {service.category_name || 'Service'}
                                            </div>
                                            <h3 className="service-name">{service.name}</h3>
                                            <p className="service-description">
                                                {service.short_description || service.description}
                                            </p>

                                            <div className="service-details">
                                                <div className="service-price">
                                                    {service.discounted_price && service.discounted_price < service.price ? (
                                                        <>
                                                            <span className="price-original">₹{service.price}</span>
                                                            <span className="price-current">₹{service.effective_price}</span>
                                                            <span className="badge badge-success">{service.discount_percentage}% Off</span>
                                                        </>
                                                    ) : (
                                                        <span className="price-current">₹{service.price}</span>
                                                    )}
                                                </div>

                                                <div className="service-duration">
                                                    <span>⏱ {service.duration_minutes} min</span>
                                                </div>
                                            </div>

                                            <button className="btn btn-primary w-full mt-4">
                                                Book Now
                                            </button>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="empty-state glass">
                                <p>No services found</p>
                                <button onClick={() => { setSearchQuery(''); setSelectedCategory(''); }} className="btn btn-secondary">
                                    Clear Filters
                                </button>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Services;
