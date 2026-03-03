import api from './api';

export const paymentService = {
    // Initiate payment for a booking
    initiatePayment: async (bookingId) => {
        const response = await api.post('/payments/initiate/', { booking_id: bookingId });
        return response.data;
    },

    // Verify payment after Razorpay callback
    verifyPayment: async (paymentData) => {
        const response = await api.post('/payments/verify/', paymentData);
        return response.data;
    },

    // Get user's payments
    getMyPayments: async (params = {}) => {
        const response = await api.get('/payments/my/', { params });
        return response.data;
    },
};

export default paymentService;
