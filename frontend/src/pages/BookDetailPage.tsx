import { useCallback, useState } from "react";
import { Link, useParams } from "react-router";

import {
  addToLibrary,
  getBook,
  purchaseBook,
  rateBook,
  removeFromLibrary,
  setStatus,
} from "../api/portal";
import type { LibraryStatus } from "../api/portal";
import { ApiError } from "../api/client";
import { Cover, ErrorNote, Loaded, ProgressBar } from "../components/Common";
import { formatPrice, PriceTag } from "../components/Price";
import { useToast } from "../components/Toast";
import { useResource } from "../hooks/useResource";

const STATUS_LABEL: Record<LibraryStatus, string> = {
  PENDING: "Pending",
  READING: "Reading",
  COMPLETED: "Completed",
};

function minutes(pages: number): string {
  const total = Math.max(1, Math.round((pages * 2300) / 1000));
  return total < 60 ? `${total} min` : `${Math.floor(total / 60)} h ${total % 60} min`;
}

export function BookDetailPage() {
  const id = Number(useParams().id);
  const toast = useToast();
  const book = useResource(useCallback((signal) => getBook(id, signal), [id]));
  const [error, setError] = useState<ApiError | null>(null);
  const [hover, setHover] = useState(0);

  async function run(action: () => Promise<unknown>, done: string) {
    setError(null);
    try {
      await action();
      toast.show(done);
      book.reload();
    } catch (caught) {
      setError(caught instanceof ApiError ? caught : null);
    }
  }

  return (
    <Loaded resource={book} notFound="This book is no longer available.">
      {(b) => (
        <article aria-labelledby="book-heading">
          <div className="detail-hero">
            <Cover url={b.cover_url} title={b.title} author={b.author} large />
            <div>
              <p className="eyebrow">{b.category}</p>
              <h1 id="book-heading">{b.title}</h1>
              <p className="byline">by {b.author}</p>
              <p className="detail-price">
                <PriceTag price={b.price} owned={b.can_read} />
              </p>
              <p className="stars">
                {b.rating_avg === null
                  ? "No ratings yet"
                  : `★ ${b.rating_avg.toFixed(1)} from ${b.rating_count} rating${b.rating_count === 1 ? "" : "s"}`}
              </p>
              {b.description !== "" ? <p className="blurb">{b.description}</p> : null}
              <ul className="facts">
                <li>
                  <strong>{b.page_count}</strong> pages
                </li>
                <li>
                  <strong>{minutes(b.page_count)}</strong> to read
                </li>
                <li>
                  <strong>{b.chapters.length}</strong>{" "}
                  {b.chapters.length === 1 ? "chapter" : "chapters"}
                </li>
              </ul>
              {error !== null ? (
                <ErrorNote error={error} notFound="This book is no longer available." />
              ) : null}
              <div className="actions">
                {b.can_read ? null : (
                  <button
                    type="button"
                    className="buy"
                    onClick={() => {
                      if (
                        window.confirm(
                          `Buy "${b.title}" for ${formatPrice(b.price)}? This is a demo checkout: no payment is taken.`,
                        )
                      ) {
                        void run(() => purchaseBook(b.id), "Purchased. Enjoy the book!");
                      }
                    }}
                  >
                    Buy for {formatPrice(b.price)}
                  </button>
                )}
                {b.can_read ? (
                  <Link className="button" to={`/read/${b.id}`}>
                    {b.my_library === null || b.my_library.status === "PENDING"
                      ? "Start reading"
                      : `Resume on page ${b.my_library.last_page}`}
                  </Link>
                ) : null}
                {b.my_library === null ? (
                  <button
                    type="button"
                    onClick={() => void run(() => addToLibrary(b.id), "Added to your library.")}
                  >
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
                        void run(() => removeFromLibrary(b.id), "Removed from your library.");
                      }
                    }}
                  >
                    Remove from library
                  </button>
                )}
              </div>
            </div>
          </div>
          {b.my_library !== null ? (
            <div className="panel">
              <h2>Your progress</h2>
              <ProgressBar
                percent={b.my_library.percent}
                page={b.my_library.last_page}
                pages={b.page_count}
              />
              <div className="toolbar">
                <label>
                  Status
                  <select
                    value={b.my_library.status}
                    onChange={(event) => {
                      const next = event.target.value as LibraryStatus;
                      void run(
                        () => setStatus(b.id, next),
                        `Marked as ${STATUS_LABEL[next].toLowerCase()}.`,
                      );
                    }}
                  >
                    {(Object.keys(STATUS_LABEL) as LibraryStatus[]).map((s) => (
                      <option key={s} value={s}>
                        {STATUS_LABEL[s]}
                      </option>
                    ))}
                  </select>
                </label>
                <fieldset
                  className="rating"
                  onMouseLeave={() => {
                    setHover(0);
                  }}
                >
                  <legend>Your rating</legend>
                  {[1, 2, 3, 4, 5].map((value) => (
                    <button
                      key={value}
                      type="button"
                      aria-pressed={b.my_rating === value}
                      aria-label={`${value} star${value === 1 ? "" : "s"}`}
                      onMouseEnter={() => {
                        setHover(value);
                      }}
                      onClick={() => void run(() => rateBook(b.id, value), `Rated ${value} of 5.`)}
                    >
                      {value <= (hover || b.my_rating || 0) ? "★" : "☆"}
                    </button>
                  ))}
                </fieldset>
              </div>
            </div>
          ) : (
            <p className="empty">
              Add this book to your library to track progress, bookmark pages and rate it.
            </p>
          )}
          {b.chapters.length > 0 ? (
            <>
              <h2>Chapters</h2>
              <ol className="chapters">
                {b.chapters.map((c, i) => (
                  <li key={c.page}>
                    <Link to={`/read/${b.id}?page=${c.page}`}>
                      <span className="chapter-no">{i + 1}</span>
                      <span className="chapter-name">{c.title}</span>
                      <span className="chapter-page">page {c.page}</span>
                    </Link>
                  </li>
                ))}
              </ol>
            </>
          ) : null}
        </article>
      )}
    </Loaded>
  );
}
