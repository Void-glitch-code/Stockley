
import api from "./api";

export const getTrendingStocks = async () => {
  const { data } = await api.get("/api/market/trending");
  return data;
};
