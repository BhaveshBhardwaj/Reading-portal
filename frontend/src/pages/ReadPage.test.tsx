import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { apiError, json, mockApi } from "../test/mockApi";
import type { MockRequest } from "../test/mockApi";
import { ReadPage } from "./ReadPage";

const OPEN = {
  book_id: 7,
  title: "Test Book",
  author: "Ann",
  page_count: 4,
  last_page: 2,
  status: "READING",
  percent: 50,
  chapters: [{ title: "Part Two", page: 3 }],
  bookmarked_pages: [],
};

const pageBody = (n: number) => ({
  number: n,
  page_count: 4,
  chapter_title: "",
  text: `Text of page ${n}`,
});

function routes(extra: Record<string, (r: MockRequest) => Response> = {}) {
  return {
    "POST /api/books/7/open/": () => json(200, OPEN),
    "GET /api/bookmarks/?book_id=7": () => json(200, []),
    ...Object.fromEntries(
      [1, 2, 3, 4].map((n) => [`GET /api/books/7/pages/${n}/`, () => json(200, pageBody(n))]),
    ),
    ...extra,
  };
}

function renderReader() {
  return render(
    <MemoryRouter initialEntries={["/read/7"]}>
      <Routes>
        <Route path="/read/:id" element={<ReadPage />} />
      </Routes>
    </MemoryRouter>,
  );
}

const saved = (calls: MockRequest[]) =>
  calls.filter((c) => c.method === "PUT").map((c) => (c.body as { page: number }).page);

beforeEach(() => {
  document.cookie = "csrftoken=test-token";
});

describe("reader", () => {
  it("resumes at the saved page and shows Page X of Y", async () => {
    mockApi(routes());
    renderReader();

    expect(await screen.findByText("Text of page 2")).toBeInTheDocument();
    expect(screen.getByText("Page 2 of 4")).toBeInTheDocument();
  });

  it("saves each page turn and says it was saved", async () => {
    const calls = mockApi(
      routes({
        "PUT /api/library/7/progress/": () =>
          json(200, { last_page: 3, status: "READING", percent: 75 }),
      }),
    );
    const user = userEvent.setup();
    renderReader();

    await user.click(await screen.findByRole("button", { name: "Next" }));

    expect(await screen.findByText("Text of page 3")).toBeInTheDocument();
    await screen.findByText("Your place is saved.");
    expect(saved(calls)).toEqual([3]);
  });

  it("after a burst of clicks the last saved page is the one displayed", async () => {
    const calls = mockApi(
      routes({
        "PUT /api/library/7/progress/": () =>
          json(200, { last_page: 4, status: "COMPLETED", percent: 100 }),
      }),
    );
    const user = userEvent.setup();
    renderReader();
    await screen.findByText("Text of page 2");

    await user.click(screen.getByRole("button", { name: "Next" }));
    await user.click(screen.getByRole("button", { name: "Next" }));
    await user.click(screen.getByRole("button", { name: "Previous" }));
    await user.click(screen.getByRole("button", { name: "Next" }));

    await screen.findByText("Text of page 4");
    await waitFor(() => {
      expect(saved(calls).at(-1)).toBe(4);
    });
    expect(screen.getByRole("button", { name: "Next" })).toBeDisabled();
  });

  it("supports the arrow keys", async () => {
    const calls = mockApi(
      routes({
        "PUT /api/library/7/progress/": () =>
          json(200, { last_page: 1, status: "READING", percent: 25 }),
      }),
    );
    const user = userEvent.setup();
    renderReader();
    await screen.findByText("Text of page 2");

    await user.keyboard("{ArrowLeft}");

    await screen.findByText("Text of page 1");
    expect(screen.getByRole("button", { name: "Previous" })).toBeDisabled();
    await waitFor(() => {
      expect(saved(calls)).toEqual([1]);
    });
  });

  it("does not claim the page was saved when the save fails", async () => {
    mockApi(
      routes({
        "PUT /api/library/7/progress/": () =>
          apiError(503, "database_unavailable", "The database is unavailable."),
      }),
    );
    const user = userEvent.setup();
    renderReader();

    await user.click(await screen.findByRole("button", { name: "Next" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Could not save your place");
    expect(screen.queryByText("Your place is saved.")).not.toBeInTheDocument();
  });

  it("jumps to a chapter", async () => {
    const calls = mockApi(
      routes({
        "PUT /api/library/7/progress/": () =>
          json(200, { last_page: 3, status: "READING", percent: 75 }),
      }),
    );
    const user = userEvent.setup();
    renderReader();

    await user.selectOptions(await screen.findByLabelText("Chapter"), "3");

    expect(await screen.findByText("Text of page 3")).toBeInTheDocument();
    expect(saved(calls)).toEqual([3]);
  });

  it("shows a clear message when the book no longer exists", async () => {
    mockApi({ "POST /api/books/7/open/": () => apiError(404, "not_found", "Not found.") });
    renderReader();

    expect(await screen.findByRole("alert")).toHaveTextContent("This book is no longer available.");
  });

  it("shows book text as plain text, never as markup", async () => {
    mockApi(
      routes({
        "GET /api/books/7/pages/2/": () =>
          json(200, { ...pageBody(2), text: "<img src=x onerror=alert(1)>" }),
      }),
    );
    renderReader();

    expect(await screen.findByText("<img src=x onerror=alert(1)>")).toBeInTheDocument();
    expect(document.querySelector("img")).toBeNull();
  });
});
