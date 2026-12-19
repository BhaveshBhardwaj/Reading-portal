import { vi } from "vitest";

export type MockRequest = { method: string; url: string; body: unknown; headers: Headers };
type Handler = (request: MockRequest) => Response;

export function json(status: number, body?: unknown): Response {
  if (body === undefined) {
    return new Response(null, { status });
  }
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

export function apiError(status: number, code: string, message: string, fields = {}): Response {
  return json(status, { error: { code, message, fields } });
}

/**
 * Replaces fetch with a table of "METHOD /path" handlers. An unexpected call fails the test,
 * so a request the code was not supposed to make cannot go unnoticed.
 */
export function mockApi(routes: Record<string, Handler>) {
  const calls: MockRequest[] = [];
  vi.spyOn(globalThis, "fetch").mockImplementation((input, init) => {
    const method = init?.method ?? "GET";
    const url = typeof input === "string" ? input : input instanceof URL ? input.href : input.url;
    const request: MockRequest = {
      method,
      url,
      body: typeof init?.body === "string" ? (JSON.parse(init.body) as unknown) : undefined,
      headers: new Headers(init?.headers),
    };
    calls.push(request);
    const handler = routes[`${method} ${url}`];
    if (handler === undefined) {
      return Promise.reject(new Error(`Unexpected request: ${method} ${url}`));
    }
    return Promise.resolve(handler(request));
  });
  return calls;
}

export const READER = { id: 1, email: "rhea@example.test", name: "Rhea Reader", role: "READER" };
export const ADMIN = { id: 2, email: "ada@example.test", name: "Ada Admin", role: "ADMIN" };

export const HEALTH_OK = (): Response => json(200, { status: "ok" });
