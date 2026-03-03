import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { authService } from '../services/authService';
import { toast } from 'react-hot-toast';
import Button from '../components/common/Button';
import { validatePhone } from '../utils/validation';
import { FiPhone, FiLock, FiShield, FiCheckCircle, FiArrowLeft, FiEye, FiEyeOff } from 'react-icons/fi';
import './Auth.css';

const ForgotPassword = () => {
    const [step, setStep] = useState(1); // 1=phone, 2=otp, 3=new password
    const [phone, setPhone] = useState('');
    const [otp, setOtp] = useState('');
    const [newPassword, setNewPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [phoneError, setPhoneError] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [showConfirm, setShowConfirm] = useState(false);
    const { verifyOTP } = useAuth();
    const navigate = useNavigate();

    // Step 1: Send OTP
    const handleSendOTP = async (e) => {
        e.preventDefault();
        const validation = validatePhone(phone);
        if (!validation.isValid) {
            setPhoneError(validation.error);
            return;
        }
        setLoading(true);
        try {
            await authService.sendOTP(phone);
            toast.success('OTP sent to your phone!');
            setStep(2);
        } catch (error) {
            const msg = error.response?.data?.message || 'Failed to send OTP';
            toast.error(msg);
        } finally {
            setLoading(false);
        }
    };

    // Step 2: Verify OTP (this logs the user in)
    const handleVerifyOTP = async (e) => {
        e.preventDefault();
        if (otp.length < 4) {
            toast.error('Please enter a valid OTP');
            return;
        }
        setLoading(true);
        try {
            const response = await verifyOTP(phone, otp);
            if (response.success) {
                toast.success('OTP verified! Set your new password.');
                setStep(3);
            } else {
                toast.error(response.message || 'Invalid OTP');
            }
        } catch (error) {
            const msg = error.response?.data?.message || 'OTP verification failed';
            toast.error(msg);
        } finally {
            setLoading(false);
        }
    };

    // Step 3: Change password
    const handleChangePassword = async (e) => {
        e.preventDefault();
        if (newPassword.length < 6) {
            toast.error('Password must be at least 6 characters');
            return;
        }
        if (newPassword !== confirmPassword) {
            toast.error('Passwords do not match');
            return;
        }
        setLoading(true);
        try {
            await authService.changePassword({
                new_password: newPassword,
                new_password_confirm: confirmPassword,
            });
            toast.success('Password changed successfully!');
            navigate('/login');
        } catch (error) {
            const msg = error.response?.data?.message ||
                error.response?.data?.new_password?.[0] ||
                'Failed to change password';
            toast.error(msg);
        } finally {
            setLoading(false);
        }
    };

    const getStepTitle = () => {
        if (step === 1) return 'Forgot Password';
        if (step === 2) return 'Enter OTP';
        return 'New Password';
    };

    const getStepSubtitle = () => {
        if (step === 1) return 'Enter your phone number to receive OTP';
        if (step === 2) return `We sent a code to ${phone}`;
        return 'Create your new password';
    };

    return (
        <div className="auth-page">
            {/* Left Panel — Branding */}
            <div className="auth-brand-panel">
                <h1 className="brand-logo">UrbanCo</h1>
                <p className="brand-tagline">
                    Reset your password securely
                </p>
                <div className="brand-features">
                    <div className="brand-feature">
                        <div className="brand-feature-icon"><FiShield size={18} /></div>
                        <span>Secure OTP verification</span>
                    </div>
                    <div className="brand-feature">
                        <div className="brand-feature-icon"><FiCheckCircle size={18} /></div>
                        <span>Quick 3-step process</span>
                    </div>
                </div>
            </div>

            {/* Right Panel — Form */}
            <div className="auth-form-panel">
                <div className="auth-card">
                    {/* Step Indicator */}
                    <div className="step-indicator">
                        <div className={`step-dot ${step >= 1 ? 'active' : ''}`}>1</div>
                        <div className={`step-line ${step >= 2 ? 'active' : ''}`}></div>
                        <div className={`step-dot ${step >= 2 ? 'active' : ''}`}>2</div>
                        <div className={`step-line ${step >= 3 ? 'active' : ''}`}></div>
                        <div className={`step-dot ${step >= 3 ? 'active' : ''}`}>3</div>
                    </div>

                    <h1 className="auth-title" style={{ textAlign: 'center' }}>{getStepTitle()}</h1>
                    <p className="auth-subtitle" style={{ textAlign: 'center' }}>{getStepSubtitle()}</p>

                    {/* Step 1: Phone */}
                    {step === 1 && (
                        <form onSubmit={handleSendOTP} className="auth-form">
                            <div className="form-group">
                                <label htmlFor="phone" className="form-label">Phone Number</label>
                                <div className="input-with-icon">
                                    <FiPhone className="input-icon" />
                                    <input
                                        type="tel"
                                        id="phone"
                                        className={`input ${phoneError ? 'input-error' : ''}`}
                                        placeholder="+91 XXXXX XXXXX"
                                        value={phone}
                                        onChange={(e) => { setPhone(e.target.value); setPhoneError(''); }}
                                        required
                                    />
                                </div>
                                {phoneError && <span className="error-message">{phoneError}</span>}
                            </div>
                            <Button type="submit" variant="primary" loading={loading} className="w-full">
                                Send OTP
                            </Button>
                        </form>
                    )}

                    {/* Step 2: OTP */}
                    {step === 2 && (
                        <form onSubmit={handleVerifyOTP} className="auth-form">
                            <div className="form-group">
                                <label htmlFor="otp" className="form-label">Enter OTP</label>
                                <div className="input-with-icon">
                                    <FiShield className="input-icon" />
                                    <input
                                        type="text"
                                        id="otp"
                                        className="input"
                                        placeholder="Enter 6-digit OTP"
                                        value={otp}
                                        onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))}
                                        maxLength={6}
                                        required
                                    />
                                </div>
                            </div>
                            <Button type="submit" variant="primary" loading={loading} className="w-full">
                                Verify OTP
                            </Button>
                            <button type="button" className="resend-link" onClick={handleSendOTP} disabled={loading}>
                                Didn't receive code? Resend OTP
                            </button>
                        </form>
                    )}

                    {/* Step 3: New Password */}
                    {step === 3 && (
                        <form onSubmit={handleChangePassword} className="auth-form">
                            <div className="form-group">
                                <label htmlFor="new_password" className="form-label">New Password</label>
                                <div className="input-with-icon">
                                    <FiLock className="input-icon" />
                                    <input
                                        type={showPassword ? 'text' : 'password'}
                                        id="new_password"
                                        className="input"
                                        placeholder="Enter new password"
                                        value={newPassword}
                                        onChange={(e) => setNewPassword(e.target.value)}
                                        required
                                    />
                                    <button type="button" className="password-toggle" onClick={() => setShowPassword(!showPassword)} tabIndex={-1}>
                                        {showPassword ? <FiEyeOff size={18} /> : <FiEye size={18} />}
                                    </button>
                                </div>
                            </div>
                            <div className="form-group">
                                <label htmlFor="confirm_password" className="form-label">Confirm Password</label>
                                <div className="input-with-icon">
                                    <FiLock className="input-icon" />
                                    <input
                                        type={showConfirm ? 'text' : 'password'}
                                        id="confirm_password"
                                        className="input"
                                        placeholder="Confirm new password"
                                        value={confirmPassword}
                                        onChange={(e) => setConfirmPassword(e.target.value)}
                                        required
                                    />
                                    <button type="button" className="password-toggle" onClick={() => setShowConfirm(!showConfirm)} tabIndex={-1}>
                                        {showConfirm ? <FiEyeOff size={18} /> : <FiEye size={18} />}
                                    </button>
                                </div>
                            </div>
                            <Button type="submit" variant="primary" loading={loading} className="w-full">
                                Reset Password
                            </Button>
                        </form>
                    )}

                    <div className="auth-links">
                        <p>
                            <Link to="/login" className="auth-link">
                                <FiArrowLeft size={14} style={{ verticalAlign: 'middle', marginRight: '4px' }} />
                                Back to Login
                            </Link>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ForgotPassword;
