import { ApiError, apiRequest } from "./client";
import type { components } from "./schema";

export type User = components["schemas"]["User"];
export type Role = User["role"];

function isUser(value: unknown): value is User {
  return (
    typeof value === "object" &&
    value !== null &&
    "id" in value &&
    typeof value.id === "number" &&
    "email" in value &&
    typeof value.email === "string" &&
    "name" in value &&
    typeof value.name === "string" &&
    "role" in value &&
    (value.role === "ADMIN" || value.role === "READER")
  );
}

function asUser(body: unknown): User {
  if (!isUser(body)) {
    throw new ApiError(0, "bad_response", "The server sent an unexpected answer.");
  }
  return body;
}

/** The signed-in user, or null when there is no session. */
export async function fetchCurrentUser(signal?: AbortSignal): Promise<User | null> {
  try {
    return asUser(await apiRequest("/api/auth/me/", { signal, expectUnauthorized: true }));
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      return null;
    }
    throw error;
  }
}

export async function login(email: string, password: string): Promise<User> {
  return asUser(
    await apiRequest("/api/auth/login/", { method: "POST", body: { email, password } }),
  );
}

export type SignupInput = { name: string; email: string; password: string };

export async function signup(input: SignupInput): Promise<User> {
  return asUser(await apiRequest("/api/auth/signup/", { method: "POST", body: input }));
}

export async function logout(): Promise<void> {
  await apiRequest("/api/auth/logout/", { method: "POST", expectUnauthorized: true });
}

/** Where each role lands after signing in. */
export function homePathFor(role: Role): string {
  return role === "ADMIN" ? "/admin" : "/";
}
