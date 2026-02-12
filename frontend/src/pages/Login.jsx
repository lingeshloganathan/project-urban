import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { toast } from 'react-hot-toast';
import Button from '../components/common/Button';
import { validatePhone } from '../utils/validation';
import './Auth.css';

const Login = () => {
    const [phone, setPhone] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [phoneError, setPhoneError] = useState('');
    const { login } = useAuth();
    const navigate = useNavigate();

    const handlePhoneChange = (e) => {
        const value = e.target.value;
        setPhone(value);

        // Clear error when user starts typing
        if (phoneError) {
            setPhoneError('');
        }
    };

    const handlePhoneBlur = () => {
        // Validate on blur
        if (phone) {
            const validation = validatePhone(phone);
            if (!validation.isValid) {
                setPhoneError(validation.error);
            }
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        // Validate phone before submitting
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
                navigate('/');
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
            <div className="container">
                <div className="auth-card glass-elevated">
                    <h1 className="auth-title">Welcome Back</h1>
                    <p className="auth-subtitle">Login to access your account</p>

                    <form onSubmit={handleSubmit} className="auth-form">
                        <div className="form-group">
                            <label htmlFor="phone" className="form-label">
                                Phone Number
                            </label>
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
                            {phoneError && <span className="error-message">{phoneError}</span>}
                            <span className="input-hint">Format: +91XXXXXXXXXX (10 digits)</span>
                        </div>

                        <div className="form-group">
                            <label htmlFor="password" className="form-label">
                                Password
                            </label>
                            <input
                                type="password"
                                id="password"
                                className="input"
                                placeholder="Enter your password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                required
                            />
                        </div>

                        <Button className="text-red-500" type="submit" variant="primary" loading={loading}>
                            Login
                        </Button>
                    </form>

                    <div className="auth-links">
                        <p>
                            Don't have an account?{' '}
                            <Link to="/register" className="auth-link">
                                Register here
                            </Link>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Login;
