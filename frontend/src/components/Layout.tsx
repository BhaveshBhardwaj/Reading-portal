import { useState } from "react";
import type { PointerEvent } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router";

import { homePathFor } from "../api/auth";
import { useAuth } from "../auth/AuthContext";
import { ConnectionStatus } from "./ConnectionStatus";
import { ThemeToggle } from "./ThemeToggle";

const ICONS: Record<string, string> = {
  home: "M3 11l9-8 9 8v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z",
  browse: "M4 4h6v16H4zM12 4h8v7h-8zM12 13h8v7h-8z",
  library: "M5 3h4v18H5zM11 3h4v18h-4zM17.5 4l3.5 1-4 16-3.5-1z",
  bookmark: "M6 3h12v18l-6-4-6 4z",
  chart: "M4 20V10m6 10V4m6 16v-7m5 7H3",
  users: "M16 11a4 4 0 1 0-8 0 4 4 0 0 0 8 0zM4 21a8 8 0 0 1 16 0",
};
const READER_LINKS = [
  ["/", "Home", "home"],
  ["/books", "Browse", "browse"],
  ["/library", "My library", "library"],
  ["/bookmarks", "Bookmarks", "bookmark"],
  ["/dashboard", "My reading", "chart"],
] as const;
const ADMIN_LINKS = [
  ["/admin", "Dashboard", "chart"],
  ["/admin/books", "Books", "library"],
  ["/admin/users", "Users", "users"],
] as const;

/** Moves a soft highlight under the pointer on cards (sets two CSS variables). */
function spotlight(event: PointerEvent<HTMLElement>) {
  const target = event.target;
  if (!(target instanceof Element)) {
    return;
  }
  const card = target.closest<HTMLElement>(".card, .stats > div, .featured, .panel");
  if (card === null) {
    return;
  }
  const box = card.getBoundingClientRect();
  card.style.setProperty("--mx", `${event.clientX - box.left}px`);
  card.style.setProperty("--my", `${event.clientY - box.top}px`);
}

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
    <div className={signedIn ? "shell" : "shell shell-public"} onPointerMove={spotlight}>
      <aside className="sidebar">
        <Link
          className="brand"
          to={state.status === "authenticated" ? homePathFor(state.user.role) : "/login"}
        >
          <span className="brand-row">
            <svg viewBox="0 0 24 24" aria-hidden="true" className="brand-mark">
              <path d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v17H6.5A2.5 2.5 0 0 0 4 21.5zM4 21.5A2.5 2.5 0 0 0 6.5 24H20" />
            </svg>
            Reading Portal
          </span>
          <small>Read. Resume. Repeat.</small>
        </Link>
        {state.status === "authenticated" ? (
          <nav className="main-nav" aria-label="Main">
            {(state.user.role === "ADMIN" ? ADMIN_LINKS : READER_LINKS).map(([to, label, icon]) => (
              <NavLink key={to} to={to} end={to === "/" || to === "/admin"}>
                <svg viewBox="0 0 24 24" aria-hidden="true" className="nav-icon">
                  <path d={ICONS[icon]} />
                </svg>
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
