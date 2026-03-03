import api from './api';

// Authentication service methods
export const authService = {
    // Register new user
    register: async (userData) => {
        const response = await api.post('/auth/register/', userData);
        return response.data;
    },

    // Send OTP to phone
    sendOTP: async (phone) => {
        const response = await api.post('/auth/otp/send/', { phone });
        return response.data;
    },

    // Verify OTP and get tokens
    verifyOTP: async (phone, otp) => {
        const response = await api.post('/auth/otp/verify/', { phone, otp });
        if (response.data.success) {
            const { tokens, user } = response.data.data;
            localStorage.setItem('access_token', tokens.access);
            localStorage.setItem('refresh_token', tokens.refresh);
            localStorage.setItem('user', JSON.stringify(user));
        }
        return response.data;
    },

    // Login with phone and password
    login: async (phone, password) => {
        const response = await api.post('/auth/login/phone/', {
            phone,
            password,
        });
        if (response.data.success) {
            const { tokens, user } = response.data.data;
            localStorage.setItem('access_token', tokens.access);
            localStorage.setItem('refresh_token', tokens.refresh);
            localStorage.setItem('user', JSON.stringify(user));
        }
        return response.data;
    },

    // Logout user
    logout: () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
    },

    // Get current user
    getCurrentUser: async () => {
        const response = await api.get('/users/me/');
        return response.data;
    },

    // Update user profile
    updateProfile: async (userData) => {
        const response = await api.patch('/users/me/', userData);
        return response.data;
    },

    // Change password
    changePassword: async (passwordData) => {
        const response = await api.post('/auth/password/change/', passwordData);
        return response.data;
    },

    // Admin: Get dashboard stats
    getAdminStats: async () => {
        const response = await api.get('/auth/admin/stats/');
        return response.data;
    },

    // Admin: Get all users
    getAdminUsers: async () => {
        const response = await api.get('/auth/admin/users/');
        return response.data;
    },

    // Admin: Get all professionals
    getAdminProfessionals: async () => {
        const response = await api.get('/professionals/admin/all/');
        return response.data;
    },

    // Admin: Get all bookings
    getAdminBookings: async () => {
        const response = await api.get('/bookings/admin/all/');
        return response.data;
    },
};

export default authService;
