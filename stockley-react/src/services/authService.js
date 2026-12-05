
import api from "./api";

export const register = async (email, password) => {
  const { data } = await api.post("/api/auth/register", {
    email,
    password,
  });

  return data;
};

export const login = async (email, password) => {
  const formData = new URLSearchParams();

  formData.append("username", email);
  formData.append("password", password);

  const { data } = await api.post(
    "/api/auth/login",
    formData,
    {
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
    }
  );

  localStorage.setItem("stockley_token", data.access_token);

  return data;
};

export const getCurrentUser = async () => {
  const { data } = await api.get("/api/auth/me");
  return data;
};

export const logout = () => {
  localStorage.removeItem("stockley_token");
};
