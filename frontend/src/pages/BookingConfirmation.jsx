import { Link } from 'react-router-dom';
import { FiCheckCircle, FiHome, FiList } from 'react-icons/fi';
import './BookingConfirmation.css';

const BookingConfirmation = () => {
    return (
        <div className="confirmation-page">
            <div className="container">
                <div className="confirmation-card slide-up">
                    <div className="confirmation-icon">
                        <FiCheckCircle />
                    </div>

                    <h1 className="confirmation-title">Booking Confirmed!</h1>
                    <p className="confirmation-subtitle">Payment is Successful!</p>

                    <p className="confirmation-desc">
                        Your booking has been confirmed and a professional will be assigned shortly.
                        You'll receive a notification once a professional accepts your request.
                    </p>

                    <div className="confirmation-info">
                        <div className="info-row">
                            <span>Status</span>
                            <span className="badge badge-success">Confirmed</span>
                        </div>
                        <div className="info-row">
                            <span>Payment</span>
                            <span className="badge badge-success">Successful</span>
                        </div>
                    </div>

                    <div className="confirmation-actions">
                        <Link to="/bookings" className="btn btn-primary btn-lg">
                            <FiList /> View My Bookings
                        </Link>
                        <Link to="/" className="btn btn-secondary btn-lg">
                            <FiHome /> Back to Home
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default BookingConfirmation;
