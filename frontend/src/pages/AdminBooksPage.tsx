import { useCallback, useState } from "react";
import type { FormEvent } from "react";
import { Link, useSearchParams } from "react-router";

import { ApiError } from "../api/client";
import { adminDeleteBook, adminListBooks } from "../api/portal";
import { Cover, ErrorNote, Loaded, Pager } from "../components/Common";
import { formatPrice } from "../components/Price";
import { useResource } from "../hooks/useResource";

export function AdminBooksPage() {
  const [params, setParams] = useSearchParams();
  const q = params.get("q") ?? "";
  const page = Number(params.get("page") ?? "1") || 1;
  const [text, setText] = useState(q);
  const [error, setError] = useState<ApiError | null>(null);
  const books = useResource(
    useCallback((signal) => adminListBooks({ q, page }, signal), [q, page]),
  );

  function search(event: FormEvent) {
    event.preventDefault();
    setParams(text.trim() === "" ? {} : { q: text.trim() });
  }

  async function remove(id: number, title: string) {
    if (
      !window.confirm(
        `Delete "${title}"? Its pages, readers' progress, bookmarks and ratings are deleted too. This cannot be undone.`,
      )
    ) {
      return;
    }
    setError(null);
    try {
      await adminDeleteBook(id);
      books.reload();
    } catch (caught) {
      setError(caught instanceof ApiError ? caught : null);
    }
  }

  return (
    <section aria-labelledby="books-heading">
      <h1 id="books-heading">Books</h1>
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
        <button type="submit">Search</button>
        <Link className="button" to="/admin/books/new">
          New book
        </Link>
      </form>
      {error !== null ? <ErrorNote error={error} /> : null}
      <Loaded resource={books}>
        {(result) =>
          result.results.length === 0 ? (
            <p>No books found.</p>
          ) : (
            <>
              <table>
                <thead>
                  <tr>
                    <th scope="col">Cover</th>
                    <th scope="col">Title</th>
                    <th scope="col">Author</th>
                    <th scope="col">Category</th>
                    <th scope="col">Price</th>
                    <th scope="col">Pages</th>
                    <th scope="col">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {result.results.map((b) => (
                    <tr key={b.id}>
                      <td>
                        <Cover url={b.cover_url} title={b.title} author={b.author} small />
                      </td>
                      <td>{b.title}</td>
                      <td>{b.author}</td>
                      <td>{b.category}</td>
                      <td>{formatPrice(b.price)}</td>
                      <td>{b.page_count}</td>
                      <td>
                        <Link to={`/admin/books/${b.id}`}>Edit</Link>{" "}
                        <button type="button" onClick={() => void remove(b.id, b.title)}>
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <Pager
                page={result.page}
                totalPages={result.total_pages}
                onChange={(n) => {
                  setParams({ ...(q ? { q } : {}), page: String(n) });
                }}
              />
            </>
          )
        }
      </Loaded>
    </section>
  );
}
