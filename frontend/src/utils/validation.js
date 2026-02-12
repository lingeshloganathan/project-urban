/**
 * Validation utilities for forms
 */

/**
 * Validate Indian phone number
 * Expected format: +91XXXXXXXXXX (10 digits after +91)
 * @param {string} phone - Phone number to validate
 * @returns {object} - { isValid: boolean, error: string }
 */
export const validatePhone = (phone) => {
    if (!phone) {
        return { isValid: false, error: 'Phone number is required' };
    }

    // Remove spaces and hyphens
    const cleanPhone = phone.replace(/[\s-]/g, '');

    // Check format: +91 followed by 10 digits starting with 6-9
    const phoneRegex = /^\+91[6-9]\d{9}$/;

    if (!phoneRegex.test(cleanPhone)) {
        return {
            isValid: false,
            error: 'Invalid phone number. Use format: +91XXXXXXXXXX (10 digits starting with 6-9)',
        };
    }

    return { isValid: true, error: '' };
};

/**
 * Format phone number for display
 * @param {string} phone - Raw phone number
 * @returns {string} - Formatted phone number
 */
export const formatPhone = (phone) => {
    const cleaned = phone.replace(/[\s-]/g, '');

    if (cleaned.startsWith('+91') && cleaned.length === 13) {
        return `+91 ${cleaned.slice(3, 8)} ${cleaned.slice(8)}`;
    }

    return phone;
};

/**
 * Validate email address
 * @param {string} email - Email to validate
 * @returns {object} - { isValid: boolean, error: string }
 */
export const validateEmail = (email) => {
    if (!email) {
        return { isValid: true, error: '' }; // Email is optional
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!emailRegex.test(email)) {
        return { isValid: false, error: 'Invalid email address' };
    }

    return { isValid: true, error: '' };
};

export default {
    validatePhone,
    formatPhone,
    validateEmail,
};
