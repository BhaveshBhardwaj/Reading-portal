import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ConnectionStatus } from "./ConnectionStatus";
import { apiError, json, mockApi } from "../test/mockApi";

describe("ConnectionStatus", () => {
  it("starts by saying it is checking", () => {
    vi.spyOn(globalThis, "fetch").mockReturnValue(new Promise(() => undefined));

    render(<ConnectionStatus />);

    expect(screen.getByRole("status")).toHaveTextContent("Checking the connection");
  });

  it("reports when the server and database are reachable", async () => {
    mockApi({ "GET /api/health/": () => json(200, { status: "ok" }) });

    render(<ConnectionStatus />);

    expect(await screen.findByText("The server and database are reachable.")).toBeInTheDocument();
  });

  it("explains when the database is unreachable (503)", async () => {
    mockApi({ "GET /api/health/": () => json(503, { status: "unavailable" }) });

    render(<ConnectionStatus />);

    expect(await screen.findByText(/cannot reach the database/i)).toBeInTheDocument();
  });

  it("explains when the server cannot be reached at all", async () => {
    mockApi({});

    render(<ConnectionStatus />);

    expect(await screen.findByText(/Cannot reach the server/)).toBeInTheDocument();
  });

  it("treats an unexpected response as an error", async () => {
    mockApi({ "GET /api/health/": () => apiError(500, "server_error", "No.") });

    render(<ConnectionStatus />);

    expect(await screen.findByText(/Cannot reach the server/)).toBeInTheDocument();
  });
});
