// src/services/api.js
import axios from "axios";
import { useAuthStore } from "../store/useAuthStore";

const BASE_URL = "http://localhost:8000";

const api = axios.create({
  baseURL: BASE_URL,
});

api.interceptors.request.use(
  config => {
    const token = useAuthStore.getState().token;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  error => Promise.reject(error)
);

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response && error.response.status === 401) {
      useAuthStore.getState().clearAuth();
      sessionStorage.removeItem("ceventops-auth");
      window.location.href = "/login"; // Redirect to your login page URL
    }
    return Promise.reject(error);
  }
);

export function apiRequest({ url, method = "GET", data = null, params = null, ...rest }) {
  return api({
    url,
    method,
    data,
    params,
    ...rest
  });
}
