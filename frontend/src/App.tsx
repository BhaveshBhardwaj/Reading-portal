import { Route, Routes } from "react-router";

import { AuthProvider } from "./auth/AuthContext";
import { RedirectIfSignedIn, RequireRole } from "./auth/guards";
import { Layout } from "./components/Layout";
import { AdminHomePage, NotFoundPage, ReaderHomePage } from "./pages/HomePages";
import { LoginPage } from "./pages/LoginPage";
import { SignupPage } from "./pages/SignupPage";

export function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route element={<Layout />}>
          <Route element={<RedirectIfSignedIn />}>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/signup" element={<SignupPage />} />
          </Route>
          <Route element={<RequireRole role="READER" />}>
            <Route path="/" element={<ReaderHomePage />} />
          </Route>
          <Route element={<RequireRole role="ADMIN" />}>
            <Route path="/admin" element={<AdminHomePage />} />
          </Route>
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Routes>
    </AuthProvider>
  );
}
