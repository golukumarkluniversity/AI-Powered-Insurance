import axios from 'axios';

const ENV_API_BASE = import.meta.env.VITE_API_BASE_URL;
const API_BASE = ENV_API_BASE ? ENV_API_BASE.replace(/\/$/, '') : '/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Auth interceptor
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('gigshield_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ─── Worker APIs ────────────────────────────────────────────────────────────

export const registerWorker = (data) => api.post('/workers/register', data);
export const loginWorker = (data) => api.post('/workers/login', data);
export const getWorkerProfile = (id) => api.get(`/workers/${id}`);
export const getWorker = (id) => api.get(`/workers/${id}`);
export const updateWorker = (id, data) => api.put(`/workers/${id}`, data);
export const getPremiumQuote = (id) => api.get(`/workers/${id}/premium-quote`);
export const getRiskAssessment = (id) => api.get(`/workers/${id}/risk-assessment`);
export const getPlatforms = () => api.get('/workers/platforms/list');

// ─── Policy APIs ────────────────────────────────────────────────────────────

export const createPolicy = (data) => api.post('/policies/create', data);
export const getWorkerPolicies = (workerId) => api.get(`/policies/worker/${workerId}`).then(res => ({
  ...res,
  data: (res.data.policies || res.data).map(p => ({
    ...p,
    weekly_premium: p.final_premium || p.weekly_premium,
    max_weekly_payout: p.max_payout || p.max_weekly_payout,
  }))
}));
export const getPolicyDetails = (id) => api.get(`/policies/${id}`);
export const renewPolicy = (id) => api.post(`/policies/${id}/renew`);

// ─── Claim APIs ─────────────────────────────────────────────────────────────

export const submitClaim = (data) => api.post('/claims/submit', data);
export const getWorkerClaims = (workerId) => api.get(`/claims/worker/${workerId}`).then(res => ({ ...res, data: res.data.claims || res.data }));
export const getClaimDetails = (id) => api.get(`/claims/${id}`);
export const processClaim = (id) => api.post(`/claims/${id}/process`);
export const getWorkerPayouts = (workerId) => api.get(`/claims/worker/${workerId}/payouts`);
export const getAllClaims = () => api.get('/claims/all').then(res => ({ ...res, data: res.data.claims || res.data }));

// ─── Trigger & Weather APIs ────────────────────────────────────────────────

export const getCityWeather = (city) => api.get(`/triggers/weather/${city}`).then(res => ({ ...res, data: res.data.weather || res.data }));
export const getWeather = (city) => api.get(`/triggers/weather/${city}`).then(res => ({ ...res, data: res.data.weather || res.data }));
export const getWeatherForecast = (city, days = 5) => api.get(`/triggers/weather/forecast/${city}?days=${days}`);
export const checkCityTriggers = (city) => api.post(`/triggers/check/${city}`);
export const checkAllTriggers = () => api.post('/triggers/check-all');
export const checkTriggers = () => api.post('/triggers/check-all');
export const getActiveDisruptions = () => api.get('/triggers/active');
export const getDisruptionPredictions = (city, days = 7) => api.get(`/triggers/predictions/${city}?days=${days}`);
export const getDisruptionEvents = (city, limit = 20) => api.get(`/triggers/events?city=${city}&limit=${limit}`);

// ─── Analytics APIs ─────────────────────────────────────────────────────────

export const getDashboardStats = () => api.get('/analytics/dashboard');
export const getDashboard = () => api.get('/analytics/dashboard').then(res => ({
  ...res,
  data: {
    total_workers: res.data.overview?.total_workers || 0,
    active_policies: res.data.overview?.active_policies || 0,
    total_claims: res.data.claims?.total_claims || 0,
    total_payouts: res.data.financial?.total_payouts || 0,
    ...res.data
  }
}));
export const getCityAnalytics = () => api.get('/analytics/cities').then(res => ({ ...res, data: res.data.cities || res.data }));
export const getClaimsTrend = (days = 30) => api.get(`/analytics/claims-trend?days=${days}`);
export const getFraudStats = () => api.get('/analytics/fraud-stats');
export const getDisruptionHistory = () => api.get('/triggers/active').then(res => ({ ...res, data: res.data.events || res.data }));

// ─── Health ─────────────────────────────────────────────────────────────────

export const healthCheck = () => api.get('/health');

export default api;
