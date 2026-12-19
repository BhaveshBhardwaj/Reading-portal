import { useEffect, useState } from "react";

import { fetchHealth, type HealthStatus } from "./api/health";

type ConnectionState = HealthStatus | "checking" | "error";

const MESSAGES: Record<ConnectionState, string> = {
  checking: "Checking the connection…",
  ok: "The server and database are reachable.",
  unavailable: "The server is up, but it cannot reach the database. Try again shortly.",
  error: "Cannot reach the server. Check that the backend is running.",
};

export function App() {
  const [state, setState] = useState<ConnectionState>("checking");

  useEffect(() => {
    const controller = new AbortController();
    fetchHealth(controller.signal)
      .then(setState)
      .catch(() => {
        if (!controller.signal.aborted) {
          setState("error");
        }
      });
    return () => {
      controller.abort();
    };
  }, []);

  return (
    <main>
      <h1>Online Reading Portal</h1>
      <p role="status" className={`status status-${state}`}>
        {MESSAGES[state]}
      </p>
    </main>
  );
}
