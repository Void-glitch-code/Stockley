
import api from "./api";

export const getWatchlist = async () => {
  const { data } = await api.get("/api/watchlist");
  return data;
};

export const addToWatchlist = async (symbol) => {
  const { data } = await api.post("/api/watchlist", { symbol });
  return data;
};

export const removeFromWatchlist = async (symbol) => {
  await api.delete(`/api/watchlist/${encodeURIComponent(symbol)}`);
};
