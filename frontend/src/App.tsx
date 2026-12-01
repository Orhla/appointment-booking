import { BrowserRouter, Routes, Route, Navigate } from "react-router";
import { ProtectedRoute, GuestRoute } from "@/auth/ProtectedRoute";
import { LoginPage } from "@/pages/LoginPage";
import { RegisterPage } from "@/pages/RegisterPage";
import { PublicServicesPage } from "@/pages/PublicServicesPage";
import { DashboardPage } from "@/pages/DashboardPage";

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/public" element={<PublicServicesPage />} />

        <Route element={<GuestRoute />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
        </Route>

        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<DashboardPage />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
