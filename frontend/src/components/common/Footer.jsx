import { Link, useLocation } from 'react-router-dom';
import { FiMail, FiPhone, FiMapPin } from 'react-icons/fi';
import './Footer.css';

const Footer = () => {
    const location = useLocation();

    // Hide footer on auth pages and dashboard pages
    if (['/login', '/register', '/forgot-password', '/admin', '/professional/dashboard'].includes(location.pathname)) {
        return null;
    }

    return (
        <footer className="footer">
            <div className="container">
                <div className="footer-grid">
                    <div className="footer-brand">
                        <h3 className="footer-logo">UrbanCo</h3>
                        <p className="footer-tagline">
                            Quality home services at your doorstep. Book verified professionals for all your needs.
                        </p>
                    </div>

                    <div className="footer-links-group">
                        <h4 className="footer-heading">Company</h4>
                        <div className="footer-links">
                            <Link to="/about">About Us</Link>
                            <Link to="/services">Services</Link>
                            <Link to="/careers">Careers</Link>
                        </div>
                    </div>

                    <div className="footer-links-group">
                        <h4 className="footer-heading">Support</h4>
                        <div className="footer-links">
                            <Link to="/help">Help Center</Link>
                            <Link to="/terms">Terms of Service</Link>
                            <Link to="/privacy">Privacy Policy</Link>
                        </div>
                    </div>

                    <div className="footer-links-group">
                        <h4 className="footer-heading">Contact</h4>
                        <div className="footer-contact">
                            <span><FiPhone size={14} /> +91 98765 43210</span>
                            <span><FiMail size={14} /> support@urbanco.com</span>
                            <span><FiMapPin size={14} /> Bangalore, India</span>
                        </div>
                    </div>
                </div>

                <div className="footer-bottom">
                    <p>© 2026 UrbanCo. All rights reserved.</p>
                </div>
            </div>
        </footer>
    );
};

export default Footer;
