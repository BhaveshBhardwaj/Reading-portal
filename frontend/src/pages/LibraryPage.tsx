import { useState } from "react";
import { Link } from "react-router";

import { ApiError } from "../api/client";
import { listLibrary, removeFromLibrary, setStatus } from "../api/portal";
import type { LibraryStatus } from "../api/portal";
import { Cover, ErrorNote, Loaded, ProgressBar } from "../components/Common";
import { useResource } from "../hooks/useResource";

const load = (signal: AbortSignal) => listLibrary(signal);

export function LibraryPage() {
  const library = useResource(load);
  const [error, setError] = useState<ApiError | null>(null);

  async function run(action: () => Promise<unknown>) {
    setError(null);
    try {
      await action();
      library.reload();
    } catch (caught) {
      setError(caught instanceof ApiError ? caught : null);
    }
  }

  return (
    <section aria-labelledby="library-heading">
      <div className="page-head">
        <h1 id="library-heading">My library</h1>
      </div>
      {error !== null ? <ErrorNote error={error} /> : null}
      <Loaded resource={library}>
        {(items) =>
          items.length === 0 ? (
            <p>
              Your library is empty. <Link to="/books">Browse books</Link> and add some.
            </p>
          ) : (
            <ul className="cards">
              {items.map((item) => (
                <li key={item.book_id} className="card">
                  <Cover url={item.cover_url} title={item.title} author={item.author} />
                  <div>
                    <h2 className="card-title">
                      <Link to={`/books/${item.book_id}`}>{item.title}</Link>
                    </h2>
                    <p>{item.author}</p>
                    <ProgressBar
                      percent={item.percent}
                      page={item.last_page}
                      pages={item.page_count}
                    />
                    <label>
                      Status
                      <select
                        value={item.status}
                        onChange={(event) => {
                          const next = event.target.value as LibraryStatus;
                          void run(() => setStatus(item.book_id, next));
                        }}
                      >
                        <option value="PENDING">Pending</option>
                        <option value="READING">Reading</option>
                        <option value="COMPLETED">Completed</option>
                      </select>
                    </label>
                    <Link className="button" to={`/read/${item.book_id}`}>
                      {item.status === "PENDING" ? "Start reading" : "Resume"}
                    </Link>{" "}
                    <button
                      type="button"
                      onClick={() => {
                        if (
                          window.confirm(
                            `Remove "${item.title}" from your library? Your progress, bookmarks and rating for it will be deleted.`,
                          )
                        ) {
                          void run(() => removeFromLibrary(item.book_id));
                        }
                      }}
                    >
                      Remove
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          )
        }
      </Loaded>
    </section>
  );
}
