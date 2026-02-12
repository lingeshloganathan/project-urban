import api from './api';

export const serviceService = {
    // Get all categories
    getCategories: async () => {
        const response = await api.get('/categories/');
        return response.data;
    },

    // Get category by ID
    getCategory: async (id) => {
        const response = await api.get(`/categories/${id}/`);
        return response.data;
    },

    // Get all services
    getServices: async (params = {}) => {
        const response = await api.get('/services/', { params });
        return response.data;
    },

    // Get service by ID
    getService: async (id) => {
        const response = await api.get(`/services/${id}/`);
        return response.data;
    },

    // Search services
    searchServices: async (query) => {
        const response = await api.get('/services/', {
            params: { search: query },
        });
        return response.data;
    },
};

export default serviceService;
