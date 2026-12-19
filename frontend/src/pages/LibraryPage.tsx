import { useState } from "react";
import { Link } from "react-router";

import { ApiError } from "../api/client";
import { listLibrary, removeFromLibrary, setStatus } from "../api/portal";
import type { LibraryItem, LibraryStatus } from "../api/portal";
import { Cover, ErrorNote, Loaded, ProgressBar } from "../components/Common";
import { useToast } from "../components/Toast";
import { useResource } from "../hooks/useResource";

const load = (signal: AbortSignal) => listLibrary(signal);
type Filter = "ALL" | LibraryStatus;
const TABS: [Filter, string][] = [
  ["ALL", "All"],
  ["READING", "Reading"],
  ["PENDING", "Pending"],
  ["COMPLETED", "Completed"],
];

function Shelf({ items, onChanged }: { items: LibraryItem[]; onChanged: () => void }) {
  const [filter, setFilter] = useState<Filter>("ALL");
  const [error, setError] = useState<ApiError | null>(null);
  const toast = useToast();
  const count = (f: Filter) =>
    f === "ALL" ? items.length : items.filter((i) => i.status === f).length;
  const shown = filter === "ALL" ? items : items.filter((i) => i.status === filter);

  async function run(action: () => Promise<unknown>, done: string) {
    setError(null);
    try {
      await action();
      toast.show(done);
      onChanged();
    } catch (caught) {
      setError(caught instanceof ApiError ? caught : null);
    }
  }

  return (
    <>
      <div className="chips" role="group" aria-label="Filter by status">
        {TABS.map(([value, label]) => (
          <button
            key={value}
            type="button"
            className="chip"
            aria-pressed={filter === value}
            onClick={() => {
              setFilter(value);
            }}
          >
            {label} <span className="chip-count">{count(value)}</span>
          </button>
        ))}
      </div>
      {error !== null ? <ErrorNote error={error} /> : null}
      {shown.length === 0 ? (
        <p className="empty">No books with this status.</p>
      ) : (
        <ul className="cards">
          {shown.map((item) => (
            <li key={item.book_id} className="card">
              <Cover url={item.cover_url} title={item.title} author={item.author} />
              <div>
                <h2 className="card-title">
                  <Link to={`/books/${item.book_id}`}>{item.title}</Link>
                </h2>
                <p>{item.author}</p>
                <ProgressBar percent={item.percent} page={item.last_page} pages={item.page_count} />
                <label>
                  Status
                  <select
                    value={item.status}
                    onChange={(event) => {
                      const next = event.target.value as LibraryStatus;
                      void run(() => setStatus(item.book_id, next), "Status updated.");
                    }}
                  >
                    <option value="PENDING">Pending</option>
                    <option value="READING">Reading</option>
                    <option value="COMPLETED">Completed</option>
                  </select>
                </label>
                <div className="actions">
                  <Link className="button" to={`/read/${item.book_id}`}>
                    {item.status === "PENDING" ? "Start reading" : "Resume"}
                  </Link>
                  <button
                    type="button"
                    onClick={() => {
                      if (
                        window.confirm(
                          `Remove "${item.title}" from your library? Your progress, bookmarks and rating for it will be deleted.`,
                        )
                      ) {
                        void run(
                          () => removeFromLibrary(item.book_id),
                          "Removed from your library.",
                        );
                      }
                    }}
                  >
                    Remove
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}

export function LibraryPage() {
  const library = useResource(load);
  return (
    <section aria-labelledby="library-heading">
      <div className="page-head">
        <div>
          <h1 id="library-heading">My library</h1>
          <p>Everything you have added, with where you are in each book.</p>
        </div>
      </div>
      <Loaded resource={library}>
        {(items) =>
          items.length === 0 ? (
            <p className="empty">
              Your library is empty. <Link to="/books">Browse books</Link> and add some.
            </p>
          ) : (
            <Shelf items={items} onChanged={library.reload} />
          )
        }
      </Loaded>
    </section>
  );
}
