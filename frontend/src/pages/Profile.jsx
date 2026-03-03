import { useAuth } from '../context/AuthContext';
import { Link, useNavigate } from 'react-router-dom';
import { FiUser, FiPhone, FiMail, FiCalendar, FiStar, FiBell, FiSettings, FiLogOut, FiChevronRight, FiEdit } from 'react-icons/fi';
import { toast } from 'react-hot-toast';
import './Profile.css';

const Profile = () => {
    const { user, logout, isAuthenticated } = useAuth();
    const navigate = useNavigate();

    if (!isAuthenticated) {
        return (
            <div className="profile-page">
                <div className="container">
                    <div className="profile-login-prompt">
                        <FiUser size={48} />
                        <h2>Login to view your profile</h2>
                        <p>Access your bookings, reviews, and account settings</p>
                        <Link to="/login" className="btn btn-primary btn-lg">Login</Link>
                    </div>
                </div>
            </div>
        );
    }

    const handleLogout = () => {
        logout();
        toast.success('Logged out successfully');
        navigate('/');
    };

    const menuItems = [
        { icon: <FiCalendar />, label: 'My Bookings', desc: 'View your booking history', to: '/bookings' },
        { icon: <FiStar />, label: 'My Reviews', desc: 'Reviews you have given', to: '/reviews' },
        { icon: <FiBell />, label: 'Notifications', desc: 'Your notifications', to: '/notifications' },
        { icon: <FiSettings />, label: 'Settings', desc: 'Account preferences', to: '/settings' },
    ];

    return (
        <div className="profile-page">
            <div className="container">
                <div className="profile-layout">
                    {/* Profile Header Card */}
                    <div className="profile-header-card">
                        <div className="profile-avatar">
                            {user?.profile_image ? (
                                <img src={user.profile_image} alt={user.full_name} />
                            ) : (
                                <span>{(user?.full_name || 'U').charAt(0).toUpperCase()}</span>
                            )}
                        </div>
                        <div className="profile-info">
                            <h1 className="profile-name">{user?.full_name || 'User'}</h1>
                            <p className="profile-role">
                                <span className="badge badge-primary">{user?.role || 'Customer'}</span>
                            </p>
                        </div>
                        <button className="btn btn-outline btn-sm">
                            <FiEdit size={14} /> Edit Profile
                        </button>
                    </div>

                    {/* Contact Info */}
                    <div className="profile-card">
                        <h3>Contact Information</h3>
                        <div className="contact-list">
                            <div className="contact-item">
                                <FiPhone className="contact-icon" />
                                <div>
                                    <span className="contact-label">Phone</span>
                                    <span className="contact-value">{user?.phone || 'Not provided'}</span>
                                </div>
                            </div>
                            <div className="contact-item">
                                <FiMail className="contact-icon" />
                                <div>
                                    <span className="contact-label">Email</span>
                                    <span className="contact-value">{user?.email || 'Not provided'}</span>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Menu Items */}
                    <div className="profile-card">
                        <div className="profile-menu">
                            {menuItems.map((item) => (
                                <Link key={item.label} to={item.to} className="profile-menu-item">
                                    <div className="menu-item-icon">{item.icon}</div>
                                    <div className="menu-item-info">
                                        <strong>{item.label}</strong>
                                        <span>{item.desc}</span>
                                    </div>
                                    <FiChevronRight className="menu-item-arrow" />
                                </Link>
                            ))}
                        </div>
                    </div>

                    {/* Logout */}
                    <button className="btn btn-danger w-full" onClick={handleLogout}>
                        <FiLogOut /> Logout
                    </button>
                </div>
            </div>
        </div>
    );
};

export default Profile;
