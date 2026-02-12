import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { toast } from 'react-hot-toast';
import Button from '../components/common/Button';
import { validatePhone } from '../utils/validation';
import './Auth.css';

const Register = () => {
    const [formData, setFormData] = useState({
        phone: '',
        password: '',
        password_confirm: '',
        full_name: '',
        role: 'user',
    });
    const [loading, setLoading] = useState(false);
    const [phoneError, setPhoneError] = useState('');
    const { register } = useAuth();
    const navigate = useNavigate();

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value,
        });

        // Clear phone error when user types
        if (e.target.name === 'phone' && phoneError) {
            setPhoneError('');
        }
    };

    const handlePhoneBlur = () => {
        // Validate on blur
        if (formData.phone) {
            const validation = validatePhone(formData.phone);
            if (!validation.isValid) {
                setPhoneError(validation.error);
            }
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        // Validate phone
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
                toast.success('Registration successful! Please verify OTP sent to your phone.');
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
        <div className="auth-page">
            <div className="container">
                <div className="auth-card glass-elevated">
                    <h1 className="auth-title">Create Account</h1>
                    <p className="auth-subtitle">Join UrbanCo today</p>

                    <form onSubmit={handleSubmit} className="auth-form">
                        <div className="form-group">
                            <label htmlFor="full_name" className="form-label">
                                Full Name
                            </label>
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

                        <div className="form-group">
                            <label htmlFor="phone" className="form-label">
                                Phone Number
                            </label>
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
                            {phoneError && <span className="error-message">{phoneError}</span>}
                            <span className="input-hint">Format: +91XXXXXXXXXX (10 digits starting with 6-9)</span>
                        </div>

                        <div className="form-group">
                            <label htmlFor="role" className="form-label">
                                Register as
                            </label>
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
                            <label htmlFor="password" className="form-label">
                                Password
                            </label>
                            <input
                                type="password"
                                id="password"
                                name="password"
                                className="input"
                                placeholder="Create a password"
                                value={formData.password}
                                onChange={handleChange}
                                required
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="password_confirm" className="form-label">
                                Confirm Password
                            </label>
                            <input
                                type="password"
                                id="password_confirm"
                                name="password_confirm"
                                className="input"
                                placeholder="Confirm your password"
                                value={formData.password_confirm}
                                onChange={handleChange}
                                required
                            />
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
        </div>
    );
};

export default Register;
