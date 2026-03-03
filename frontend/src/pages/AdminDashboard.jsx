import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { serviceService } from '../services/serviceService';
import { authService } from '../services/authService';
import { useAuth } from '../context/AuthContext';
import { toast } from 'react-hot-toast';
import { FiPlus, FiGrid, FiTag, FiUsers, FiBriefcase, FiX, FiArrowLeft, FiHome, FiBarChart2, FiPackage, FiLogOut, FiUser, FiClock, FiPlay, FiCheckCircle } from 'react-icons/fi';
import './AdminDashboard.css';

const AdminDashboard = () => {
    const { user, logout } = useAuth();
    const navigate = useNavigate();
    const [categories, setCategories] = useState([]);
    const [services, setServices] = useState([]);
    const [stats, setStats] = useState(null);
    const [usersData, setUsersData] = useState(null);
    const [usersLoading, setUsersLoading] = useState(false);
    const [prosData, setProsData] = useState(null);
    const [prosLoading, setProsLoading] = useState(false);
    const [bookingsData, setBookingsData] = useState(null);
    const [bookingsLoading, setBookingsLoading] = useState(false);
    const [loading, setLoading] = useState(true);
    const [activePage, setActivePage] = useState('dashboard'); // dashboard, categories, services, users, professionals
    const [selectedCategory, setSelectedCategory] = useState(null);
    const [selectedService, setSelectedService] = useState(null);
    const [showModal, setShowModal] = useState(false);
    const [showLogoutConfirm, setShowLogoutConfirm] = useState(false);
    const [modalType, setModalType] = useState('');

    // Category form
    const [categoryForm, setCategoryForm] = useState({ name: '', description: '' });

    // Service form
    const [serviceForm, setServiceForm] = useState({
        name: '', category: '', description: '', price: '', duration_minutes: '', short_description: '',
    });

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        setLoading(true);
        // Fetch independently so one failure doesn't break everything
        try {
            const catRes = await serviceService.getCategories();
            console.log('Categories response:', catRes);
            const catList = Array.isArray(catRes) ? catRes : (catRes.results || catRes.data || []);
            console.log('Categories parsed:', catList.length, 'items');
            setCategories(catList);
        } catch (error) {
            console.error('Failed to fetch categories:', error.response?.status, error.message);
        }
        try {
            const svcRes = await serviceService.getServices();
            console.log('Services response:', svcRes);
            const svcList = svcRes.results || (Array.isArray(svcRes) ? svcRes : []);
            console.log('Services parsed:', svcList.length, 'items');
            setServices(svcList);
        } catch (error) {
            console.error('Failed to fetch services:', error.response?.status, error.message);
        }
        try {
            const statsRes = await authService.getAdminStats();
            console.log('Stats response:', statsRes);
            if (statsRes.success) setStats(statsRes.data);
        } catch (error) {
            console.error('Failed to fetch stats:', error.response?.status, error.message);
        }
        setLoading(false);
    };

    const openModal = (type) => {
        setModalType(type);
        setShowModal(true);
        if (type === 'category') setCategoryForm({ name: '', description: '' });
        if (type === 'service') setServiceForm({ name: '', category: selectedCategory ? selectedCategory.id : '', description: '', price: '', duration_minutes: '', short_description: '' });
    };

    const handleCreateCategory = async (e) => {
        e.preventDefault();
        try {
            const response = await serviceService.createCategory(categoryForm);
            if (response.success) {
                toast.success('Category created!');
                setShowModal(false);
                fetchData();
            }
        } catch (error) {
            toast.error(error.response?.data?.message || 'Failed to create category');
        }
    };

    const handleCreateService = async (e) => {
        e.preventDefault();
        try {
            const response = await serviceService.createService({
                ...serviceForm,
                price: parseFloat(serviceForm.price),
                duration_minutes: parseInt(serviceForm.duration_minutes),
            });
            if (response.success) {
                toast.success('Service created!');
                setShowModal(false);
                fetchData();
            }
        } catch (error) {
            toast.error(error.response?.data?.message || 'Failed to create service');
        }
    };

    // Fetch users on demand
    const fetchUsers = async () => {
        setUsersLoading(true);
        try {
            const res = await authService.getAdminUsers();
            if (res.success) setUsersData(res.data);
        } catch (error) {
            console.error('Failed to fetch users:', error);
        } finally {
            setUsersLoading(false);
        }
    };

    // Fetch professionals on demand
    const fetchProfessionals = async () => {
        setProsLoading(true);
        try {
            const res = await authService.getAdminProfessionals();
            const list = res.data || res.results || [];
            setProsData(list);
        } catch (error) {
            console.error('Failed to fetch professionals:', error);
        } finally {
            setProsLoading(false);
        }
    };

    // Fetch bookings on demand
    const fetchBookings = async () => {
        setBookingsLoading(true);
        try {
            const res = await authService.getAdminBookings();
            if (res.success) setBookingsData(res.data);
        } catch (error) {
            console.error('Failed to fetch bookings:', error);
        } finally {
            setBookingsLoading(false);
        }
    };

    const handleCategoryClick = (cat) => {
        setSelectedCategory(cat);
        setSelectedService(null);
        setActivePage('categoryDetail');
    };

    const handleServiceClick = (svc) => {
        setSelectedService(svc);
        setActivePage('serviceDetail');
    };

    const filteredServices = selectedCategory
        ? services.filter(s => s.category === selectedCategory.id || s.category_name === selectedCategory.name)
        : services;

    // Sidebar menu items
    const sidebarItems = [
        { key: 'dashboard', label: 'Dashboard', icon: <FiHome size={18} /> },
        { key: 'categories', label: 'Categories', icon: <FiGrid size={18} /> },
        { key: 'services', label: 'Services', icon: <FiTag size={18} /> },
        { key: 'users', label: 'Users', icon: <FiUsers size={18} /> },
        { key: 'professionals', label: 'Professionals', icon: <FiBriefcase size={18} /> },
        { key: 'bookings', label: 'Bookings', icon: <FiPackage size={18} /> },
    ];

    // Stats cards data
    const statsCards = stats ? [
        { label: 'Total Users', value: stats.total_users, icon: <FiUsers size={22} />, color: '#3B82F6' },
        { label: 'Professionals', value: stats.total_professionals, icon: <FiBriefcase size={22} />, color: '#8B5CF6' },
        { label: 'Categories', value: stats.total_categories, icon: <FiGrid size={22} />, color: '#F59E0B' },
        { label: 'Services', value: stats.total_services, icon: <FiTag size={22} />, color: '#10B981' },
        { label: 'Bookings', value: stats.total_bookings, icon: <FiPackage size={22} />, color: '#EF4444' },
    ] : [];

    return (
        <div className="admin-layout">
            {/* Sidebar */}
            <aside className="admin-sidebar">
                <div className="sidebar-header">
                    <FiBarChart2 size={20} />
                    <span>Admin Panel</span>
                </div>
                <nav className="sidebar-nav">
                    {sidebarItems.map((item) => (
                        <button
                            key={item.key}
                            className={`sidebar-item ${activePage === item.key ? 'active' : ''}`}
                            onClick={() => { setActivePage(item.key); setSelectedCategory(null); if (item.key === 'users' && !usersData) fetchUsers(); if (item.key === 'professionals' && !prosData) fetchProfessionals(); if (item.key === 'bookings' && !bookingsData) fetchBookings(); }}
                        >
                            {item.icon}
                            <span>{item.label}</span>
                        </button>
                    ))}
                </nav>
                <div className="sidebar-footer">
                    <div className="sidebar-profile clickable" onClick={() => setActivePage('profile')}>
                        <div className="sidebar-avatar">
                            <FiUser size={18} />
                        </div>
                        <div className="sidebar-profile-info">
                            <span className="sidebar-profile-name">{user?.full_name || 'Admin'}</span>
                            <span className="sidebar-profile-role">{user?.phone || 'admin'}</span>
                        </div>
                    </div>
                    <button className="sidebar-item logout-btn" onClick={() => setShowLogoutConfirm(true)}>
                        <FiLogOut size={18} />
                        <span>Logout</span>
                    </button>
                </div>
            </aside>

            {/* Main Content */}
            <div className="admin-main">
                {loading ? (
                    <div className="loading-state"><div className="spinner"></div><p>Loading...</p></div>
                ) : (
                    <>
                        {/* ========== DASHBOARD PAGE ========== */}
                        {activePage === 'dashboard' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">Dashboard Overview</h1>

                                {/* Stats Cards */}
                                <div className="stats-grid">
                                    {statsCards.map((card) => (
                                        <div key={card.label} className="stat-card">
                                            <div className="stat-icon" style={{ background: `${card.color}15`, color: card.color }}>
                                                {card.icon}
                                            </div>
                                            <div className="stat-info">
                                                <span className="stat-value">{card.value}</span>
                                                <span className="stat-label">{card.label}</span>
                                            </div>
                                        </div>
                                    ))}
                                </div>

                                {/* Quick Actions */}
                                <div className="dashboard-section">
                                    <h2 className="section-heading">Quick Actions</h2>
                                    <div className="quick-actions-grid">
                                        <button className="quick-action-card" onClick={() => { setActivePage('categories'); openModal('category'); }}>
                                            <div className="quick-action-icon" style={{ background: '#F59E0B15', color: '#F59E0B' }}><FiPlus size={20} /></div>
                                            <span>Add Category</span>
                                        </button>
                                        <button className="quick-action-card" onClick={() => { setActivePage('services'); openModal('service'); }}>
                                            <div className="quick-action-icon" style={{ background: '#10B98115', color: '#10B981' }}><FiPlus size={20} /></div>
                                            <span>Add Service</span>
                                        </button>
                                        <button className="quick-action-card" onClick={() => setActivePage('users')}>
                                            <div className="quick-action-icon" style={{ background: '#3B82F615', color: '#3B82F6' }}><FiUsers size={20} /></div>
                                            <span>View Users</span>
                                        </button>
                                        <button className="quick-action-card" onClick={() => setActivePage('professionals')}>
                                            <div className="quick-action-icon" style={{ background: '#8B5CF615', color: '#8B5CF6' }}><FiBriefcase size={20} /></div>
                                            <span>View Professionals</span>
                                        </button>
                                    </div>
                                </div>

                                {/* Category Overview */}
                                <div className="dashboard-section">
                                    <div className="section-header-row">
                                        <h2 className="section-heading">Category Overview</h2>
                                        <button className="btn-link" onClick={() => setActivePage('categories')}>View All →</button>
                                    </div>
                                    <div className="category-folder-grid">
                                        {categories.length > 0 ? categories.slice(0, 5).map((cat) => (
                                            <div key={cat.id} className="category-folder-card" onClick={() => handleCategoryClick(cat)}>
                                                <div className="folder-icon">📁</div>
                                                <span className="folder-name">{cat.name}</span>
                                                <span className="folder-count">{cat.service_count || 0} services</span>
                                            </div>
                                        )) : (
                                            <div className="empty-state"><p>No categories yet.</p></div>
                                        )}
                                    </div>
                                </div>

                                {/* Recent Services */}
                                <div className="dashboard-section">
                                    <div className="section-header-row">
                                        <h2 className="section-heading">Recent Services</h2>
                                        <button className="btn-link" onClick={() => setActivePage('services')}>View All →</button>
                                    </div>
                                    <div className="admin-table-wrapper">
                                        {services.length > 0 ? (
                                            <table className="admin-table">
                                                <thead>
                                                    <tr>
                                                        <th>Service</th>
                                                        <th>Category</th>
                                                        <th>Price</th>
                                                        <th>Status</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    {services.slice(0, 5).map((svc) => (
                                                        <tr key={svc.id} className="clickable-row" onClick={() => handleServiceClick(svc)}>
                                                            <td><strong>{svc.name}</strong></td>
                                                            <td>{svc.category_name || '—'}</td>
                                                            <td>₹{svc.price}</td>
                                                            <td>
                                                                <span className={`badge ${svc.is_active !== false ? 'badge-success' : 'badge-error'}`}>
                                                                    {svc.is_active !== false ? 'Active' : 'Inactive'}
                                                                </span>
                                                            </td>
                                                        </tr>
                                                    ))}
                                                </tbody>
                                            </table>
                                        ) : (
                                            <div className="empty-state"><p>No services yet.</p></div>
                                        )}
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* ========== CATEGORIES PAGE ========== */}
                        {activePage === 'categories' && (
                            <div className="admin-page">
                                <div className="admin-page-header">
                                    <h1 className="admin-page-title">Categories</h1>
                                    <button className="btn btn-primary" onClick={() => openModal('category')}>
                                        <FiPlus size={16} /> Add Category
                                    </button>
                                </div>
                                <div className="admin-table-wrapper">
                                    {categories.length > 0 ? (
                                        <table className="admin-table">
                                            <thead>
                                                <tr>
                                                    <th>Category</th>
                                                    <th>Description</th>
                                                    <th>Services</th>
                                                    <th>Featured</th>
                                                    <th>Status</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {categories.map((cat) => (
                                                    <tr key={cat.id} className="clickable-row" onClick={() => handleCategoryClick(cat)}>
                                                        <td><strong>{cat.icon || '📁'} {cat.name}</strong></td>
                                                        <td><span className="text-muted">{cat.description || '—'}</span></td>
                                                        <td><span className="badge badge-info">{cat.service_count || 0} services</span></td>
                                                        <td>
                                                            <span className={`badge ${cat.is_featured ? 'badge-warning' : 'badge-info'}`}>
                                                                {cat.is_featured ? '⭐ Featured' : 'Regular'}
                                                            </span>
                                                        </td>
                                                        <td><span className="badge badge-success">Active</span></td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                    ) : (
                                        <div className="empty-state"><p>No categories yet. Create one!</p></div>
                                    )}
                                </div>
                            </div>
                        )}

                        {/* ========== SERVICES PAGE ========== */}
                        {activePage === 'services' && (
                            <div className="admin-page">
                                <div className="admin-page-header">
                                    <h1 className="admin-page-title">
                                        {selectedCategory ? `Services in: ${selectedCategory.name}` : 'All Services'}
                                    </h1>
                                    <div style={{ display: 'flex', gap: 'var(--spacing-3)' }}>
                                        {selectedCategory && (
                                            <button className="btn-back" onClick={() => { setSelectedCategory(null); setActivePage('categories'); }}>
                                                <FiArrowLeft size={16} /> Back
                                            </button>
                                        )}
                                        <button className="btn btn-primary" onClick={() => openModal('service')}>
                                            <FiPlus size={16} /> Add Service
                                        </button>
                                    </div>
                                </div>
                                <div className="admin-table-wrapper">
                                    {filteredServices.length > 0 ? (
                                        <table className="admin-table">
                                            <thead>
                                                <tr>
                                                    <th>Service</th>
                                                    {!selectedCategory && <th>Category</th>}
                                                    <th>Price</th>
                                                    <th>Duration</th>
                                                    <th>Status</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {filteredServices.map((svc) => (
                                                    <tr key={svc.id} className="clickable-row" onClick={() => handleServiceClick(svc)}>
                                                        <td>
                                                            <strong>{svc.name}</strong>
                                                            <br /><span className="text-sm text-muted">{svc.short_description || ''}</span>
                                                        </td>
                                                        {!selectedCategory && <td>{svc.category_name || '—'}</td>}
                                                        <td>₹{svc.price}</td>
                                                        <td>{svc.duration_minutes || 60} min</td>
                                                        <td>
                                                            <span className={`badge ${svc.is_active !== false ? 'badge-success' : 'badge-error'}`}>
                                                                {svc.is_active !== false ? 'Active' : 'Inactive'}
                                                            </span>
                                                        </td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                    ) : (
                                        <div className="empty-state"><p>{selectedCategory ? `No services in ${selectedCategory.name} yet.` : 'No services yet. Create one!'}</p></div>
                                    )}
                                </div>
                            </div>
                        )}

                        {/* ========== CATEGORY DETAIL PAGE ========== */}
                        {activePage === 'categoryDetail' && selectedCategory && (
                            <div className="admin-page">
                                <div className="admin-page-header">
                                    <h1 className="admin-page-title">Category Detail</h1>
                                    <button className="btn-back" onClick={() => { setSelectedCategory(null); setActivePage('categories'); }}>
                                        <FiArrowLeft size={16} /> Back to Categories
                                    </button>
                                </div>
                                <div className="detail-card">
                                    <div className="detail-header">
                                        <span className="detail-icon">📁</span>
                                        <div>
                                            <h2 className="detail-title">{selectedCategory.name}</h2>
                                            <span className="detail-slug">/{selectedCategory.slug}</span>
                                        </div>
                                    </div>
                                    <div className="detail-grid">
                                        <div className="detail-item">
                                            <span className="detail-label">Description</span>
                                            <span className="detail-value">{selectedCategory.description || 'No description'}</span>
                                        </div>
                                        <div className="detail-item">
                                            <span className="detail-label">Services</span>
                                            <span className="detail-value">{selectedCategory.service_count || 0} services</span>
                                        </div>
                                        <div className="detail-item">
                                            <span className="detail-label">Featured</span>
                                            <span className="detail-value">
                                                <span className={`badge ${selectedCategory.is_featured ? 'badge-warning' : 'badge-info'}`}>
                                                    {selectedCategory.is_featured ? '⭐ Featured' : 'Regular'}
                                                </span>
                                            </span>
                                        </div>
                                        <div className="detail-item">
                                            <span className="detail-label">Status</span>
                                            <span className="detail-value"><span className="badge badge-success">Active</span></span>
                                        </div>
                                    </div>
                                </div>

                                {/* Services in this category */}
                                <div className="dashboard-section" style={{ marginTop: 'var(--spacing-6)' }}>
                                    <h2 className="section-heading">Services in {selectedCategory.name}</h2>
                                    <div className="admin-table-wrapper">
                                        {filteredServices.length > 0 ? (
                                            <table className="admin-table">
                                                <thead>
                                                    <tr>
                                                        <th>Service</th>
                                                        <th>Price</th>
                                                        <th>Duration</th>
                                                        <th>Status</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    {filteredServices.map((svc) => (
                                                        <tr key={svc.id} className="clickable-row" onClick={() => handleServiceClick(svc)}>
                                                            <td>
                                                                <strong>{svc.name}</strong>
                                                                <br /><span className="text-sm text-muted">{svc.short_description || ''}</span>
                                                            </td>
                                                            <td>₹{svc.price}</td>
                                                            <td>{svc.duration_minutes || 60} min</td>
                                                            <td>
                                                                <span className={`badge ${svc.is_active !== false ? 'badge-success' : 'badge-error'}`}>
                                                                    {svc.is_active !== false ? 'Active' : 'Inactive'}
                                                                </span>
                                                            </td>
                                                        </tr>
                                                    ))}
                                                </tbody>
                                            </table>
                                        ) : (
                                            <div className="empty-state"><p>No services in this category yet.</p></div>
                                        )}
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* ========== SERVICE DETAIL PAGE ========== */}
                        {activePage === 'serviceDetail' && selectedService && (
                            <div className="admin-page">
                                <div className="admin-page-header">
                                    <h1 className="admin-page-title">Service Detail</h1>
                                    <button className="btn-back" onClick={() => { setSelectedService(null); setActivePage('services'); }}>
                                        <FiArrowLeft size={16} /> Back to Services
                                    </button>
                                </div>
                                <div className="detail-card">
                                    <div className="detail-header">
                                        <span className="detail-icon">🔧</span>
                                        <div>
                                            <h2 className="detail-title">{selectedService.name}</h2>
                                            <span className="detail-slug">{selectedService.category_name || 'Uncategorized'}</span>
                                        </div>
                                    </div>
                                    <div className="detail-grid">
                                        <div className="detail-item">
                                            <span className="detail-label">Price</span>
                                            <span className="detail-value detail-price">₹{selectedService.price}</span>
                                        </div>
                                        {selectedService.discounted_price && (
                                            <div className="detail-item">
                                                <span className="detail-label">Discounted Price</span>
                                                <span className="detail-value detail-price" style={{ color: '#10B981' }}>₹{selectedService.discounted_price}</span>
                                            </div>
                                        )}
                                        <div className="detail-item">
                                            <span className="detail-label">Duration</span>
                                            <span className="detail-value">{selectedService.duration_minutes || 60} minutes</span>
                                        </div>
                                        <div className="detail-item">
                                            <span className="detail-label">Featured</span>
                                            <span className="detail-value">
                                                <span className={`badge ${selectedService.is_featured ? 'badge-warning' : 'badge-info'}`}>
                                                    {selectedService.is_featured ? '⭐ Featured' : 'Regular'}
                                                </span>
                                            </span>
                                        </div>
                                        <div className="detail-item">
                                            <span className="detail-label">Status</span>
                                            <span className="detail-value">
                                                <span className={`badge ${selectedService.is_active !== false ? 'badge-success' : 'badge-error'}`}>
                                                    {selectedService.is_active !== false ? 'Active' : 'Inactive'}
                                                </span>
                                            </span>
                                        </div>
                                    </div>
                                    {selectedService.short_description && (
                                        <div className="detail-section">
                                            <span className="detail-label">Short Description</span>
                                            <p className="detail-text">{selectedService.short_description}</p>
                                        </div>
                                    )}
                                    {selectedService.description && (
                                        <div className="detail-section">
                                            <span className="detail-label">Full Description</span>
                                            <p className="detail-text">{selectedService.description}</p>
                                        </div>
                                    )}
                                    {selectedService.inclusions && selectedService.inclusions.length > 0 && (
                                        <div className="detail-section">
                                            <span className="detail-label">Inclusions</span>
                                            <ul className="detail-list">
                                                {selectedService.inclusions.map((item, i) => (
                                                    <li key={i}><FiCheckCircle size={14} style={{ color: '#10B981' }} /> {item}</li>
                                                ))}
                                            </ul>
                                        </div>
                                    )}
                                    {selectedService.exclusions && selectedService.exclusions.length > 0 && (
                                        <div className="detail-section">
                                            <span className="detail-label">Exclusions</span>
                                            <ul className="detail-list">
                                                {selectedService.exclusions.map((item, i) => (
                                                    <li key={i}><FiX size={14} style={{ color: '#EF4444' }} /> {item}</li>
                                                ))}
                                            </ul>
                                        </div>
                                    )}
                                </div>
                            </div>
                        )}
                        {/* ========== USERS PAGE ========== */}
                        {activePage === 'users' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">Users</h1>

                                {/* Gender Stats */}
                                <div className="stats-grid">
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#3B82F615', color: '#3B82F6' }}>
                                            <FiUsers size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{usersData?.total || stats?.total_users || 0}</span>
                                            <span className="stat-label">Total Users</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#3B82F615', color: '#3B82F6' }}>
                                            <span style={{ fontSize: '18px' }}>♂</span>
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{usersData?.gender_counts?.male || 0}</span>
                                            <span className="stat-label">Male</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#EC489915', color: '#EC4899' }}>
                                            <span style={{ fontSize: '18px' }}>♀</span>
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{usersData?.gender_counts?.female || 0}</span>
                                            <span className="stat-label">Female</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#6B728015', color: '#6B7280' }}>
                                            <span style={{ fontSize: '18px' }}>⚧</span>
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{usersData?.gender_counts?.other || 0}</span>
                                            <span className="stat-label">Other</span>
                                        </div>
                                    </div>
                                </div>

                                {/* Users Table */}
                                {usersLoading ? (
                                    <div className="loading-state"><div className="spinner"></div><p>Loading users...</p></div>
                                ) : usersData ? (
                                    <div className="admin-table-wrapper">
                                        {usersData.users.length > 0 ? (
                                            <table className="admin-table">
                                                <thead>
                                                    <tr>
                                                        <th>Name</th>
                                                        <th>Phone</th>
                                                        <th>Email</th>
                                                        <th>Gender</th>
                                                        <th>Status</th>
                                                        <th>Joined</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    {usersData.users.map((u) => (
                                                        <tr key={u.id}>
                                                            <td><strong>{u.full_name || '—'}</strong></td>
                                                            <td>{u.phone}</td>
                                                            <td>{u.email || '—'}</td>
                                                            <td>
                                                                <span className={`badge ${u.gender === 'male' ? 'badge-info' : u.gender === 'female' ? 'badge-success' : 'badge-warning'}`}>
                                                                    {u.gender === 'male' ? '♂ Male' : u.gender === 'female' ? '♀ Female' : u.gender === 'other' ? '⚧ Other' : 'Not set'}
                                                                </span>
                                                            </td>
                                                            <td>
                                                                <span className={`badge ${u.is_active ? 'badge-success' : 'badge-error'}`}>
                                                                    {u.is_active ? 'Active' : 'Inactive'}
                                                                </span>
                                                            </td>
                                                            <td>{u.created_at}</td>
                                                        </tr>
                                                    ))}
                                                </tbody>
                                            </table>
                                        ) : (
                                            <div className="empty-state"><p>No users found.</p></div>
                                        )}
                                    </div>
                                ) : (
                                    <div className="empty-state"><p>Click to load user data.</p></div>
                                )}
                            </div>
                        )}

                        {/* ========== PROFESSIONALS PAGE ========== */}
                        {activePage === 'professionals' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">Professionals</h1>

                                {/* Stats */}
                                <div className="stats-grid">
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#8B5CF615', color: '#8B5CF6' }}>
                                            <FiBriefcase size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{prosData?.length || stats?.total_professionals || 0}</span>
                                            <span className="stat-label">Total</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#10B98115', color: '#10B981' }}>
                                            <span style={{ fontSize: '18px' }}>✅</span>
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{prosData?.filter(p => p.is_verified).length || 0}</span>
                                            <span className="stat-label">Verified</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#3B82F615', color: '#3B82F6' }}>
                                            <span style={{ fontSize: '18px' }}>🟢</span>
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{prosData?.filter(p => p.is_available).length || 0}</span>
                                            <span className="stat-label">Available</span>
                                        </div>
                                    </div>
                                </div>

                                {/* Professionals Table */}
                                {prosLoading ? (
                                    <div className="loading-state"><div className="spinner"></div><p>Loading professionals...</p></div>
                                ) : prosData ? (
                                    <div className="admin-table-wrapper">
                                        {prosData.length > 0 ? (
                                            <table className="admin-table">
                                                <thead>
                                                    <tr>
                                                        <th>Name</th>
                                                        <th>Phone</th>
                                                        <th>City</th>
                                                        <th>Rating</th>
                                                        <th>Jobs</th>
                                                        <th>Verified</th>
                                                        <th>Available</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    {prosData.map((p) => (
                                                        <tr key={p.id}>
                                                            <td><strong>{p.user?.full_name || p.user?.phone || '—'}</strong></td>
                                                            <td>{p.user?.phone || '—'}</td>
                                                            <td>{p.city || '—'}</td>
                                                            <td>⭐ {p.average_rating || '0.00'}</td>
                                                            <td>{p.total_jobs_completed || 0}</td>
                                                            <td>
                                                                <span className={`badge ${p.is_verified ? 'badge-success' : 'badge-warning'}`}>
                                                                    {p.is_verified ? 'Verified' : 'Pending'}
                                                                </span>
                                                            </td>
                                                            <td>
                                                                <span className={`badge ${p.is_available ? 'badge-success' : 'badge-error'}`}>
                                                                    {p.is_available ? 'Online' : 'Offline'}
                                                                </span>
                                                            </td>
                                                        </tr>
                                                    ))}
                                                </tbody>
                                            </table>
                                        ) : (
                                            <div className="empty-state"><p>No professionals found.</p></div>
                                        )}
                                    </div>
                                ) : (
                                    <div className="empty-state"><p>Click to load professional data.</p></div>
                                )}
                            </div>
                        )}

                        {/* ========== BOOKINGS PAGE ========== */}
                        {activePage === 'bookings' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">Bookings</h1>

                                {/* Status Stats */}
                                <div className="stats-grid">
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#3B82F615', color: '#3B82F6' }}>
                                            <FiPackage size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{bookingsData?.total || 0}</span>
                                            <span className="stat-label">Total</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#F59E0B15', color: '#F59E0B' }}>
                                            <FiClock size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{(bookingsData?.status_counts?.pending || 0) + (bookingsData?.status_counts?.searching || 0)}</span>
                                            <span className="stat-label">Pending</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#8B5CF615', color: '#8B5CF6' }}>
                                            <FiPlay size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{bookingsData?.status_counts?.in_progress || 0}</span>
                                            <span className="stat-label">In Progress</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#10B98115', color: '#10B981' }}>
                                            <FiCheckCircle size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{bookingsData?.status_counts?.completed || 0}</span>
                                            <span className="stat-label">Completed</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#EF444415', color: '#EF4444' }}>
                                            <FiX size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{bookingsData?.status_counts?.cancelled || 0}</span>
                                            <span className="stat-label">Cancelled</span>
                                        </div>
                                    </div>
                                </div>

                                {/* Bookings Table */}
                                {bookingsLoading ? (
                                    <div className="loading-state"><div className="spinner"></div><p>Loading bookings...</p></div>
                                ) : bookingsData ? (
                                    <div className="admin-table-wrapper">
                                        {bookingsData.bookings.length > 0 ? (
                                            <table className="admin-table">
                                                <thead>
                                                    <tr>
                                                        <th>Booking ID</th>
                                                        <th>Customer</th>
                                                        <th>Service</th>
                                                        <th>Professional</th>
                                                        <th>Status</th>
                                                        <th>Amount</th>
                                                        <th>Scheduled</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    {bookingsData.bookings.map((b) => (
                                                        <tr key={b.id}>
                                                            <td><strong>{b.booking_id}</strong></td>
                                                            <td>{b.customer_name}</td>
                                                            <td>{b.service_name}</td>
                                                            <td>{b.professional_name}</td>
                                                            <td>
                                                                <span className={`badge ${b.status === 'completed' ? 'badge-success' :
                                                                    b.status === 'cancelled' ? 'badge-error' :
                                                                        b.status === 'in_progress' ? 'badge-info' :
                                                                            'badge-warning'
                                                                    }`}>
                                                                    {b.status?.replace('_', ' ')}
                                                                </span>
                                                            </td>
                                                            <td>₹{b.total_amount}</td>
                                                            <td>{b.scheduled_at}</td>
                                                        </tr>
                                                    ))}
                                                </tbody>
                                            </table>
                                        ) : (
                                            <div className="empty-state"><p>No bookings found.</p></div>
                                        )}
                                    </div>
                                ) : (
                                    <div className="empty-state"><p>Click to load booking data.</p></div>
                                )}
                            </div>
                        )}

                        {/* ========== PROFILE PAGE ========== */}
                        {activePage === 'profile' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">My Profile</h1>
                                <div className="profile-detail-card">
                                    <div className="profile-detail-avatar">
                                        <FiUser size={40} />
                                    </div>
                                    <h2 className="profile-detail-name">{user?.full_name || 'Admin'}</h2>
                                    <span className="badge badge-info" style={{ marginBottom: 'var(--spacing-6)' }}>{user?.role || 'admin'}</span>
                                    <div className="profile-detail-grid">
                                        <div className="profile-detail-item">
                                            <span className="profile-detail-label">Phone</span>
                                            <span className="profile-detail-value">{user?.phone || '—'}</span>
                                        </div>
                                        <div className="profile-detail-item">
                                            <span className="profile-detail-label">Email</span>
                                            <span className="profile-detail-value">{user?.email || '—'}</span>
                                        </div>
                                        <div className="profile-detail-item">
                                            <span className="profile-detail-label">Full Name</span>
                                            <span className="profile-detail-value">{user?.full_name || '—'}</span>
                                        </div>
                                        <div className="profile-detail-item">
                                            <span className="profile-detail-label">Role</span>
                                            <span className="profile-detail-value" style={{ textTransform: 'capitalize' }}>{user?.role || '—'}</span>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}                    </>
                )}
            </div>

            {/* Modal */}
            {showModal && (
                <div className="modal-overlay" onClick={() => setShowModal(false)}>
                    <div className="modal-card" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>{modalType === 'category' ? 'Create Category' : 'Create Service'}</h2>
                            <button className="btn-icon" onClick={() => setShowModal(false)}><FiX size={20} /></button>
                        </div>

                        {modalType === 'category' ? (
                            <form onSubmit={handleCreateCategory} className="modal-form">
                                <div className="form-group">
                                    <label className="form-label">Category Name</label>
                                    <input className="input" placeholder="e.g. AC & Appliance Repair" value={categoryForm.name} onChange={(e) => setCategoryForm({ ...categoryForm, name: e.target.value })} required />
                                </div>
                                <div className="form-group">
                                    <label className="form-label">Description</label>
                                    <textarea className="input" rows="3" placeholder="Brief description" value={categoryForm.description} onChange={(e) => setCategoryForm({ ...categoryForm, description: e.target.value })} />
                                </div>
                                <button type="submit" className="btn btn-primary w-full">Create Category</button>
                            </form>
                        ) : (
                            <form onSubmit={handleCreateService} className="modal-form">
                                <div className="form-group">
                                    <label className="form-label">Service Name</label>
                                    <input className="input" placeholder="e.g. AC Repair" value={serviceForm.name} onChange={(e) => setServiceForm({ ...serviceForm, name: e.target.value })} required />
                                </div>
                                {selectedCategory ? (
                                    <div className="form-group">
                                        <label className="form-label">Category</label>
                                        <div className="input" style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)', cursor: 'default' }}>{selectedCategory.name}</div>
                                    </div>
                                ) : (
                                    <div className="form-group">
                                        <label className="form-label">Category</label>
                                        <select className="input" value={serviceForm.category} onChange={(e) => setServiceForm({ ...serviceForm, category: e.target.value })} required>
                                            <option value="">Select Category</option>
                                            {categories.map((cat) => (
                                                <option key={cat.id} value={cat.id}>{cat.name}</option>
                                            ))}
                                        </select>
                                    </div>
                                )}
                                <div className="form-group">
                                    <label className="form-label">Short Description</label>
                                    <input className="input" placeholder="Brief summary" value={serviceForm.short_description} onChange={(e) => setServiceForm({ ...serviceForm, short_description: e.target.value })} />
                                </div>
                                <div className="form-group">
                                    <label className="form-label">Description</label>
                                    <textarea className="input" rows="3" placeholder="Full description" value={serviceForm.description} onChange={(e) => setServiceForm({ ...serviceForm, description: e.target.value })} />
                                </div>
                                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 'var(--spacing-4)' }}>
                                    <div className="form-group">
                                        <label className="form-label">Price (₹)</label>
                                        <input type="number" className="input" placeholder="799" value={serviceForm.price} onChange={(e) => setServiceForm({ ...serviceForm, price: e.target.value })} required />
                                    </div>
                                    <div className="form-group">
                                        <label className="form-label">Duration (min)</label>
                                        <input type="number" className="input" placeholder="60" value={serviceForm.duration_minutes} onChange={(e) => setServiceForm({ ...serviceForm, duration_minutes: e.target.value })} required />
                                    </div>
                                </div>
                                <button type="submit" className="btn btn-primary w-full">Create Service</button>
                            </form>
                        )}
                    </div>
                </div>
            )}
            {/* Logout Confirmation */}
            {showLogoutConfirm && (
                <div className="modal-overlay" onClick={() => setShowLogoutConfirm(false)}>
                    <div className="modal-card logout-confirm-card" onClick={(e) => e.stopPropagation()}>
                        <div className="logout-confirm-icon">
                            <FiLogOut size={28} />
                        </div>
                        <h2>Confirm Logout</h2>
                        <p className="logout-confirm-text">Are you sure you want to logout from the admin panel?</p>
                        <div className="logout-confirm-actions">
                            <button className="btn btn-cancel" onClick={() => setShowLogoutConfirm(false)}>Cancel</button>
                            <button className="btn btn-danger" onClick={() => { logout(); navigate('/login'); }}>Logout</button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default AdminDashboard;
