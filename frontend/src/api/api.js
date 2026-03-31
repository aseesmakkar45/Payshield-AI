import axios from 'axios';

const API_BASE = 'http://localhost:8001';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const initiatePayment = (data) => api.post('/initiate-payment', data);
export const getRiskScore = (data) => api.post('/risk-score', data);
export const getUserProfile = (userId) => api.get(`/user-profile/${userId}`);
export const getReceiverRisk = (receiverId) => api.get(`/receiver-risk/${receiverId}`);
export const getGraphInsights = (userId) => api.get(`/graph-insights/${userId}`);
export const getGraphData = () => api.get('/graph-data');
export const getRecentTransactions = (limit = 50) => api.get(`/transactions/recent?limit=${limit}`);
export const triggerScenario = (scenario) => api.post('/scenarios/trigger', { scenario });
export const healthCheck = () => api.get('/health');

// SSE for live transactions
export const createLiveStream = (onMessage, onError) => {
  const eventSource = new EventSource(`${API_BASE}/transactions/live`);
  eventSource.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      onMessage(data);
    } catch (e) {
      console.error('Failed to parse SSE data:', e);
    }
  };
  eventSource.onerror = (err) => {
    if (onError) onError(err);
  };
  return eventSource;
};

export default api;
