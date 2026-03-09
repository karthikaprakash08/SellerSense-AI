import axios from 'axios';

const API_BASE = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

// Attach token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 – don't redirect when already on login or during auth calls
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      const url = err.config?.url || '';
      // Don't clear token or redirect for login/register calls
      if (!url.includes('/auth/login') && !url.includes('/auth/register')) {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        if (window.location.pathname !== '/login') {
          window.location.href = '/login';
        }
      }
    }
    return Promise.reject(err);
  }
);

// ── Auth ──
export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  register: (data: any) => api.post('/auth/register', data),
  me: () => api.get('/auth/me'),
};

// ── Dashboard ──
export const dashboardApi = {
  getMetrics: () => api.get('/analytics/dashboard'),
  getProducts: () => api.get('/analytics/products'),
  exportReport: (format: string = 'csv') =>
    api.get(`/analytics/reports/export?format=${format}`, { responseType: 'blob' }),
};

// ── Forecast ──
export const forecastApi = {
  getForecast: (productId: number, horizon: number = 30) =>
    api.get(`/forecast/${productId}?horizon=${horizon}`),
};

// ── Pricing ──
export const pricingApi = {
  getRecommendation: (productId: number) =>
    api.get(`/pricing/${productId}/recommendations`),
  simulate: (productId: number, proposedPrice: number) =>
    api.post(`/pricing/${productId}/simulator`, {
      product_id: productId,
      proposed_price: proposedPrice,
    }),
};

// ── Sentiment ──
export const sentimentApi = {
  getSummary: (sellerId: number) => api.get(`/sentiment/summary/${sellerId}`),
  getIssues: (productId: number) => api.get(`/sentiment/issues/${productId}`),
  getReviews: (productId: number) => api.get(`/sentiment/reviews/${productId}`),
};

// ── Copilot ──
export const copilotApi = {
  chat: (message: string) => api.post('/copilot/chat', { message }),
  getProvider: () => api.get('/copilot/provider'),
};

// ── Data Sync ──
export const datasyncApi = {
  trigger: (marketplace: string = 'amazon') =>
    api.post(`/datasync/trigger?marketplace=${marketplace}`),
  getStatus: () => api.get('/datasync/status'),
};

export default api;
