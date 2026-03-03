import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useCart } from '../../context/CartContext';
import { FiUser, FiLogOut, FiMenu, FiX, FiShoppingCart, FiSearch, FiHome, FiGrid, FiBriefcase, FiSettings } from 'react-icons/fi';
import { useState, useEffect, useRef } from 'react';
import './Navigation.css';

const Navigation = () => {
    const { user, logout, isAuthenticated } = useAuth();
    const navigate = useNavigate();
    const location = useLocation();
    const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
    const [dropdownOpen, setDropdownOpen] = useState(false);
    const dropdownRef = useRef(null);

    let cartCount = 0;
    try {
        const cart = useCart();
        cartCount = cart.getItemCount();
    } catch {
        cartCount = 0;
    }

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (e) => {
            if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
                setDropdownOpen(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    // Close dropdown on route change
    useEffect(() => {
        setDropdownOpen(false);
        setMobileMenuOpen(false);
    }, [location.pathname]);

    const handleLogout = () => {
        logout();
        navigate('/login');
        setMobileMenuOpen(false);
        setDropdownOpen(false);
    };

    const isActive = (path) => location.pathname === path;
    const role = user?.role || 'user';

    // Don't show navigation on auth pages or dashboard pages
    if (['/login', '/register', '/forgot-password', '/admin', '/professional/dashboard'].includes(location.pathname)) {
        return null;
    }

    const getNavLinks = () => {
        if (role === 'admin') {
            return [
                { to: '/admin', label: 'Dashboard', icon: <FiSettings size={18} /> },
                { to: '/services', label: 'Services', icon: <FiGrid size={18} /> },
            ];
        }
        if (role === 'professional') {
            return [
                { to: '/professional/dashboard', label: 'Dashboard', icon: <FiBriefcase size={18} /> },
            ];
        }
        return [
            { to: '/', label: 'Home', icon: <FiHome size={18} /> },
            { to: '/services', label: 'Services', icon: <FiGrid size={18} /> },
            { to: '/search', label: 'Search', icon: <FiSearch size={18} /> },
        ];
    };

    const navLinks = getNavLinks();

    return (
        <nav className="navigation">
            <div className="container nav-container">
                <Link to={role === 'admin' ? '/admin' : role === 'professional' ? '/professional/dashboard' : '/'} className="logo">
                    <span className="logo-text">UrbanCo</span>
                </Link>

                {/* Desktop Navigation */}
                <div className="nav-links desktop-nav">
                    {navLinks.map((link) => (
                        <Link key={link.to} to={link.to} className={`nav-link ${isActive(link.to) ? 'active' : ''}`}>
                            {link.label}
                        </Link>
                    ))}
                </div>

                {/* Desktop Actions */}
                <div className="nav-actions desktop-nav">
                    {role === 'user' && (
                        <Link to="/cart" className="nav-icon-btn">
                            <FiShoppingCart />
                            {cartCount > 0 && <span className="badge-count">{cartCount}</span>}
                        </Link>
                    )}

                    {isAuthenticated && (
                        <div className="user-menu" ref={dropdownRef}>
                            <button
                                className="user-menu-button"
                                onClick={() => setDropdownOpen(!dropdownOpen)}
                            >
                                <div className="user-avatar">
                                    <FiUser size={14} />
                                </div>
                                <span>{user?.full_name || 'Account'}</span>
                            </button>
                            <div className={`user-dropdown ${dropdownOpen ? 'open' : ''}`}>
                                <Link to="/profile" className="dropdown-item" onClick={() => setDropdownOpen(false)}>
                                    <FiUser size={16} /> Profile
                                </Link>
                                {role === 'user' && (
                                    <Link to="/cart" className="dropdown-item" onClick={() => setDropdownOpen(false)}>
                                        <FiShoppingCart size={16} /> Cart
                                    </Link>
                                )}
                                <button onClick={handleLogout} className="dropdown-item text-error">
                                    <FiLogOut size={16} /> Logout
                                </button>
                            </div>
                        </div>
                    )}
                </div>

                {/* Mobile Menu Button */}
                <button className="mobile-menu-button" onClick={() => setMobileMenuOpen(!mobileMenuOpen)} aria-label="Toggle menu">
                    {mobileMenuOpen ? <FiX size={24} /> : <FiMenu size={24} />}
                </button>
            </div>

            {/* Mobile Menu */}
            {mobileMenuOpen && (
                <div className="mobile-menu">
                    {navLinks.map((link) => (
                        <Link key={link.to} to={link.to} className="mobile-nav-link" onClick={() => setMobileMenuOpen(false)}>
                            {link.icon} {link.label}
                        </Link>
                    ))}
                    {role === 'user' && (
                        <Link to="/cart" className="mobile-nav-link" onClick={() => setMobileMenuOpen(false)}>
                            <FiShoppingCart size={18} /> Cart {cartCount > 0 && `(${cartCount})`}
                        </Link>
                    )}
                    <Link to="/profile" className="mobile-nav-link" onClick={() => setMobileMenuOpen(false)}>
                        <FiUser size={18} /> Profile
                    </Link>
                    <button onClick={handleLogout} className="mobile-nav-link text-error">
                        <FiLogOut size={18} /> Logout
                    </button>
                </div>
            )}
        </nav>
    );
};

export default Navigation;
