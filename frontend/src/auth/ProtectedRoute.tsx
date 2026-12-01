import { Navigate, Outlet, useLocation } from "react-router";
import { useAuth } from "@/auth/useAuth";
import type { Role } from "@/lib/types";
import {
  AuthErrorPage,
  ForbiddenPage,
  FullPageLoader,
} from "@/components/auth/AuthFallbacks";

interface ProtectedRouteProps {
  roles?: Role[];
}

export function ProtectedRoute({ roles }: ProtectedRouteProps) {
  const { state } = useAuth();
  const location = useLocation();

  if (state.status === "loading") {
    return <FullPageLoader />;
  }

  if (state.status === "error") {
    return <AuthErrorPage />;
  }

  if (state.status === "anonymous") {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (roles && !roles.includes(state.user.role)) {
    return <ForbiddenPage />;
  }

  return <Outlet />;
}

export function GuestRoute() {
  const { state } = useAuth();
  const location = useLocation();

  if (state.status === "loading") {
    return <FullPageLoader />;
  }

  if (state.status === "error") {
    return <AuthErrorPage />;
  }

  if (state.status === "authenticated") {
    const from = location.state?.from;
    return <Navigate to={from ?? "/"} replace />;
  }

  return <Outlet />;
}
