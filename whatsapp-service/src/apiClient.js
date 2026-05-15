/**
 * NEXORA — API Client
 * Communicates with the NEXORA backend API.
 */
const axios = require('axios');

class ApiClient {
    constructor(baseUrl) {
        this.baseUrl = baseUrl;
        this.client = axios.create({
            baseURL: baseUrl,
            timeout: 15000,
            headers: { 'Content-Type': 'application/json' }
        });
    }

    async sendToWebhook(data) {
        try {
            const response = await this.client.post('/api/webhook/whatsapp', data);
            return response.data;
        } catch (error) {
            console.error('API webhook error:', error.message);
            throw error;
        }
    }

    async getBusinessInfo(businessId) {
        try {
            const response = await this.client.get(`/api/business/${businessId}`);
            return response.data;
        } catch (error) {
            console.error('API business info error:', error.message);
            return null;
        }
    }

    async getServices(businessId, token) {
        try {
            const response = await this.client.get('/api/services/active', {
                headers: { Authorization: `Bearer ${token}` }
            });
            return response.data;
        } catch (error) {
            return [];
        }
    }
}

module.exports = { ApiClient };
