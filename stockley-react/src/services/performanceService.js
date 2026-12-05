
import api from "./api";

export const getStockPerformance = async (symbol) => {
  const { data } = await api.get(
    `/api/stocks/${encodeURIComponent(symbol)}/performance`
  );

  return data;
};
