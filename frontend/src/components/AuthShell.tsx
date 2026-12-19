import type { ReactNode } from "react";

/** A two-column layout for the sign-in pages: a pitch on one side, the form on the other. */
export function AuthShell({ children }: { children: ReactNode }) {
  return (
    <div className="auth-shell">
      <aside className="auth-hero" aria-label="About the portal">
        <h2>Read anywhere. Pick up exactly where you left off.</h2>
        <ul>
          <li>Your place is saved on the server after every page turn.</li>
          <li>Continue on any device, after any logout.</li>
          <li>Bookmarks, ratings and a progress bar for every book.</li>
        </ul>
      </aside>
      <div className="auth-card">{children}</div>
    </div>
  );
}
