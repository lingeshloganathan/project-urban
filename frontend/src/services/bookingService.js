import api from './api';

export const bookingService = {
    // Create new booking
    createBooking: async (bookingData) => {
        const response = await api.post('/bookings/create', bookingData);
        return response.data;
    },

    // Get user's bookings
    getMyBookings: async (params = {}) => {
        const response = await api.get('/bookings/my/', { params });
        return response.data;
    },

    // Get booking by ID
    getBooking: async (id) => {
        const response = await api.get(`/bookings/${id}/`);
        return response.data;
    },

    // Cancel booking
    cancelBooking: async (id, reason = '') => {
        const response = await api.post(`/bookings/${id}/cancel/`, { reason });
        return response.data;
    },

    // Professional: Get job requests (pending)
    getProfessionalRequests: async (params = {}) => {
        const response = await api.get('/bookings/professional/requests/', { params });
        return response.data;
    },

    // Professional: Get active jobs (accepted/in_progress)
    getProfessionalJobs: async (params = {}) => {
        const response = await api.get('/bookings/professional/jobs/', { params });
        return response.data;
    },

    // Professional: Accept job request
    acceptJob: async (id) => {
        const response = await api.post(`/bookings/professional/requests/${id}/accept/`);
        return response.data;
    },

    // Professional: Reject job request
    rejectJob: async (id, reason = '') => {
        const response = await api.post(`/bookings/professional/requests/${id}/reject/`, { reason });
        return response.data;
    },

    // Professional: Start job
    startJob: async (id) => {
        const response = await api.post(`/bookings/professional/jobs/${id}/start/`);
        return response.data;
    },

    // Professional: Complete job
    completeJob: async (id, otp) => {
        const response = await api.post(`/bookings/professional/jobs/${id}/complete/`, { otp });
        return response.data;
    },
};

export default bookingService;
