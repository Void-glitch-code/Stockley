
import api from "./api";

export const getPricePrediction = async (symbol) => {
  const { data } = await api.get(
    `/api/predict/${encodeURIComponent(symbol)}`
  );

  return data;
};

export const getDirectionPrediction = async (symbol) => {
  const { data } = await api.get(
    `/api/predict/${encodeURIComponent(symbol)}/direction`
  );

  return data;
};

export const getForecast = async (symbol) => {
  const { data } = await api.get(
    `/api/stocks/${encodeURIComponent(symbol)}/forecast`
  );

  return data;
};
