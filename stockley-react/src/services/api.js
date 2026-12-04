import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 15000,
});

export const checkBackend = async () => {
  const response = await api.get("/health");
  return response.data;
};

export default api;