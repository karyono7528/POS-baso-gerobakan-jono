import { env } from '$env/dynamic/public';
import { browser } from '$app/environment';
import { clearSession } from '#lib/stores/auth.js';

const publicApiKey = ['PUBLIC', 'API_BASE_URL'].join('_');
const API_BASE_URL = (env[publicApiKey] || 'http://localhost:8000').replace(/\/$/, '');

export class ApiError extends Error {
  constructor(message, status, code, payload) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.payload = payload;
  }
}

export async function request(path, { method = 'GET', body, headers = {}, ...options } = {}) {
  const token = browser ? localStorage.getItem('baso_access_token') : null;
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    method,
    headers: {
      ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...headers
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) })
  });

  if (response.status === 204) return null;
  const contentType = response.headers.get('content-type') || '';
  const payload = contentType.includes('application/json')
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const message = typeof payload === 'string'
      ? payload
      : payload?.detail || payload?.message || 'Permintaan gagal. Silakan coba kembali.';
    if (response.status === 401 && browser) {
      clearSession();
      window.dispatchEvent(new CustomEvent('baso:unauthorized'));
    }
    throw new ApiError(message, response.status, payload?.code, payload);
  }
  return payload;
}

export const api = {
  login: (credentials) => request('/api/v1/auth/login', { method: 'POST', body: credentials }),
  me: () => request('/api/v1/auth/me'),
  logout: () => request('/api/v1/auth/logout', { method: 'POST' }),
  menus: () => request('/api/v1/menus'),
  menu: (id) => request(`/api/v1/menus/${encodeURIComponent(id)}`),
  createMenu: (menu) => request('/api/v1/menus', { method: 'POST', body: menu }),
  updateMenu: (id, patch) => request(`/api/v1/menus/${encodeURIComponent(id)}`, { method: 'PATCH', body: patch }),
  setStock: (id, stock) => request(`/api/v1/menus/${encodeURIComponent(id)}/stock`, { method: 'PATCH', body: stock }),
  createOrder: (order, idempotencyKey) => request('/api/v1/orders', {
    method: 'POST',
    headers: { 'Idempotency-Key': idempotencyKey },
    body: order
  }),
  order: (id) => request(`/api/v1/orders/${encodeURIComponent(id)}`),
  dailyReport: (date) => request(`/api/v1/reports/daily?tanggal=${encodeURIComponent(date)}`)
};

export function records(payload) {
  if (Array.isArray(payload)) return payload;
  return payload?.items || payload?.data || payload?.menus || [];
}
