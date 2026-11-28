import { writable } from 'svelte/store';

const initialUser = null;
export const user = writable(initialUser);
export const authReady = writable(false);

export function saveSession(token, profile) {
  if (typeof localStorage !== 'undefined') {
    localStorage.setItem('baso_access_token', token);
  }
  user.set(profile);
  authReady.set(true);
}

export function clearSession() {
  if (typeof localStorage !== 'undefined') {
    localStorage.removeItem('baso_access_token');
  }
  user.set(null);
  authReady.set(true);
}
