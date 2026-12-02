import { useEffect, type ReactNode } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import axios from "axios";
import { api } from "@/api/client";
import type { User } from "@/lib/types";
import { AuthContext, type AuthState } from "@/auth/auth-context";

const AUTH_QUERY_KEY = ["auth", "me"] as const;

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();

  useEffect(() => {
    const handleExpired = () => {
      queryClient.setQueryData(AUTH_QUERY_KEY, null);
    };

    window.addEventListener("auth:expired", handleExpired);
    return () => window.removeEventListener("auth:expired", handleExpired);
  }, [queryClient]);

  const {
    data: user,
    isPending,
    isError,
  } = useQuery<User | null>({
    queryKey: AUTH_QUERY_KEY,
    queryFn: async () => {
      try {
        const response = await api.get<User>("/auth/me");
        return response.data;
      } catch (error: unknown) {
        if (axios.isAxiosError(error) && error.response?.status === 401) {
          return null;
        }
        throw error;
      }
    },
    retry: (failureCount, error) => {
      if (axios.isAxiosError(error) && error.response?.status === 401) {
        return false;
      }
      return failureCount < 2;
    },
  });

  const state: AuthState = isPending
    ? { status: "loading" }
    : isError
      ? { status: "error" }
      : user
        ? { status: "authenticated", user }
        : { status: "anonymous" };

  const login = async (email: string, password: string) => {
    const response = await api.post<User>("/auth/login", { email, password });
    queryClient.setQueryData(AUTH_QUERY_KEY, response.data);
  };

  const register = async (email: string, password: string) => {
    const response = await api.post<User>("/auth/register", {
      email,
      password,
    });
    queryClient.setQueryData(AUTH_QUERY_KEY, response.data);
  };

  const logout = async () => {
    try {
      await api.post("/auth/logout");
    } finally {
      queryClient.clear();
      queryClient.setQueryData(AUTH_QUERY_KEY, null);
    }
  };

  return (
    <AuthContext.Provider value={{ state, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}
