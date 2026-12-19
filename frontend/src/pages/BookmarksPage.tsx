import { useState } from "react";
import { Link } from "react-router";

import { ApiError } from "../api/client";
import { deleteBookmark, listBookmarks, updateBookmark } from "../api/portal";
import type { Bookmark } from "../api/portal";
import { ErrorNote, Loaded } from "../components/Common";
import { useResource } from "../hooks/useResource";

const load = (signal: AbortSignal) => listBookmarks(signal);

function BookmarkRow({ mark, onChanged }: { mark: Bookmark; onChanged: () => void }) {
  const [note, setNote] = useState(mark.note);
  const [error, setError] = useState<ApiError | null>(null);

  async function run(action: () => Promise<unknown>) {
    setError(null);
    try {
      await action();
      onChanged();
    } catch (caught) {
      setError(caught instanceof ApiError ? caught : null);
    }
  }

  return (
    <li className="card">
      <div>
        <h2 className="card-title">
          <Link to={`/read/${mark.book_id}?page=${mark.page}`}>
            {mark.book_title}, page {mark.page}
          </Link>
        </h2>
        <label>
          Note
          <input
            maxLength={500}
            value={note}
            onChange={(event) => {
              setNote(event.target.value);
            }}
          />
        </label>
        <button
          type="button"
          disabled={note === mark.note}
          onClick={() => void run(() => updateBookmark(mark.id, note))}
        >
          Save note
        </button>{" "}
        <button type="button" onClick={() => void run(() => deleteBookmark(mark.id))}>
          Delete
        </button>
        {error !== null ? <ErrorNote error={error} /> : null}
      </div>
    </li>
  );
}

export function BookmarksPage() {
  const marks = useResource(load);
  return (
    <section aria-labelledby="bookmarks-heading">
      <h1 id="bookmarks-heading">Bookmarks</h1>
      <Loaded resource={marks}>
        {(items) =>
          items.length === 0 ? (
            <p>No bookmarks yet. Use "Bookmark this page" while reading.</p>
          ) : (
            <ul className="cards">
              {items.map((mark) => (
                <BookmarkRow key={mark.id} mark={mark} onChanged={marks.reload} />
              ))}
            </ul>
          )
        }
      </Loaded>
    </section>
  );
}
