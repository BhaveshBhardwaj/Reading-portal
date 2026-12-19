import { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router";

import { homePathFor } from "../api/auth";
import { useAuth } from "../auth/AuthContext";
import { ConnectionStatus } from "./ConnectionStatus";
import { ThemeToggle } from "./ThemeToggle";

const READER_LINKS = [
  ["/", "Home"],
  ["/books", "Browse"],
  ["/library", "My library"],
  ["/bookmarks", "Bookmarks"],
  ["/dashboard", "My reading"],
] as const;
const ADMIN_LINKS = [
  ["/admin", "Dashboard"],
  ["/admin/books", "Books"],
  ["/admin/users", "Users"],
] as const;

export function Layout() {
  const { state, signOut } = useAuth();
  const navigate = useNavigate();
  const [leaving, setLeaving] = useState(false);
  const [logoutError, setLogoutError] = useState<string | null>(null);
  const signedIn = state.status === "authenticated";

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
    <div className={signedIn ? "shell" : "shell shell-public"}>
      <aside className="sidebar">
        <Link
          className="brand"
          to={state.status === "authenticated" ? homePathFor(state.user.role) : "/login"}
        >
          Reading Portal
          <small>Read. Resume. Repeat.</small>
        </Link>
        {state.status === "authenticated" ? (
          <nav className="main-nav" aria-label="Main">
            {(state.user.role === "ADMIN" ? ADMIN_LINKS : READER_LINKS).map(([to, label]) => (
              <NavLink key={to} to={to} end={to === "/" || to === "/admin"}>
                {label}
              </NavLink>
            ))}
          </nav>
        ) : null}
        <div className="side-foot">
          {state.status === "authenticated" ? (
            <div className="who">
              <strong>{state.user.name}</strong>
              <span>{state.user.role === "ADMIN" ? "Admin" : "Reader"}</span>
            </div>
          ) : null}
          <ThemeToggle />
          {state.status === "authenticated" ? (
            <button type="button" onClick={() => void handleSignOut()} disabled={leaving}>
              Log out
            </button>
          ) : null}
          <ConnectionStatus />
        </div>
      </aside>
      <div className="content">
        {logoutError !== null ? (
          <p role="alert" className="form-error banner">
            {logoutError}
          </p>
        ) : null}
        <main>
          <Outlet />
        </main>
      </div>
    </div>
  );
}
