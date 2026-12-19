import { useCallback, useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";

import { ApiError } from "../api/client";
import { addToLibrary, listBooks, listCategories } from "../api/portal";
import { Cover, ErrorNote, Loaded, Pager } from "../components/Common";
import { PriceTag } from "../components/Price";
import { useToast } from "../components/Toast";
import { useResource } from "../hooks/useResource";

export function CatalogPage() {
  const [params, setParams] = useSearchParams();
  const q = params.get("q") ?? "";
  const category = params.get("category") ?? "";
  const sort = params.get("sort") ?? "";
  const page = Number(params.get("page") ?? "1") || 1;
  const [text, setText] = useState(q);
  const [actionError, setActionError] = useState<ApiError | null>(null);
  const toast = useToast();

  const books = useResource(
    useCallback(
      (signal) => listBooks({ q, category, sort, page }, signal),
      [q, category, sort, page],
    ),
  );
  const categories = useResource(listCategories);

  function update(next: Record<string, string>) {
    setParams(
      (current) => {
        const merged = new URLSearchParams(current);
        for (const [key, value] of Object.entries(next)) {
          if (value === "") {
            merged.delete(key);
          } else {
            merged.set(key, value);
          }
        }
        return merged;
      },
      { replace: true },
    );
  }

  // Search as you type, after a short pause.
  useEffect(() => {
    const trimmed = text.trim();
    if (trimmed === q) {
      return;
    }
    const timer = window.setTimeout(() => {
      update({ q: trimmed, page: "" });
    }, 300);
    return () => {
      window.clearTimeout(timer);
    };
  }, [text]); // eslint-disable-line react-hooks/exhaustive-deps

  async function add(id: number, title: string) {
    setActionError(null);
    try {
      await addToLibrary(id);
      toast.show(`Added "${title}" to your library.`);
      books.reload();
    } catch (caught) {
      setActionError(caught instanceof ApiError ? caught : null);
    }
  }

  const chips = ["", ...(categories.data?.categories ?? [])];
  return (
    <section aria-labelledby="catalog-heading">
      <div className="page-head">
        <div>
          <h1 id="catalog-heading">Browse books</h1>
          <p>Search by title or author, or pick a category.</p>
        </div>
      </div>
      <form
        className="toolbar"
        role="search"
        onSubmit={(e) => {
          e.preventDefault();
          update({ q: text.trim(), page: "" });
        }}
      >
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
        <label className="sort-pick">
          Sort by
          <select
            value={sort}
            onChange={(event) => {
              update({ sort: event.target.value, page: "" });
            }}
          >
            <option value="">Title</option>
            <option value="rating">Highest rated</option>
            <option value="newest">Newest</option>
            <option value="shortest">Shortest</option>
            <option value="longest">Longest</option>
          </select>
        </label>
        <button type="submit">Search</button>
      </form>
      <div className="chips" role="group" aria-label="Category">
        {chips.map((name) => (
          <button
            key={name || "all"}
            type="button"
            className="chip"
            aria-pressed={category === name}
            onClick={() => {
              update({ category: name, page: "" });
            }}
          >
            {name === "" ? "All" : name}
          </button>
        ))}
      </div>
      {actionError !== null ? <ErrorNote error={actionError} /> : null}
      <Loaded resource={books}>
        {(result) =>
          result.results.length === 0 ? (
            <p className="empty">
              No books match your search. Try a different word or clear the category.
            </p>
          ) : (
            <>
              <p className="hint">
                {result.count} {result.count === 1 ? "book" : "books"}
              </p>
              <ul className="cards shelf">
                {result.results.map((book) => (
                  <li key={book.id} className="card">
                    <Link to={`/books/${book.id}`} tabIndex={-1} aria-hidden="true">
                      <Cover url={book.cover_url} title={book.title} author={book.author} />
                    </Link>
                    <div>
                      <h2 className="card-title">
                        <Link to={`/books/${book.id}`}>{book.title}</Link>
                      </h2>
                      <p className="meta">{book.author}</p>
                      <p className="meta">
                        {book.category}, {book.page_count}{" "}
                        {book.page_count === 1 ? "page" : "pages"}
                      </p>
                      <p className="meta">
                        <PriceTag price={book.price} owned={book.can_read} />
                      </p>
                      <p className="meta stars">
                        {book.rating_avg === null
                          ? "No ratings yet"
                          : `★ ${book.rating_avg.toFixed(1)} (${book.rating_count})`}
                      </p>
                      {book.in_library ? (
                        <span className="tag">In your library</span>
                      ) : (
                        <button type="button" onClick={() => void add(book.id, book.title)}>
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
