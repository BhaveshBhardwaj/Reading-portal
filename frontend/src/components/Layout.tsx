import { useState } from "react";
import { Link, Outlet, useNavigate } from "react-router";

import { homePathFor } from "../api/auth";
import { useAuth } from "../auth/AuthContext";
import { ConnectionStatus } from "./ConnectionStatus";

export function Layout() {
  const { state, signOut } = useAuth();
  const navigate = useNavigate();
  const [leaving, setLeaving] = useState(false);
  const [logoutError, setLogoutError] = useState<string | null>(null);

  async function handleSignOut() {
    setLeaving(true);
    setLogoutError(null);
    try {
      await signOut();
      void navigate("/login", { replace: true });
    } catch {
      setLogoutError("Could not log you out. Check your connection and try again.");
    } finally {
      setLeaving(false);
    }
  }

  return (
    <>
      <header className="site-header">
        <Link to={state.status === "authenticated" ? homePathFor(state.user.role) : "/login"}>
          Online Reading Portal
        </Link>
        {state.status === "authenticated" ? (
          <div className="session">
            <span>
              {state.user.name} ({state.user.role === "ADMIN" ? "Admin" : "Reader"})
            </span>
            <button type="button" onClick={() => void handleSignOut()} disabled={leaving}>
              Log out
            </button>
          </div>
        ) : null}
      </header>
      {logoutError !== null ? (
        <p role="alert" className="form-error banner">
          {logoutError}
        </p>
      ) : null}
      <main>
        <Outlet />
      </main>
      <footer>
        <ConnectionStatus />
      </footer>
    </>
  );
}
