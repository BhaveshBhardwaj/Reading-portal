import { useState } from "react";

type Theme = "midnight" | "paper";

/** Switches the colour theme for this visit. It is deliberately not stored in the browser. */
export function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>(
    document.documentElement.dataset.theme === "paper" ? "paper" : "midnight",
  );
  function flip() {
    const next: Theme = theme === "midnight" ? "paper" : "midnight";
    document.documentElement.dataset.theme = next;
    setTheme(next);
  }
  return (
    <button type="button" onClick={flip} aria-label="Switch colour theme">
      {theme === "midnight" ? "☀️ Paper" : "🌙 Midnight"}
    </button>
  );
}
