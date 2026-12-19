import { useCallback, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import { addToLibrary, getBook, rateBook, removeFromLibrary, setStatus } from "../api/portal";
import type { LibraryStatus } from "../api/portal";
import { ApiError } from "../api/client";
import { Cover, ErrorNote, Loaded, ProgressBar } from "../components/Common";
import { useResource } from "../hooks/useResource";

const STATUS_LABEL: Record<LibraryStatus, string> = {
  PENDING: "Pending",
  READING: "Reading",
  COMPLETED: "Completed",
};

export function BookDetailPage() {
  const id = Number(useParams().id);
  const navigate = useNavigate();
  const book = useResource(useCallback((signal) => getBook(id, signal), [id]));
  const [error, setError] = useState<ApiError | null>(null);

  async function run(action: () => Promise<unknown>) {
    setError(null);
    try {
      await action();
      book.reload();
    } catch (caught) {
      setError(caught instanceof ApiError ? caught : null);
    }
  }

  return (
    <Loaded resource={book} notFound="This book is no longer available.">
      {(b) => (
        <article aria-labelledby="book-heading">
          <div className="card">
            <Cover url={b.cover_url} title={b.title} author={b.author} large />
            <div>
              <h1 id="book-heading">{b.title}</h1>
              <p>
                {b.author} · {b.category} · {b.page_count} pages
              </p>
              <p>
                {b.rating_avg === null
                  ? "No ratings yet"
                  : `★ ${b.rating_avg.toFixed(1)} from ${b.rating_count} rating${b.rating_count === 1 ? "" : "s"}`}
              </p>
            </div>
          </div>
          {error !== null ? (
            <ErrorNote error={error} notFound="This book is no longer available." />
          ) : null}
          <div className="actions">
            <Link className="button" to={`/read/${b.id}`}>
              {b.my_library === null || b.my_library.status === "PENDING"
                ? "Start reading"
                : "Resume"}
            </Link>
            {b.my_library === null ? (
              <button type="button" onClick={() => void run(() => addToLibrary(b.id))}>
                Add to library
              </button>
            ) : (
              <button
                type="button"
                onClick={() => {
                  if (
                    window.confirm(
                      "Remove this book from your library? Your progress, bookmarks and rating for it will be deleted.",
                    )
                  ) {
                    void run(() => removeFromLibrary(b.id));
                  }
                }}
              >
                Remove from library
              </button>
            )}
          </div>
          {b.my_library !== null ? (
            <>
              <ProgressBar
                percent={b.my_library.percent}
                page={b.my_library.last_page}
                pages={b.page_count}
              />
              <label>
                Status
                <select
                  value={b.my_library.status}
                  onChange={(event) => {
                    const next = event.target.value as LibraryStatus;
                    void run(() => setStatus(b.id, next));
                  }}
                >
                  {(Object.keys(STATUS_LABEL) as LibraryStatus[]).map((s) => (
                    <option key={s} value={s}>
                      {STATUS_LABEL[s]}
                    </option>
                  ))}
                </select>
              </label>
              <fieldset className="rating">
                <legend>Your rating</legend>
                {[1, 2, 3, 4, 5].map((value) => (
                  <button
                    key={value}
                    type="button"
                    aria-pressed={b.my_rating === value}
                    aria-label={`${value} star${value === 1 ? "" : "s"}`}
                    onClick={() => void run(() => rateBook(b.id, value))}
                  >
                    {b.my_rating !== null && value <= b.my_rating ? "★" : "☆"}
                  </button>
                ))}
              </fieldset>
            </>
          ) : (
            <p>Add this book to your library to track progress, bookmark pages and rate it.</p>
          )}
          {b.chapters.length > 0 ? (
            <>
              <h2>Chapters</h2>
              <ol>
                {b.chapters.map((c) => (
                  <li key={c.page}>
                    <Link to={`/read/${b.id}?page=${c.page}`}>{c.title}</Link> (page {c.page})
                  </li>
                ))}
              </ol>
            </>
          ) : null}
          <p>
            <button type="button" onClick={() => void navigate(-1)}>
              Back
            </button>
          </p>
        </article>
      )}
    </Loaded>
  );
}
