import api from './api';

export const bookingService = {
    // Get user's bookings
    getMyBookings: async (params = {}) => {
        const response = await api.get('/bookings/', { params });
        return response.data;
    },

    // Get booking by ID
    getBooking: async (id) => {
        const response = await api.get(`/bookings/${id}/`);
        return response.data;
    },

    // Create new booking
    createBooking: async (bookingData) => {
        const response = await api.post('/bookings/', bookingData);
        return response.data;
    },

    // Cancel booking
    cancelBooking: async (id, reason = '') => {
        const response = await api.post(`/bookings/${id}/cancel/`, { reason });
        return response.data;
    },

    // Get professional's jobs
    getProfessionalJobs: async (params = {}) => {
        const response = await api.get('/bookings/professional/jobs/', { params });
        return response.data;
    },

    // Accept job (professional)
    acceptJob: async (id) => {
        const response = await api.post(`/bookings/${id}/accept/`);
        return response.data;
    },

    // Start job (professional)
    startJob: async (id) => {
        const response = await api.post(`/bookings/${id}/start/`);
        return response.data;
    },

    // Complete job (professional)
    completeJob: async (id, otp) => {
        const response = await api.post(`/bookings/${id}/complete/`, { otp });
        return response.data;
    },
};

export default bookingService;
