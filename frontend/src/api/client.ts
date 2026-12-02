import axios from "axios";

export const api = axios.create({
  baseURL: "http://localhost:8000",
  withCredentials: true,
});

let refreshPromise: Promise<unknown> | null = null;

api.interceptors.response.use(undefined, async (error: unknown) => {
  if (!axios.isAxiosError(error) || !error.config) {
    return Promise.reject(error);
  }

  const original = error.config as typeof error.config & { _retry?: boolean };
  const isAuth =
    original.url?.includes("/auth/login") ||
    original.url?.includes("/auth/refresh");

  if (error.response?.status !== 401 || original._retry || isAuth) {
    return Promise.reject(error);
  }

  original._retry = true;

  try {
    if (!refreshPromise) {
      refreshPromise = api.post("/auth/refresh").finally(() => {
        refreshPromise = null;
      });
    }

    await refreshPromise;
    return api(original);
  } catch (err: unknown) {
    if (
      axios.isAxiosError(err) &&
      (err.response?.status === 401 || err.response?.status === 403)
    ) {
      window.dispatchEvent(new Event("auth:expired"));
    }
    return Promise.reject(err);
  }
});
