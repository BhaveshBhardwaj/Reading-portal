import type { ReactNode } from "react";

const COVERS = [
  ["alice", "Alice’s Adventures in Wonderland"],
  ["sherlock", "The Adventures of Sherlock Holmes"],
  ["dracula", "Dracula"],
  ["timemachine", "The Time Machine"],
  ["pride", "Pride and Prejudice"],
  ["frankenstein", "Frankenstein"],
] as const;

/** Sign-in layout: floating covers and a short pitch beside the form. */
export function AuthShell({ children }: { children: ReactNode }) {
  return (
    <div className="auth-shell">
      <aside className="auth-hero" aria-label="About the portal">
        <div className="auth-covers" aria-hidden="true">
          {COVERS.map(([key], i) => (
            <img key={key} src={`/covers/${key}.svg`} alt="" className={`float float-${i + 1}`} />
          ))}
        </div>
        <div className="auth-pitch">
          <h2>Your books, and your place in them, on every device.</h2>
          <p>
            The portal saves the page you are on every time you turn it. Log in anywhere and carry
            on from the same sentence.
          </p>
        </div>
      </aside>
      <div className="auth-card">{children}</div>
    </div>
  );
}
