// client/src/services/api.js
import axios from 'axios';

const API_BASE_URL = 'http://localhost:5001/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const login = async (username, password) => {
  const response = await api.post('/auth/login', { username, password });
  return response.data;
};

export const register = async (username, password, full_name) => {
  const response = await api.post('/auth/register', { username, password, full_name });
  return response.data;
};

export const getPortfolio = async (userId) => {
  const response = await api.get(`/portfolio/${userId}`);
  return response.data;
};

export const getPortfolioSummary = async (userId) => {
  const response = await api.get(`/portfolio/summary/${userId}`);
  return response.data;
};

export const getAllStocks = async () => {
  const response = await api.get('/stocks');
  return response.data;
};

export const searchStocks = async (query) => {
  const response = await api.get(`/stocks/search?q=${query}`);
  return response.data;
};

export const buyStock = async (userId, companyId, quantity) => {
  const response = await api.post('/trading/buy', {
    user_id: userId,
    company_id: companyId,
    quantity: quantity,
  });
  return response.data;
};

export const sellStock = async (userId, companyId, quantity) => {
  const response = await api.post('/trading/sell', {
    user_id: userId,
    company_id: companyId,
    quantity: quantity,
  });
  return response.data;
};
// ACCOUNT

export const getAccount = async (userId) => {
  const response = await api.get(`/account/${userId}`);
  return response.data;
};

export const depositCash = async (userId, amount) => {
  const response = await api.post('/account/deposit', {
    user_id: userId,
    amount: amount,
  });
  return response.data;
};

export const withdrawCash = async (userId, amount) => {
  const response = await api.post('/account/withdraw', {
    user_id: userId,
    amount: amount,
  });
  return response.data;
};

// TRANSACTIONS

export const getTransactions = async (userId, limit = null) => {
  const url = limit ? `/transactions/${userId}?limit=${limit}` : `/transactions/${userId}`;
  const response = await api.get(url);
  return response.data;
};

export const getDividends = async (userId, limit = null) => {
  const url = limit ? `/dividends/${userId}?limit=${limit}` : `/dividends/${userId}`;
  const response = await api.get(url);
  return response.data;
};

// WATCHLIST

export const getWatchlist = async (userId) => {
  const response = await api.get(`/watchlist/${userId}`);
  return response.data;
};

export const addToWatchlist = async (userId, companyId, targetPrice, notes) => {
  const response = await api.post('/watchlist/add', {
    user_id: userId,
    company_id: companyId,
    target_price: targetPrice,
    notes: notes,
  });
  return response.data;
};

export const removeFromWatchlist = async (userId, companyId) => {
  const response = await api.post('/watchlist/remove', {
    user_id: userId,
    company_id: companyId,
  });
  return response.data;
};

export default api;