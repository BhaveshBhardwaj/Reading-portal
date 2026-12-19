/** A failed API call, with the server's error code and per-field messages when it sent them. */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly fields: Readonly<Record<string, readonly string[]>>;

  constructor(
    status: number,
    code: string,
    message: string,
    fields: Readonly<Record<string, readonly string[]>> = {},
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.fields = fields;
  }
}

const UNSAFE_METHODS = new Set(["POST", "PUT", "PATCH", "DELETE"]);
const NETWORK_MESSAGE = "Cannot reach the server. Check your connection and try again.";

let onUnauthorized: (() => void) | null = null;

/** Lets the auth layer learn that the session ended (a 401 on any call except sign-in). */
export function setUnauthorizedHandler(handler: (() => void) | null): void {
  onUnauthorized = handler;
}

function readCookie(name: string): string | null {
  for (const part of document.cookie.split("; ")) {
    const separator = part.indexOf("=");
    if (separator > 0 && part.slice(0, separator) === name) {
      return decodeURIComponent(part.slice(separator + 1));
    }
  }
  return null;
}

async function csrfToken(): Promise<string> {
  const existing = readCookie("csrftoken");
  if (existing !== null) {
    return existing;
  }
  await fetch("/api/auth/csrf/", { credentials: "same-origin" });
  const token = readCookie("csrftoken");
  if (token === null) {
    throw new ApiError(0, "csrf_unavailable", "Could not start a secure session. Reload the page.");
  }
  return token;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function toFields(value: unknown): Record<string, string[]> {
  const fields: Record<string, string[]> = {};
  if (isRecord(value)) {
    for (const [key, messages] of Object.entries(value)) {
      if (Array.isArray(messages)) {
        fields[key] = messages.filter((m): m is string => typeof m === "string");
      }
    }
  }
  return fields;
}

function toApiError(status: number, body: unknown): ApiError {
  const error = isRecord(body) ? body.error : undefined;
  if (isRecord(error) && typeof error.code === "string" && typeof error.message === "string") {
    return new ApiError(status, error.code, error.message, toFields(error.fields));
  }
  return new ApiError(status, "error", "Something went wrong. Try again.");
}

export type RequestOptions = {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
  signal?: AbortSignal;
  /** A 401 here is an answer (for example "not signed in"), not a lost session. */
  expectUnauthorized?: boolean;
};

/** Calls the JSON API with the session cookie and, for writes, the CSRF header. */
export async function apiRequest(path: string, options: RequestOptions = {}): Promise<unknown> {
  const method = options.method ?? "GET";
  const headers: Record<string, string> = { Accept: "application/json" };
  if (options.body !== undefined) {
    headers["Content-Type"] = "application/json";
  }
  if (UNSAFE_METHODS.has(method)) {
    headers["X-CSRFToken"] = await csrfToken();
  }

  let response: Response;
  try {
    response = await fetch(path, {
      method,
      headers,
      credentials: "same-origin",
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
      signal: options.signal,
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") {
      throw error;
    }
    throw new ApiError(0, "network", NETWORK_MESSAGE);
  }

  if (response.status === 204) {
    return undefined;
  }
  let body: unknown;
  try {
    body = await response.json();
  } catch {
    body = undefined;
  }
  if (!response.ok) {
    if (response.status === 401 && options.expectUnauthorized !== true) {
      onUnauthorized?.();
    }
    throw toApiError(response.status, body);
  }
  return body;
}

/**
 * Like `apiRequest`, for responses whose shape the OpenAPI contract guarantees. The type comes
 * from the generated schema, and the backend's contract tests keep the two in step; the sign-in
 * calls in `auth.ts` still check their data at run time because a wrong answer there is a
 * security matter.
 */
export async function apiJson<T>(path: string, options: RequestOptions = {}): Promise<T> {
  return (await apiRequest(path, options)) as T;
}
