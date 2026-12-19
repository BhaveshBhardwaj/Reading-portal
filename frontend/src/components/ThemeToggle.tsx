import { useState } from "react";

type Theme = "day" | "night";

/** Switches between the day and night colours for this visit. It is not stored in the browser. */
export function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>(
    document.documentElement.dataset.theme === "night" ? "night" : "day",
  );
  function flip() {
    const next: Theme = theme === "day" ? "night" : "day";
    if (next === "night") {
      document.documentElement.dataset.theme = "night";
    } else {
      delete document.documentElement.dataset.theme;
    }
    setTheme(next);
  }
  return (
    <button type="button" onClick={flip}>
      {theme === "day" ? "Night mode" : "Day mode"}
    </button>
  );
}
