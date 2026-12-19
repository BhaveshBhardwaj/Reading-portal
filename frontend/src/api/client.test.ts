import { afterEach, beforeEach, describe, expect, it } from "vitest";

import { ApiError, apiRequest } from "./client";
import { apiError, json, mockApi } from "../test/mockApi";

function clearCookie(name: string) {
  document.cookie = `${name}=; expires=Thu, 01 Jan 1970 00:00:00 GMT`;
}

beforeEach(() => {
  clearCookie("csrftoken");
});

afterEach(() => {
  clearCookie("csrftoken");
});

describe("apiRequest", () => {
  it("does not send a CSRF header on reads", async () => {
    const calls = mockApi({ "GET /api/x/": () => json(200, { ok: true }) });

    await expect(apiRequest("/api/x/")).resolves.toEqual({ ok: true });

    expect(calls[0]?.headers.has("X-CSRFToken")).toBe(false);
  });

  it("fetches a CSRF token first when the cookie is missing, then sends it on writes", async () => {
    const calls = mockApi({
      "GET /api/auth/csrf/": () => {
        document.cookie = "csrftoken=fresh-token";
        return json(204);
      },
      "POST /api/x/": () => json(201, { id: 1 }),
    });

    await apiRequest("/api/x/", { method: "POST", body: { a: 1 } });

    expect(calls.map((call) => `${call.method} ${call.url}`)).toEqual([
      "GET /api/auth/csrf/",
      "POST /api/x/",
    ]);
    expect(calls[1]?.headers.get("X-CSRFToken")).toBe("fresh-token");
    expect(calls[1]?.headers.get("Content-Type")).toBe("application/json");
  });

  it("fails clearly if no CSRF cookie can be obtained", async () => {
    mockApi({ "GET /api/auth/csrf/": () => json(204) });

    await expect(apiRequest("/api/x/", { method: "POST" })).rejects.toMatchObject({
      code: "csrf_unavailable",
    });
  });

  it("returns undefined for 204", async () => {
    document.cookie = "csrftoken=t";
    mockApi({ "DELETE /api/x/1/": () => json(204) });

    await expect(apiRequest("/api/x/1/", { method: "DELETE" })).resolves.toBeUndefined();
  });

  it("turns an error body into an ApiError with field messages", async () => {
    mockApi({
      "GET /api/x/": () => apiError(400, "validation_error", "Bad.", { name: ["Required."] }),
    });

    const error = await apiRequest("/api/x/").catch((caught: unknown) => caught);

    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({
      status: 400,
      code: "validation_error",
      message: "Bad.",
      fields: { name: ["Required."] },
    });
  });

  it("gives a generic error when the body is not the API's error shape", async () => {
    mockApi({ "GET /api/x/": () => new Response("<html>oops</html>", { status: 502 }) });

    await expect(apiRequest("/api/x/")).rejects.toMatchObject({ status: 502, code: "error" });
  });

  it("reports a network failure as status 0", async () => {
    mockApi({});

    await expect(apiRequest("/api/x/")).rejects.toMatchObject({ status: 0, code: "network" });
  });
});
