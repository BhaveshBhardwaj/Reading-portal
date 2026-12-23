import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { App } from "./App";
import { ADMIN, HEALTH_OK, READER, apiError, json, mockApi } from "./test/mockApi";

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

const SIGNED_OUT = () => json(200, { user: null });
const ANONYMOUS = () => apiError(401, "not_authenticated", "Sign in to continue.");

beforeEach(() => {
  document.cookie = "csrftoken=test-token";
});

describe("signed out", () => {
  it("sends a visitor from a protected page to the login form", async () => {
    mockApi({ "GET /api/auth/session/": SIGNED_OUT, "GET /api/health/": HEALTH_OK });

    renderAt("/");

    expect(await screen.findByRole("heading", { name: "Log in" })).toBeInTheDocument();
  });

  it("logs a reader in, greets them and sends the CSRF header", async () => {
    const calls = mockApi({
      "GET /api/auth/session/": SIGNED_OUT,
      "GET /api/health/": HEALTH_OK,
      "GET /api/library/?status=READING": () => json(200, []),
      "GET /api/dashboard/reader/": () =>
        json(200, {
          completed: 0,
          in_progress: 0,
          pending: 0,
          total_pages_read: 0,
          streak_days: 0,
          pages_per_day: [],
          books: [],
        }),
      "GET /api/books/": () =>
        json(200, { count: 0, page: 1, page_size: 12, total_pages: 1, results: [] }),
      "POST /api/auth/login/": () => json(200, READER),
    });
    const user = userEvent.setup();
    renderAt("/login");

    await user.type(await screen.findByLabelText("Email"), "rhea@example.test");
    await user.type(screen.getByLabelText("Password"), "correct-horse-battery");
    await user.click(screen.getByRole("button", { name: "Log in" }));

    expect(await screen.findByRole("heading", { name: /Rhea/ })).toBeInTheDocument();
    const post = calls.find((call) => call.method === "POST");
    expect(post?.headers.get("X-CSRFToken")).toBe("test-token");
    expect(post?.body).toEqual({ email: "rhea@example.test", password: "correct-horse-battery" });
  });

  it("shows the server's message for a wrong password and keeps the form", async () => {
    mockApi({
      "GET /api/auth/session/": SIGNED_OUT,
      "GET /api/health/": HEALTH_OK,
      "GET /api/library/?status=READING": () => json(200, []),
      "GET /api/dashboard/reader/": () =>
        json(200, {
          completed: 0,
          in_progress: 0,
          pending: 0,
          total_pages_read: 0,
          streak_days: 0,
          pages_per_day: [],
          books: [],
        }),
      "GET /api/books/": () =>
        json(200, { count: 0, page: 1, page_size: 12, total_pages: 1, results: [] }),
      "POST /api/auth/login/": () =>
        apiError(400, "invalid_credentials", "Email or password is incorrect."),
    });
    const user = userEvent.setup();
    renderAt("/login");

    await user.type(await screen.findByLabelText("Email"), "rhea@example.test");
    await user.type(screen.getByLabelText("Password"), "wrong-password");
    await user.click(screen.getByRole("button", { name: "Log in" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Email or password is incorrect.");
    expect(screen.getByRole("button", { name: "Log in" })).toBeEnabled();
  });

  it("shows a message when the server cannot be reached during login", async () => {
    mockApi({ "GET /api/auth/session/": SIGNED_OUT, "GET /api/health/": HEALTH_OK });
    const user = userEvent.setup();
    renderAt("/login");

    await user.type(await screen.findByLabelText("Email"), "rhea@example.test");
    await user.type(screen.getByLabelText("Password"), "whatever-pass");
    await user.click(screen.getByRole("button", { name: "Log in" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Cannot reach the server");
  });

  it("shows each field error from sign-up next to its field", async () => {
    mockApi({
      "GET /api/auth/session/": SIGNED_OUT,
      "GET /api/health/": HEALTH_OK,
      "GET /api/library/?status=READING": () => json(200, []),
      "GET /api/dashboard/reader/": () =>
        json(200, {
          completed: 0,
          in_progress: 0,
          pending: 0,
          total_pages_read: 0,
          streak_days: 0,
          pages_per_day: [],
          books: [],
        }),
      "GET /api/books/": () =>
        json(200, { count: 0, page: 1, page_size: 12, total_pages: 1, results: [] }),
      "POST /api/auth/signup/": () =>
        apiError(400, "validation_error", "Check the highlighted fields.", {
          email: ["An account with this email already exists."],
        }),
    });
    const user = userEvent.setup();
    renderAt("/signup");

    await user.type(await screen.findByLabelText("Name"), "Rhea");
    await user.type(screen.getByLabelText("Email"), "rhea@example.test");
    await user.type(screen.getByLabelText("Password"), "correct-horse-battery");
    await user.click(screen.getByRole("button", { name: "Sign up" }));

    const email = await screen.findByLabelText("Email");
    expect(email).toHaveAccessibleDescription("An account with this email already exists.");
    expect(email).toHaveAttribute("aria-invalid", "true");
  });

  it("sends a new reader to login with a confirmation", async () => {
    mockApi({
      "GET /api/auth/session/": SIGNED_OUT,
      "GET /api/health/": HEALTH_OK,
      "GET /api/library/?status=READING": () => json(200, []),
      "GET /api/dashboard/reader/": () =>
        json(200, {
          completed: 0,
          in_progress: 0,
          pending: 0,
          total_pages_read: 0,
          streak_days: 0,
          pages_per_day: [],
          books: [],
        }),
      "GET /api/books/": () =>
        json(200, { count: 0, page: 1, page_size: 12, total_pages: 1, results: [] }),
      "POST /api/auth/signup/": () => json(201, READER),
    });
    const user = userEvent.setup();
    renderAt("/signup");

    await user.type(await screen.findByLabelText("Name"), "Rhea");
    await user.type(screen.getByLabelText("Email"), "rhea@example.test");
    await user.type(screen.getByLabelText("Password"), "correct-horse-battery");
    await user.click(screen.getByRole("button", { name: "Sign up" }));

    expect(await screen.findByRole("heading", { name: "Log in" })).toBeInTheDocument();
    expect(screen.getByText("Account created. Log in to start reading.")).toBeInTheDocument();
  });
});

describe("signed in", () => {
  it("keeps a reader out of the admin area", async () => {
    mockApi({
      "GET /api/auth/session/": () => json(200, { user: READER }),
      "GET /api/health/": HEALTH_OK,
    });

    renderAt("/admin");

    expect(await screen.findByRole("heading", { name: /Rhea/ })).toBeInTheDocument();
  });

  it("sends an admin to the admin home and away from reader pages", async () => {
    mockApi({
      "GET /api/auth/session/": () => json(200, { user: ADMIN }),
      "GET /api/health/": HEALTH_OK,
      "GET /api/dashboard/admin/": () =>
        json(200, {
          total_users: 1,
          active_users_7d: 0,
          total_books: 0,
          books_being_read: 0,
          most_read: [],
          pages_per_day: [],
          completed_books: 0,
          total_page_turns: 0,
          purchases: 0,
          revenue: 0,
          categories: [],
        }),
    });

    renderAt("/");

    expect(await screen.findByRole("heading", { name: "Dashboard" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Users" })).toBeInTheDocument();
  });

  it("does not show the login form to someone already signed in", async () => {
    mockApi({
      "GET /api/auth/session/": () => json(200, { user: READER }),
      "GET /api/health/": HEALTH_OK,
    });

    renderAt("/login");

    expect(await screen.findByRole("heading", { name: /Rhea/ })).toBeInTheDocument();
  });

  it("logs out and returns to the login form", async () => {
    const calls = mockApi({
      "GET /api/auth/session/": () => json(200, { user: READER }),
      "GET /api/health/": HEALTH_OK,
      "GET /api/library/?status=READING": () => json(200, []),
      "GET /api/dashboard/reader/": () =>
        json(200, {
          completed: 0,
          in_progress: 0,
          pending: 0,
          total_pages_read: 0,
          streak_days: 0,
          pages_per_day: [],
          books: [],
        }),
      "GET /api/books/": () =>
        json(200, { count: 0, page: 1, page_size: 12, total_pages: 1, results: [] }),
      "POST /api/auth/logout/": () => json(204),
    });
    const user = userEvent.setup();
    renderAt("/");

    await user.click(await screen.findByRole("button", { name: "Log out" }));

    expect(await screen.findByRole("heading", { name: "Log in" })).toBeInTheDocument();
    expect(calls.some((call) => call.method === "POST" && call.url === "/api/auth/logout/")).toBe(
      true,
    );
  });

  it("stays signed in and says so when the server cannot end the session", async () => {
    mockApi({
      "GET /api/auth/session/": () => json(200, { user: READER }),
      "GET /api/health/": HEALTH_OK,
      "GET /api/library/?status=READING": () => json(200, []),
      "GET /api/dashboard/reader/": () =>
        json(200, {
          completed: 0,
          in_progress: 0,
          pending: 0,
          total_pages_read: 0,
          streak_days: 0,
          pages_per_day: [],
          books: [],
        }),
      "GET /api/books/": () =>
        json(200, { count: 0, page: 1, page_size: 12, total_pages: 1, results: [] }),
      "POST /api/auth/logout/": () => apiError(500, "server_error", "Something went wrong."),
    });
    const user = userEvent.setup();
    renderAt("/");

    await user.click(await screen.findByRole("button", { name: "Log out" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Could not log you out");
    expect(screen.getByRole("heading", { name: /Rhea/ })).toBeInTheDocument();
  });

  it("treats a 401 from any call as the end of the session", async () => {
    const { apiRequest } = await import("./api/client");
    mockApi({
      "GET /api/auth/session/": () => json(200, { user: READER }),
      "GET /api/health/": HEALTH_OK,
      "GET /api/library/?status=READING": () => json(200, []),
      "GET /api/dashboard/reader/": () =>
        json(200, {
          completed: 0,
          in_progress: 0,
          pending: 0,
          total_pages_read: 0,
          streak_days: 0,
          pages_per_day: [],
          books: [],
        }),
      "GET /api/books/": () =>
        json(200, { count: 0, page: 1, page_size: 12, total_pages: 1, results: [] }),
      "GET /api/later/": ANONYMOUS,
    });
    renderAt("/");
    await screen.findByRole("heading", { name: /Rhea/ });

    await expect(apiRequest("/api/later/")).rejects.toMatchObject({ status: 401 });

    expect(await screen.findByRole("heading", { name: "Log in" })).toBeInTheDocument();
  });
});

describe("unknown pages", () => {
  it("shows a not-found page", async () => {
    mockApi({ "GET /api/auth/session/": SIGNED_OUT, "GET /api/health/": HEALTH_OK });

    renderAt("/no-such-page");

    expect(await screen.findByRole("heading", { name: "Page not found" })).toBeInTheDocument();
  });
});
