import { useCallback, useState } from "react";
import type { FormEvent } from "react";
import { Link, useSearchParams } from "react-router";

import { addToLibrary, listBooks, listCategories } from "../api/portal";
import { Cover, ErrorNote, Loaded, Pager } from "../components/Common";
import { ApiError } from "../api/client";
import { useResource } from "../hooks/useResource";

export function CatalogPage() {
  const [params, setParams] = useSearchParams();
  const q = params.get("q") ?? "";
  const category = params.get("category") ?? "";
  const page = Number(params.get("page") ?? "1") || 1;
  const [text, setText] = useState(q);
  const [actionError, setActionError] = useState<ApiError | null>(null);

  const books = useResource(
    useCallback((signal) => listBooks({ q, category, page }, signal), [q, category, page]),
  );
  const categories = useResource(listCategories);

  function update(next: Record<string, string>) {
    const merged = new URLSearchParams(params);
    for (const [key, value] of Object.entries(next)) {
      if (value === "") {
        merged.delete(key);
      } else {
        merged.set(key, value);
      }
    }
    setParams(merged);
  }

  function search(event: FormEvent) {
    event.preventDefault();
    update({ q: text.trim(), page: "" });
  }

  async function add(id: number) {
    setActionError(null);
    try {
      await addToLibrary(id);
      books.reload();
    } catch (caught) {
      setActionError(caught instanceof ApiError ? caught : null);
    }
  }

  return (
    <section aria-labelledby="catalog-heading">
      <h1 id="catalog-heading">Browse books</h1>
      <form className="toolbar" role="search" onSubmit={search}>
        <label>
          Search title or author
          <input
            type="search"
            maxLength={100}
            value={text}
            onChange={(event) => {
              setText(event.target.value);
            }}
          />
        </label>
        <label>
          Category
          <select
            value={category}
            onChange={(event) => {
              update({ category: event.target.value, page: "" });
            }}
          >
            <option value="">All categories</option>
            {(categories.data?.categories ?? []).map((name) => (
              <option key={name} value={name}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <button type="submit">Search</button>
      </form>
      {actionError !== null ? <ErrorNote error={actionError} /> : null}
      <Loaded resource={books}>
        {(result) =>
          result.results.length === 0 ? (
            <p>No books match your search.</p>
          ) : (
            <>
              <ul className="cards">
                {result.results.map((book) => (
                  <li key={book.id} className="card">
                    <Cover url={book.cover_url} title={book.title} />
                    <div>
                      <h2 className="card-title">
                        <Link to={`/books/${book.id}`}>{book.title}</Link>
                      </h2>
                      <p>
                        {book.author} · {book.category} · {book.page_count} pages
                      </p>
                      <p>
                        {book.rating_avg === null
                          ? "No ratings yet"
                          : `★ ${book.rating_avg.toFixed(1)} (${book.rating_count})`}
                      </p>
                      {book.in_library ? (
                        <span className="tag">In your library</span>
                      ) : (
                        <button type="button" onClick={() => void add(book.id)}>
                          Add to library
                        </button>
                      )}
                    </div>
                  </li>
                ))}
              </ul>
              <Pager
                page={result.page}
                totalPages={result.total_pages}
                onChange={(n) => {
                  update({ page: String(n) });
                }}
              />
            </>
          )
        }
      </Loaded>
    </section>
  );
}
