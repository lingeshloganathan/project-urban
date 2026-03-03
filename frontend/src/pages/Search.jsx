import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { serviceService } from '../services/serviceService';
import { FiSearch, FiClock, FiArrowRight } from 'react-icons/fi';
import './Search.css';

const Search = () => {
    const [query, setQuery] = useState('');
    const [results, setResults] = useState([]);
    const [loading, setLoading] = useState(false);
    const [hasSearched, setHasSearched] = useState(false);

    const recentSearches = ['AC Repair', 'Plumbing', 'Home Cleaning', 'Painting', 'Electrician'];

    const popularServices = [
        'AC Service & Repair',
        'Full Home Cleaning',
        'Bathroom Cleaning',
        'Sofa Cleaning',
        'Kitchen Cleaning',
        'Pest Control',
    ];

    const handleSearch = async (searchTerm) => {
        const searchQuery = searchTerm || query;
        if (!searchQuery.trim()) return;

        setQuery(searchQuery);
        setLoading(true);
        setHasSearched(true);

        try {
            const response = await serviceService.searchServices(searchQuery);
            if (response.success) {
                setResults(response.data || []);
            }
        } catch (error) {
            console.error('Search failed:', error);
            setResults([]);
        } finally {
            setLoading(false);
        }
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        handleSearch();
    };

    return (
        <div className="search-page">
            <div className="container">
                {/* Search Header */}
                <div className="search-header">
                    <h1>Search Services</h1>
                    <form onSubmit={handleSubmit} className="search-form">
                        <div className="search-bar-large">
                            <FiSearch className="search-bar-icon" />
                            <input
                                type="text"
                                className="search-bar-input"
                                placeholder="What service are you looking for?"
                                value={query}
                                onChange={(e) => setQuery(e.target.value)}
                                autoFocus
                            />
                            {query && (
                                <button type="button" className="search-clear" onClick={() => { setQuery(''); setHasSearched(false); setResults([]); }}>
                                    ✕
                                </button>
                            )}
                        </div>
                        <button type="submit" className="btn btn-primary">Search</button>
                    </form>
                </div>

                {!hasSearched ? (
                    <>
                        {/* Recent Searches */}
                        <div className="search-section">
                            <h3>Recent Searches</h3>
                            <div className="search-tags">
                                {recentSearches.map((term) => (
                                    <button key={term} className="search-tag" onClick={() => handleSearch(term)}>
                                        <FiClock size={14} /> {term}
                                    </button>
                                ))}
                            </div>
                        </div>

                        {/* Popular Services */}
                        <div className="search-section">
                            <h3>Popular Services</h3>
                            <div className="popular-list">
                                {popularServices.map((service) => (
                                    <button key={service} className="popular-item" onClick={() => handleSearch(service)}>
                                        <span>{service}</span>
                                        <FiArrowRight size={14} />
                                    </button>
                                ))}
                            </div>
                        </div>
                    </>
                ) : (
                    <div className="search-results">
                        <h3>{loading ? 'Searching...' : `${results.length} result${results.length !== 1 ? 's' : ''} for "${query}"`}</h3>

                        {loading ? (
                            <div className="loading-state">
                                <div className="spinner"></div>
                            </div>
                        ) : results.length > 0 ? (
                            <div className="results-grid">
                                {results.map((service) => (
                                    <Link to={`/service/${service.id}`} key={service.id} className="result-card">
                                        <div className="result-image">
                                            {service.image ? (
                                                <img src={service.image} alt={service.name} />
                                            ) : (
                                                <span>🔧</span>
                                            )}
                                        </div>
                                        <div className="result-info">
                                            <span className="result-category">{service.category_name || 'Service'}</span>
                                            <h4 className="result-name">{service.name}</h4>
                                            <div className="result-price">₹{service.effective_price || service.price}</div>
                                        </div>
                                    </Link>
                                ))}
                            </div>
                        ) : (
                            <div className="empty-state">
                                <p>No services found for "{query}"</p>
                                <button className="btn btn-secondary" onClick={() => { setQuery(''); setHasSearched(false); }}>
                                    Clear Search
                                </button>
                            </div>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
};

export default Search;
