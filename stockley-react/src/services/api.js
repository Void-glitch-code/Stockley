
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 20000,
  headers: {
    "Content-Type": "application/json",
  },
});

// Attach authentication token to protected requests.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("stockley_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

// Centralized error handling.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.detail ||
      error.message ||
      "Unable to communicate with Stockley API.";

    console.error("[Stockley API]", message);

    return Promise.reject(error);
  }
);

export const checkBackend = async () => {
  const { data } = await api.get("/health");
  return data;
};

export default api;
