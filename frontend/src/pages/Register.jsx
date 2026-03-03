import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { toast } from 'react-hot-toast';
import Button from '../components/common/Button';
import { validatePhone } from '../utils/validation';
import { FiUser, FiPhone, FiLock, FiMail, FiEye, FiEyeOff } from 'react-icons/fi';
import './Auth.css';

const Register = () => {
    const [formData, setFormData] = useState({
        phone: '',
        password: '',
        password_confirm: '',
        full_name: '',
        email: '',
        role: 'user',
    });
    const [loading, setLoading] = useState(false);
    const [phoneError, setPhoneError] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [showConfirm, setShowConfirm] = useState(false);
    const { register } = useAuth();
    const navigate = useNavigate();

    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
        if (e.target.name === 'phone' && phoneError) setPhoneError('');
    };

    const handlePhoneBlur = () => {
        if (formData.phone) {
            const validation = validatePhone(formData.phone);
            if (!validation.isValid) setPhoneError(validation.error);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        const phoneValidation = validatePhone(formData.phone);
        if (!phoneValidation.isValid) {
            setPhoneError(phoneValidation.error);
            toast.error('Please enter a valid phone number');
            return;
        }

        if (formData.password !== formData.password_confirm) {
            toast.error('Passwords do not match');
            return;
        }

        setLoading(true);
        try {
            const response = await register(formData);
            if (response.success) {
                toast.success('Registration successful! Please verify OTP.');
                navigate(`/verify-otp?phone=${formData.phone}`);
            } else {
                toast.error(response.message || 'Registration failed');
            }
        } catch (error) {
            const errorMsg = error.response?.data?.phone?.[0] ||
                error.response?.data?.message ||
                'Failed to register';
            toast.error(errorMsg);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="auth-page auth-page-centered">
            <div className="auth-card">
                <h1 className="auth-title" style={{ textAlign: 'center' }}>Create Account</h1>
                <p className="auth-subtitle" style={{ textAlign: 'center' }}>Join UrbanCo today</p>

                <form onSubmit={handleSubmit} className="auth-form">
                    <div className="form-group">
                        <label htmlFor="full_name" className="form-label">Full Name</label>
                        <div className="input-with-icon">
                            <FiUser className="input-icon" />
                            <input
                                type="text"
                                id="full_name"
                                name="full_name"
                                className="input"
                                placeholder="Enter your full name"
                                value={formData.full_name}
                                onChange={handleChange}
                                required
                            />
                        </div>
                    </div>

                    <div className="form-group">
                        <label htmlFor="phone" className="form-label">Phone Number</label>
                        <div className="input-with-icon">
                            <FiPhone className="input-icon" />
                            <input
                                type="tel"
                                id="phone"
                                name="phone"
                                className={`input ${phoneError ? 'input-error' : ''}`}
                                placeholder="+91 XXXXX XXXXX"
                                value={formData.phone}
                                onChange={handleChange}
                                onBlur={handlePhoneBlur}
                                required
                            />
                        </div>
                        {phoneError && <span className="error-message">{phoneError}</span>}
                    </div>

                    <div className="form-group">
                        <label htmlFor="email" className="form-label">Email (Optional)</label>
                        <div className="input-with-icon">
                            <FiMail className="input-icon" />
                            <input
                                type="email"
                                id="email"
                                name="email"
                                className="input"
                                placeholder="name@email.com"
                                value={formData.email}
                                onChange={handleChange}
                            />
                        </div>
                    </div>

                    <div className="form-group">
                        <label htmlFor="role" className="form-label">Register as</label>
                        <select
                            id="role"
                            name="role"
                            className="input"
                            value={formData.role}
                            onChange={handleChange}
                        >
                            <option value="user">Customer</option>
                            <option value="professional">Service Professional</option>
                        </select>
                    </div>

                    <div className="form-group">
                        <label htmlFor="password" className="form-label">Password</label>
                        <div className="input-with-icon">
                            <FiLock className="input-icon" />
                            <input
                                type={showPassword ? 'text' : 'password'}
                                id="password"
                                name="password"
                                className="input"
                                placeholder="Create a password"
                                value={formData.password}
                                onChange={handleChange}
                                required
                            />
                            <button type="button" className="password-toggle" onClick={() => setShowPassword(!showPassword)} tabIndex={-1}>
                                {showPassword ? <FiEyeOff size={18} /> : <FiEye size={18} />}
                            </button>
                        </div>
                    </div>

                    <div className="form-group">
                        <label htmlFor="password_confirm" className="form-label">Confirm Password</label>
                        <div className="input-with-icon">
                            <FiLock className="input-icon" />
                            <input
                                type={showConfirm ? 'text' : 'password'}
                                id="password_confirm"
                                name="password_confirm"
                                className="input"
                                placeholder="Confirm your password"
                                value={formData.password_confirm}
                                onChange={handleChange}
                                required
                            />
                            <button type="button" className="password-toggle" onClick={() => setShowConfirm(!showConfirm)} tabIndex={-1}>
                                {showConfirm ? <FiEyeOff size={18} /> : <FiEye size={18} />}
                            </button>
                        </div>
                    </div>

                    <Button type="submit" variant="primary" loading={loading} className="w-full">
                        Create Account
                    </Button>
                </form>

                <div className="auth-links">
                    <p>
                        Already have an account?{' '}
                        <Link to="/login" className="auth-link">
                            Login here
                        </Link>
                    </p>
                </div>
            </div>
        </div>
    );
};

export default Register;
