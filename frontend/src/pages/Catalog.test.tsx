import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { beforeEach, describe, expect, it } from "vitest";

import { json, mockApi } from "../test/mockApi";
import { CatalogPage } from "./CatalogPage";

const book = (id: number, title: string, inLibrary = false) => ({
  id,
  title,
  author: "Ann",
  category: "Fiction",
  cover_url: "",
  page_count: 10,
  rating_avg: null,
  rating_count: 0,
  in_library: inLibrary,
  can_read: true,
  price: 0,
});
const paged = (results: ReturnType<typeof book>[]) => ({
  count: results.length,
  page: 1,
  page_size: 12,
  total_pages: 1,
  results,
});

beforeEach(() => {
  document.cookie = "csrftoken=test-token";
});

describe("catalog", () => {
  it("lists books with an empty-rating label and adds to the library", async () => {
    const calls = mockApi({
      "GET /api/books/categories/": () => json(200, { categories: ["Fiction"] }),
      "GET /api/books/?page=1": () => json(200, paged([book(1, "Alpha")])),
      "POST /api/library/": () => json(201, {}),
    });
    const user = userEvent.setup();
    render(
      <MemoryRouter>
        <CatalogPage />
      </MemoryRouter>,
    );

    expect(await screen.findByRole("link", { name: "Alpha" })).toBeInTheDocument();
    expect(screen.getByText(/No ratings yet/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Add to library" }));

    expect(
      calls.some((c) => c.method === "POST" && JSON.stringify(c.body) === '{"book_id":1}'),
    ).toBe(true);
  });

  it("shows an empty state when nothing matches", async () => {
    mockApi({
      "GET /api/books/categories/": () => json(200, { categories: [] }),
      "GET /api/books/?page=1": () => json(200, paged([])),
    });
    render(
      <MemoryRouter>
        <CatalogPage />
      </MemoryRouter>,
    );

    expect(await screen.findByText(/No books match your search/)).toBeInTheDocument();
  });

  it("sends the search text to the server", async () => {
    const calls = mockApi({
      "GET /api/books/categories/": () => json(200, { categories: [] }),
      "GET /api/books/?page=1": () => json(200, paged([])),
      "GET /api/books/?q=%25+%3Cb%3E&page=1": () => json(200, paged([])),
    });
    const user = userEvent.setup();
    render(
      <MemoryRouter>
        <CatalogPage />
      </MemoryRouter>,
    );

    await user.type(await screen.findByLabelText("Search title or author"), "% <b>");
    await user.click(screen.getByRole("button", { name: "Search" }));

    await screen.findByText(/No books match your search/);
    expect(calls.some((c) => c.url === "/api/books/?q=%25+%3Cb%3E&page=1")).toBe(true);
  });
});
