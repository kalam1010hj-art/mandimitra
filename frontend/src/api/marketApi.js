import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api",
  timeout: 25000,
});

export function getMarketPrices(params) {
  return api.get("/prices/", { params }).then((response) => response.data);
}
