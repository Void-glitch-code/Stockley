
import api from "./api";

export const getStocks = async () => {
  const { data } = await api.get("/api/stocks");
  return data;
};

export const getStockDetails = async (symbol, days = 100) => {
  const { data } = await api.get(
    `/api/stocks/${encodeURIComponent(symbol)}`,
    { params: { days } }
  );

  return data;
};

export const getStockChart = async (symbol, days = 100) => {
  const { data } = await api.get(
    `/api/stocks/${encodeURIComponent(symbol)}/chart`,
    { params: { days } }
  );

  return data;
};

export const compareStocks = async (symbol, compareWith) => {
  const { data } = await api.get(
    `/api/stocks/${encodeURIComponent(symbol)}/comparison`,
    { params: { compare_with: compareWith } }
  );

  return data;
};
