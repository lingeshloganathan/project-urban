import { useState } from 'react';
import { Link, useNavigate, Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { toast } from 'react-hot-toast';
import Button from '../components/common/Button';
import { validatePhone } from '../utils/validation';
import { FiMail, FiLock, FiShield, FiCheckCircle, FiStar, FiEye, FiEyeOff } from 'react-icons/fi';
import './Auth.css';

const Login = () => {
    const [phone, setPhone] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [phoneError, setPhoneError] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const { login, isAuthenticated, user } = useAuth();
    const navigate = useNavigate();

    // Redirect already authenticated users to their dashboard
    if (isAuthenticated && user) {
        const role = user.role || 'user';
        if (role === 'admin') return <Navigate to="/admin" replace />;
        if (role === 'professional') return <Navigate to="/professional/dashboard" replace />;
        return <Navigate to="/" replace />;
    }

    const handlePhoneChange = (e) => {
        const value = e.target.value;
        setPhone(value);
        if (phoneError) setPhoneError('');
    };

    const handlePhoneBlur = () => {
        if (phone) {
            const validation = validatePhone(phone);
            if (!validation.isValid) setPhoneError(validation.error);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        const phoneValidation = validatePhone(phone);
        if (!phoneValidation.isValid) {
            setPhoneError(phoneValidation.error);
            toast.error('Please enter a valid phone number');
            return;
        }

        setLoading(true);
        try {
            const response = await login(phone, password);
            if (response.success) {
                toast.success('Login successful!');
                // response from authService: { success, data: { tokens, user } }
                const userRole = response.data?.user?.role || 'user';
                if (userRole === 'admin') navigate('/admin');
                else if (userRole === 'professional') navigate('/professional/dashboard');
                else navigate('/');
            } else {
                toast.error(response.message || 'Login failed');
            }
        } catch (error) {
            const errorMsg = error.response?.data?.phone?.[0] ||
                error.response?.data?.message ||
                'Failed to login';
            toast.error(errorMsg);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="auth-page">
            {/* Left Panel — Company Branding */}
            <div className="auth-brand-panel">
                <h1 className="brand-logo">UrbanCo</h1>
                <p className="brand-tagline">
                    Quality home services at your doorstep by verified professionals
                </p>
                <div className="brand-features">
                    <div className="brand-feature">
                        <div className="brand-feature-icon"><FiShield size={18} /></div>
                        <span>Verified & background-checked professionals</span>
                    </div>
                    <div className="brand-feature">
                        <div className="brand-feature-icon"><FiCheckCircle size={18} /></div>
                        <span>100% satisfaction guaranteed</span>
                    </div>
                    <div className="brand-feature">
                        <div className="brand-feature-icon"><FiStar size={18} /></div>
                        <span>Rated 4.8★ by 10,000+ customers</span>
                    </div>
                </div>
            </div>

            {/* Right Panel — Login Form */}
            <div className="auth-form-panel">
                <div className="auth-card">
                    <h1 className="auth-title">Welcome Back</h1>
                    <p className="auth-subtitle">Log in to your secure account</p>

                    <form onSubmit={handleSubmit} className="auth-form">
                        <div className="form-group">
                            <label htmlFor="phone" className="form-label">Phone Number</label>
                            <div className="input-with-icon">
                                <FiMail className="input-icon" />
                                <input
                                    type="tel"
                                    id="phone"
                                    className={`input ${phoneError ? 'input-error' : ''}`}
                                    placeholder="+91 XXXXX XXXXX"
                                    value={phone}
                                    onChange={handlePhoneChange}
                                    onBlur={handlePhoneBlur}
                                    required
                                />
                            </div>
                            {phoneError && <span className="error-message">{phoneError}</span>}
                        </div>

                        <div className="form-group">
                            <div className="form-row">
                                <label htmlFor="password" className="form-label">Password</label>
                                <Link to="/forgot-password" className="forgot-link">Forgot Password?</Link>
                            </div>
                            <div className="input-with-icon">
                                <FiLock className="input-icon" />
                                <input
                                    type={showPassword ? 'text' : 'password'}
                                    id="password"
                                    className="input"
                                    placeholder="••••••••"
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    required
                                />
                                <button
                                    type="button"
                                    className="password-toggle"
                                    onClick={() => setShowPassword(!showPassword)}
                                    tabIndex={-1}
                                >
                                    {showPassword ? <FiEyeOff size={18} /> : <FiEye size={18} />}
                                </button>
                            </div>
                        </div>

                        <Button type="submit" variant="primary" loading={loading} className="w-full">
                            Login
                        </Button>
                    </form>

                    <div className="divider">
                        <span>Or continue with</span>
                    </div>

                    <div className="social-buttons">
                        <button className="social-btn" title="Sign in with Google">
                            <span style={{ fontSize: '20px' }}>G</span>
                        </button>
                        <button className="social-btn" title="Sign in with Apple">
                            <span style={{ fontSize: '20px' }}></span>
                        </button>
                    </div>

                    <div className="auth-links">
                        <p>
                            Don't have an account?{' '}
                            <Link to="/register" className="auth-link">Contact Administration</Link>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Login;
