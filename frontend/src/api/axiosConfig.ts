import axios from 'axios';

const api = axios.create({
  // Asumimos que FastAPI corre en el puerto 8000 por defecto
  baseURL: 'http://localhost:8000/api',
});

// Interceptor para inyectar el Token JWT en cada petición
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

export default api;
