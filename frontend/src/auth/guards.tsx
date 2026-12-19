import { Navigate, Outlet, useLocation } from "react-router";

import { homePathFor } from "../api/auth";
import type { Role } from "../api/auth";
import { useAuth } from "./AuthContext";

/** Convenience only: the server enforces every permission. This just avoids showing dead pages. */
export function RequireRole({ role }: { role: Role }) {
  const { state } = useAuth();
  const location = useLocation();

  if (state.status === "loading") {
    return <p role="status">Loading…</p>;
  }
  if (state.status === "anonymous") {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }
  if (state.user.role !== role) {
    return <Navigate to={homePathFor(state.user.role)} replace />;
  }
  return <Outlet />;
}

/** Login and sign-up make no sense for someone already signed in. */
export function RedirectIfSignedIn() {
  const { state } = useAuth();

  if (state.status === "loading") {
    return <p role="status">Loading…</p>;
  }
  if (state.status === "authenticated") {
    return <Navigate to={homePathFor(state.user.role)} replace />;
  }
  return <Outlet />;
}
