/**
 * NEXORA — API Client
 * Centralized API communication with JWT token management.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class ApiClient {
  static getToken() {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem('nexora_token');
  }

  static setToken(token) {
    localStorage.setItem('nexora_token', token);
  }

  static setUser(user) {
    localStorage.setItem('nexora_user', JSON.stringify(user));
  }

  static getUser() {
    if (typeof window === 'undefined') return null;
    const u = localStorage.getItem('nexora_user');
    return u ? JSON.parse(u) : null;
  }

  static logout() {
    localStorage.removeItem('nexora_token');
    localStorage.removeItem('nexora_user');
    window.location.href = '/';
  }

  static async request(endpoint, options = {}) {
    const token = ApiClient.getToken();
    const headers = { 'Content-Type': 'application/json', ...options.headers };
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const res = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });

    if (res.status === 401) {
      ApiClient.logout();
      throw new Error('Oturum süresi doldu');
    }

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `API Error: ${res.status}`);
    }

    return res.json();
  }

  static get(endpoint) { return ApiClient.request(endpoint); }
  static post(endpoint, data) { return ApiClient.request(endpoint, { method: 'POST', body: JSON.stringify(data) }); }
  static put(endpoint, data) { return ApiClient.request(endpoint, { method: 'PUT', body: JSON.stringify(data) }); }
  static del(endpoint) { return ApiClient.request(endpoint, { method: 'DELETE' }); }

  // Auth
  static login(email, password) { return ApiClient.post('/api/auth/login', { email, password }); }
  static setup(data) { return ApiClient.post('/api/auth/setup', data); }
  static getMe() { return ApiClient.get('/api/auth/me'); }

  // Dashboard
  static getDashboard() { return ApiClient.get('/api/analytics/dashboard'); }
  static getTopCustomers(limit = 10) { return ApiClient.get(`/api/analytics/customers/top?limit=${limit}`); }

  // Resources
  static getCustomers(search = '') { return ApiClient.get(`/api/customers/?search=${search}`); }
  static getReservations(params = '') { return ApiClient.get(`/api/reservations/?${params}`); }
  static getOrders(params = '') { return ApiClient.get(`/api/orders/?${params}`); }
  static getServices() { return ApiClient.get('/api/services/'); }
  static getStaff() { return ApiClient.get('/api/staff/'); }
  static getConversations() { return ApiClient.get('/api/conversations/'); }
  static getConversation(id) { return ApiClient.get(`/api/conversations/${id}`); }
  static getNotifications() { return ApiClient.get('/api/notifications/'); }
  static getBusiness() { return ApiClient.get('/api/business/'); }
  
  // Campaigns
  static getCampaigns() { return ApiClient.get('/api/campaigns/'); }
  static createCampaign(data) { return ApiClient.post('/api/campaigns/', data); }
  static sendCampaign(id) { return ApiClient.post(`/api/campaigns/${id}/send`); }
}

export default ApiClient;
