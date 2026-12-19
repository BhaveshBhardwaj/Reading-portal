import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { App } from "./App";

function respondWith(status: number, body: unknown) {
  return vi.spyOn(globalThis, "fetch").mockResolvedValue(
    new Response(JSON.stringify(body), {
      status,
      headers: { "Content-Type": "application/json" },
    }),
  );
}

describe("App", () => {
  it("shows the title and a checking message first", () => {
    vi.spyOn(globalThis, "fetch").mockReturnValue(new Promise(() => undefined));

    render(<App />);

    expect(screen.getByRole("heading", { name: "Online Reading Portal" })).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("Checking the connection");
  });

  it("reports when the server and database are reachable", async () => {
    const fetchSpy = respondWith(200, { status: "ok" });

    render(<App />);

    expect(await screen.findByText("The server and database are reachable.")).toBeInTheDocument();
    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/health/",
      expect.objectContaining({ headers: { Accept: "application/json" } }),
    );
  });

  it("explains when the database is unreachable (503)", async () => {
    respondWith(503, { status: "unavailable" });

    render(<App />);

    expect(await screen.findByText(/cannot reach the database/i)).toBeInTheDocument();
  });

  it("explains when the server cannot be reached at all", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(new TypeError("Failed to fetch"));

    render(<App />);

    expect(await screen.findByText(/Cannot reach the server/)).toBeInTheDocument();
  });

  it("treats an unexpected response body as an error", async () => {
    respondWith(200, { unexpected: true });

    render(<App />);

    expect(await screen.findByText(/Cannot reach the server/)).toBeInTheDocument();
  });
});
