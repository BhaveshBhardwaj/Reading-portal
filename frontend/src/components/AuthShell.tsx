import type { ReactNode } from "react";

/** Sign-in layout: a short pitch beside the form. */
export function AuthShell({ children }: { children: ReactNode }) {
  return (
    <div className="auth-shell">
      <aside className="auth-hero" aria-label="About the portal">
        <h2>Your books, and your place in them, on every device.</h2>
        <p>
          The portal saves the page you are on every time you turn it. Log in anywhere and carry on
          from the same sentence.
        </p>
      </aside>
      <div className="auth-card">{children}</div>
    </div>
  );
}
