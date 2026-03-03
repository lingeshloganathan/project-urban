import api from './api';

export const serviceService = {
    // Get all categories
    getCategories: async (params = {}) => {
        const response = await api.get('/services/categories/', { params });
        return response.data;
    },

    // Get featured categories
    getFeaturedCategories: async () => {
        const response = await api.get('/services/categories/featured/');
        return response.data;
    },

    // Get category by ID
    getCategory: async (id) => {
        const response = await api.get(`/services/categories/${id}/`);
        return response.data;
    },

    // Get category by slug
    getCategoryBySlug: async (slug) => {
        const response = await api.get(`/services/categories/slug/${slug}/`);
        return response.data;
    },

    // Get services by category
    getServicesByCategory: async (categoryId) => {
        const response = await api.get(`/services/categories/${categoryId}/services/`);
        return response.data;
    },

    // Get all services
    getServices: async (params = {}) => {
        const response = await api.get('/services/', { params });
        return response.data;
    },

    // Get featured services
    getFeaturedServices: async () => {
        const response = await api.get('/services/featured/');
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

    // Admin: Create category
    createCategory: async (data) => {
        const response = await api.post('/services/admin/categories/create/', data);
        return response.data;
    },

    // Admin: Update category
    updateCategory: async (id, data) => {
        const response = await api.put(`/services/admin/categories/${id}/update/`, data);
        return response.data;
    },

    // Admin: Delete category
    deleteCategory: async (id) => {
        const response = await api.delete(`/services/admin/categories/${id}/delete/`);
        return response.data;
    },

    // Admin: Create service
    createService: async (data) => {
        const response = await api.post('/services/admin/services/create/', data);
        return response.data;
    },

    // Admin: Update service
    updateService: async (id, data) => {
        const response = await api.put(`/services/admin/services/${id}/update/`, data);
        return response.data;
    },

    // Admin: Delete service
    deleteService: async (id) => {
        const response = await api.delete(`/services/admin/services/${id}/delete/`);
        return response.data;
    },
};

export default serviceService;
