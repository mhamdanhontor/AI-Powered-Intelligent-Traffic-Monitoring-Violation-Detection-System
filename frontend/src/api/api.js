import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 600000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("safe_traffic_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      console.error("API Error:", error.response.status, error.response.data);
      if (error.response.status === 401) {
        localStorage.removeItem("safe_traffic_token");
        localStorage.removeItem("safe_traffic_user");
        if (!window.location.pathname.includes("/login")) {
          window.location.href = "/login";
        }
      }
    } else if (error.request) {
      console.error("API Error: Backend not responding");
    } else {
      console.error("API Error:", error.message);
    }
    return Promise.reject(error);
  }
);

export default api;
