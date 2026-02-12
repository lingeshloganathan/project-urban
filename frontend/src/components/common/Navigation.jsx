import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { FiUser, FiLogOut, FiMenu, FiX } from 'react-icons/fi';
import { useState } from 'react';
import './Navigation.css';

const Navigation = () => {
    const { user, logout, isAuthenticated } = useAuth();
    const navigate = useNavigate();
    const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

    const handleLogout = () => {
        logout();
        navigate('/login');
        setMobileMenuOpen(false);
    };

    const toggleMobileMenu = () => {
        setMobileMenuOpen(!mobileMenuOpen);
    };

    return (
        <nav className="navigation glass-elevated">
            <div className="container nav-container">
                <Link to="/" className="logo">
                    <span className="logo-text text-gradient">UrbanCo</span>
                </Link>

                {/* Desktop Navigation */}
                <div className="nav-links desktop-nav">
                    <Link to="/services" className="nav-link">
                        Services
                    </Link>
                    {isAuthenticated && user?.role === 'user' && (
                        <Link to="/bookings" className="nav-link">
                            My Bookings
                        </Link>
                    )}
                    {isAuthenticated && user?.role === 'professional' && (
                        <Link to="/professional/dashboard" className="nav-link">
                            Dashboard
                        </Link>
                    )}
                    {isAuthenticated && user?.role === 'admin' && (
                        <Link to="/admin" className="nav-link">
                            Admin
                        </Link>
                    )}
                </div>

                {/* User Menu */}
                <div className="nav-actions desktop-nav">
                    {isAuthenticated ? (
                        <div className="user-menu">
                            <button className="user-menu-button">
                                <FiUser />
                                <span>{user?.full_name || user?.phone}</span>
                            </button>
                            <div className="user-dropdown glass">
                                <Link to="/profile" className="dropdown-item">
                                    Profile
                                </Link>
                                <button onClick={handleLogout} className="dropdown-item">
                                    <FiLogOut />
                                    Logout
                                </button>
                            </div>
                        </div>
                    ) : (
                        <>
                            <Link to="/login" className="btn btn-ghost btn-sm">
                                Login
                            </Link>
                            <Link to="/register" className="btn btn-primary btn-sm">
                                Register
                            </Link>
                        </>
                    )}
                </div>

                {/* Mobile Menu Button */}
                <button
                    className="mobile-menu-button"
                    onClick={toggleMobileMenu}
                    aria-label="Toggle menu"
                >
                    {mobileMenuOpen ? <FiX size={24} /> : <FiMenu size={24} />}
                </button>
            </div>

            {/* Mobile Menu */}
            {mobileMenuOpen && (
                <div className="mobile-menu glass">
                    <Link
                        to="/services"
                        className="mobile-nav-link"
                        onClick={() => setMobileMenuOpen(false)}
                    >
                        Services
                    </Link>
                    {isAuthenticated && user?.role === 'user' && (
                        <Link
                            to="/bookings"
                            className="mobile-nav-link"
                            onClick={() => setMobileMenuOpen(false)}
                        >
                            My Bookings
                        </Link>
                    )}
                    {isAuthenticated && user?.role === 'professional' && (
                        <Link
                            to="/professional/dashboard"
                            className="mobile-nav-link"
                            onClick={() => setMobileMenuOpen(false)}
                        >
                            Dashboard
                        </Link>
                    )}
                    {!isAuthenticated && (
                        <>
                            <Link
                                to="/login"
                                className="mobile-nav-link"
                                onClick={() => setMobileMenuOpen(false)}
                            >
                                Login
                            </Link>
                            <Link
                                to="/register"
                                className="mobile-nav-link"
                                onClick={() => setMobileMenuOpen(false)}
                            >
                                Register
                            </Link>
                        </>
                    )}
                    {isAuthenticated && (
                        <button onClick={handleLogout} className="mobile-nav-link text-error">
                            <FiLogOut />
                            Logout
                        </button>
                    )}
                </div>
            )}
        </nav>
    );
};

export default Navigation;
