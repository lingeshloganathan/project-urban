import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { bookingService } from '../services/bookingService';
import { useAuth } from '../context/AuthContext';
import { toast } from 'react-hot-toast';
import {
    FiCheck, FiX, FiClock, FiUser, FiMapPin, FiCalendar,
    FiPlay, FiCheckCircle, FiHome, FiInbox, FiBriefcase,
    FiLogOut, FiBarChart2
} from 'react-icons/fi';
import './AdminDashboard.css';
import './ProfessionalDashboard.css';

const ProfessionalDashboard = () => {
    const { user, logout } = useAuth();
    const navigate = useNavigate();
    const [jobRequests, setJobRequests] = useState([]);
    const [activeJobs, setActiveJobs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [activePage, setActivePage] = useState('dashboard');
    const [showLogoutConfirm, setShowLogoutConfirm] = useState(false);

    useEffect(() => {
        fetchJobs();
    }, []);

    // Helper to extract array from DRF paginated or plain response
    const extractList = (res) => {
        if (Array.isArray(res)) return res;
        if (res?.results) return res.results;
        if (res?.data && Array.isArray(res.data)) return res.data;
        return [];
    };

    const fetchJobs = async () => {
        setLoading(true);
        try {
            const requestsRes = await bookingService.getProfessionalRequests();
            console.log('Requests response:', requestsRes);
            setJobRequests(extractList(requestsRes));
        } catch (error) {
            console.error('Failed to fetch requests:', error.response?.status, error.message);
            toast.error('Failed to load job requests');
        }
        try {
            const jobsRes = await bookingService.getProfessionalJobs();
            console.log('Jobs response:', jobsRes);
            setActiveJobs(extractList(jobsRes));
        } catch (error) {
            console.error('Failed to fetch jobs:', error.response?.status, error.message);
            toast.error('Failed to load active jobs');
        }
        setLoading(false);
    };

    const handleAccept = async (bookingId) => {
        try {
            await bookingService.acceptJob(bookingId);
            toast.success('Job accepted!');
            fetchJobs();
        } catch (error) {
            toast.error('Failed to accept job');
        }
    };

    const handleReject = async (bookingId) => {
        try {
            await bookingService.rejectJob(bookingId);
            toast.success('Job rejected');
            fetchJobs();
        } catch (error) {
            toast.error('Failed to reject job');
        }
    };

    const handleStart = async (bookingId) => {
        try {
            await bookingService.startJob(bookingId);
            toast.success('Job started!');
            fetchJobs();
        } catch (error) {
            toast.error('Failed to start job');
        }
    };

    const handleComplete = async (bookingId) => {
        try {
            await bookingService.completeJob(bookingId);
            toast.success('Job completed!');
            fetchJobs();
        } catch (error) {
            toast.error('Failed to complete job');
        }
    };

    const renderJobCard = (job, type, showFullAddress = false) => (
        <div key={job.id} className="job-card">
            <div className="job-card-header">
                <span className={`job-status badge badge-${job.status === 'pending' ? 'warning' : job.status === 'in_progress' ? 'info' : job.status === 'cancelled' ? 'error' : 'success'}`}>
                    {job.status_display || job.status?.replace('_', ' ')}
                </span>
                <span className="job-id">{job.booking_id || `#${String(job.id).slice(0, 8)}`}</span>
            </div>

            <h3 className="job-service-name">{job.service?.name || job.service_name || 'Service'}</h3>

            <div className="job-details">
                <div className="job-detail">
                    <FiUser size={14} />
                    <span>{job.user?.full_name || job.user_name || job.customer_name || 'Customer'}</span>
                </div>
                <div className="job-detail">
                    <FiCalendar size={14} />
                    <span>{job.scheduled_at ? new Date(job.scheduled_at).toLocaleDateString() : 'TBD'}</span>
                </div>
                <div className="job-detail">
                    <FiClock size={14} />
                    <span>{job.scheduled_at ? new Date(job.scheduled_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : 'TBD'}</span>
                </div>
                <div className={`job-detail ${!showFullAddress ? 'job-address-truncate' : ''}`}>
                    <FiMapPin size={14} />
                    <span>{job.address || 'Address TBD'}</span>
                </div>
            </div>

            <div className="job-price">
                ₹{job.total_amount || job.amount || '0'}
            </div>

            <div className="job-actions">
                {type === 'requests' && ['pending', 'searching'].includes(job.status) && (
                    <>
                        <button className="btn btn-primary btn-sm" onClick={() => handleAccept(job.id)}>
                            <FiCheck size={14} /> Accept
                        </button>
                        <button className="btn btn-danger btn-sm" onClick={() => handleReject(job.id)}>
                            <FiX size={14} /> Reject
                        </button>
                    </>
                )}
                {type === 'active' && job.status === 'accepted' && (
                    <button className="btn btn-primary btn-sm" onClick={() => handleStart(job.id)}>
                        <FiPlay size={14} /> Start Job
                    </button>
                )}
                {type === 'active' && job.status === 'in_progress' && (
                    <button className="btn btn-success btn-sm" onClick={() => handleComplete(job.id)}>
                        <FiCheckCircle size={14} /> Mark Complete
                    </button>
                )}
            </div>
        </div>
    );

    // Derived lists
    const activeOnly = activeJobs.filter(j => ['accepted', 'in_progress', 'cancelled'].includes(j.status));
    const completedOnly = activeJobs.filter(j => j.status === 'completed');

    // Sidebar items
    const sidebarItems = [
        { key: 'dashboard', label: 'Dashboard', icon: <FiHome size={18} /> },
        { key: 'requests', label: 'Job Requests', icon: <FiInbox size={18} />, count: jobRequests.length },
        { key: 'active', label: 'Active Jobs', icon: <FiBriefcase size={18} />, count: activeOnly.length },
        { key: 'completed', label: 'Completed Jobs', icon: <FiCheckCircle size={18} />, count: completedOnly.length },
    ];

    return (
        <div className="admin-layout">
            {/* Sidebar */}
            <aside className="admin-sidebar">
                <div className="sidebar-header">
                    <FiBarChart2 size={20} />
                    <span>Professional Panel</span>
                </div>
                <nav className="sidebar-nav">
                    {sidebarItems.map((item) => (
                        <button
                            key={item.key}
                            className={`sidebar-item ${activePage === item.key ? 'active' : ''}`}
                            onClick={() => setActivePage(item.key)}
                        >
                            {item.icon}
                            <span>{item.label}</span>
                            {item.count > 0 && <span className="sidebar-badge">{item.count}</span>}
                        </button>
                    ))}
                </nav>
                <div className="sidebar-footer">
                    <div className="sidebar-profile clickable" onClick={() => setActivePage('profile')}>
                        <div className="sidebar-avatar">
                            <FiUser size={18} />
                        </div>
                        <div className="sidebar-profile-info">
                            <span className="sidebar-profile-name">{user?.full_name || 'Professional'}</span>
                            <span className="sidebar-profile-role">{user?.phone || ''}</span>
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
                        {/* ========== DASHBOARD ========== */}
                        {activePage === 'dashboard' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">Dashboard Overview</h1>
                                <div className="stats-grid">
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#F59E0B15', color: '#F59E0B' }}>
                                            <FiInbox size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{jobRequests.length}</span>
                                            <span className="stat-label">Pending Requests</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#3B82F615', color: '#3B82F6' }}>
                                            <FiBriefcase size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{activeOnly.length}</span>
                                            <span className="stat-label">Active Jobs</span>
                                        </div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon" style={{ background: '#10B98115', color: '#10B981' }}>
                                            <FiCheckCircle size={22} />
                                        </div>
                                        <div className="stat-info">
                                            <span className="stat-value">{completedOnly.length}</span>
                                            <span className="stat-label">Completed</span>
                                        </div>
                                    </div>
                                </div>

                                {/* Recent Requests */}
                                <div className="dashboard-section">
                                    <div className="section-header-row">
                                        <h2 className="section-heading">Recent Requests</h2>
                                        {jobRequests.length > 0 && <button className="btn-link" onClick={() => setActivePage('requests')}>View All →</button>}
                                    </div>
                                    <div className="jobs-grid">
                                        {jobRequests.length > 0 ? (
                                            jobRequests.slice(0, 3).map(job => renderJobCard(job, 'requests'))
                                        ) : (
                                            <div className="empty-state"><p>No pending requests</p></div>
                                        )}
                                    </div>
                                </div>

                                {/* Active Jobs */}
                                <div className="dashboard-section">
                                    <div className="section-header-row">
                                        <h2 className="section-heading">Active Jobs</h2>
                                        {activeJobs.length > 0 && <button className="btn-link" onClick={() => setActivePage('active')}>View All →</button>}
                                    </div>
                                    <div className="jobs-grid">
                                        {activeOnly.length > 0 ? (
                                            activeOnly.slice(0, 3).map(job => renderJobCard(job, 'active'))
                                        ) : (
                                            <div className="empty-state"><p>No active jobs</p></div>
                                        )}
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* ========== JOB REQUESTS ========== */}
                        {activePage === 'requests' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">Job Requests</h1>
                                <div className="jobs-grid">
                                    {jobRequests.length > 0 ? (
                                        jobRequests.map(job => renderJobCard(job, 'requests', true))
                                    ) : (
                                        <div className="empty-state"><p>No pending job requests</p></div>
                                    )}
                                </div>
                            </div>
                        )}

                        {/* ========== ACTIVE JOBS ========== */}
                        {activePage === 'active' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">Active Jobs</h1>
                                <div className="jobs-grid">
                                    {activeOnly.length > 0 ? (
                                        activeOnly.map(job => renderJobCard(job, 'active', true))
                                    ) : (
                                        <div className="empty-state"><p>No active jobs</p></div>
                                    )}
                                </div>
                            </div>
                        )}

                        {/* ========== COMPLETED JOBS ========== */}
                        {activePage === 'completed' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">Completed Jobs</h1>
                                <div className="jobs-grid">
                                    {completedOnly.length > 0 ? (
                                        completedOnly.map(job => (
                                            <div key={job.id} className="job-card">
                                                <div className="job-card-header">
                                                    <span className="badge badge-success">Completed</span>
                                                    <span className="job-id">{job.booking_id || `#${String(job.id).slice(0, 8)}`}</span>
                                                </div>
                                                <h3 className="job-service-name">{job.service?.name || job.service_name || 'Service'}</h3>
                                                <div className="completed-job-details">
                                                    <div className="completed-detail-row">
                                                        <span className="completed-detail-label"><FiUser size={14} /> Customer</span>
                                                        <span className="completed-detail-value">{job.user?.full_name || job.user_name || job.customer_name || '—'}</span>
                                                    </div>
                                                    <div className="completed-detail-row">
                                                        <span className="completed-detail-label"><FiCalendar size={14} /> Scheduled</span>
                                                        <span className="completed-detail-value">{job.scheduled_at ? new Date(job.scheduled_at).toLocaleString() : '—'}</span>
                                                    </div>
                                                    <div className="completed-detail-row">
                                                        <span className="completed-detail-label"><FiCheckCircle size={14} /> Completed</span>
                                                        <span className="completed-detail-value">{job.completed_at ? new Date(job.completed_at).toLocaleString() : '—'}</span>
                                                    </div>
                                                    <div className="completed-detail-row">
                                                        <span className="completed-detail-label"><FiMapPin size={14} /> Address</span>
                                                        <span className="completed-detail-value">{job.address || '—'}, {job.city || ''}</span>
                                                    </div>
                                                </div>
                                                <div className="job-price">₹{job.total_amount || '0'}</div>
                                            </div>
                                        ))
                                    ) : (
                                        <div className="empty-state"><p>No completed jobs yet</p></div>
                                    )}
                                </div>
                            </div>
                        )}

                        {/* ========== PROFILE ========== */}
                        {activePage === 'profile' && (
                            <div className="admin-page">
                                <h1 className="admin-page-title">My Profile</h1>
                                <div className="profile-detail-card">
                                    <div className="profile-detail-avatar">
                                        <FiUser size={40} />
                                    </div>
                                    <h2 className="profile-detail-name">{user?.full_name || 'Professional'}</h2>
                                    <span className="badge badge-info" style={{ marginBottom: 'var(--spacing-6)' }}>Professional</span>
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
                        )}
                    </>
                )}
            </div>

            {/* Logout Confirmation */}
            {showLogoutConfirm && (
                <div className="modal-overlay" onClick={() => setShowLogoutConfirm(false)}>
                    <div className="modal-card logout-confirm-card" onClick={(e) => e.stopPropagation()}>
                        <div className="logout-confirm-icon">
                            <FiLogOut size={28} />
                        </div>
                        <h2>Confirm Logout</h2>
                        <p className="logout-confirm-text">Are you sure you want to logout?</p>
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

export default ProfessionalDashboard;
