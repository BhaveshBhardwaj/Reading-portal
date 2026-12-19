import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router";

import { ApiError } from "../api/client";
import {
  addBookmark,
  deleteBookmark,
  getPage,
  listBookmarks,
  openBook,
  saveProgress,
} from "../api/portal";
import type { Bookmark, OpenBook, ReaderPage } from "../api/portal";
import { ErrorNote, Loaded } from "../components/Common";
import { Confetti } from "../components/Confetti";
import { useToast } from "../components/Toast";
import { useResource } from "../hooks/useResource";

type SaveState = "idle" | "saving" | "saved" | "error";

/** The book is opened once (that is what adds it to the library and returns the saved page). */
export function ReadPage() {
  const id = Number(useParams().id);
  const open = useResource(useCallback(() => openBook(id), [id]));
  if (open.error?.code === "purchase_required") {
    return (
      <section aria-labelledby="locked-heading">
        <h1 id="locked-heading">This book needs to be bought</h1>
        <p>It is a paid book. Buy it from its page and you can start reading straight away.</p>
        <p>
          <Link className="button" to={`/books/${id}`}>
            Go to the book page
          </Link>
        </p>
      </section>
    );
  }
  return (
    <Loaded resource={open} notFound="This book is no longer available.">
      {(book) => <Reader key={id} book={book} />}
    </Loaded>
  );
}

function Reader({ book }: { book: OpenBook }) {
  const [params] = useSearchParams();
  const wanted = Number(params.get("page"));
  const start =
    Number.isInteger(wanted) && wanted >= 1 && wanted <= book.page_count ? wanted : book.last_page;
  const [pageNo, setPageNo] = useState(start);
  const [content, setContent] = useState<ReaderPage | null>(null);
  const [loadError, setLoadError] = useState<ApiError | null>(null);
  const [save, setSave] = useState<SaveState>("idle");
  const [marks, setMarks] = useState<Bookmark[]>([]);
  const [markError, setMarkError] = useState<ApiError | null>(null);
  const [jump, setJump] = useState("");
  const [focus, setFocus] = useState(false);
  const [sans, setSans] = useState(false);
  const [direction, setDirection] = useState<"next" | "prev">("next");
  const toast = useToast();
  const [tone, setTone] = useState<"paper" | "sepia" | "dark">("paper");
  const [celebrate, setCelebrate] = useState(false);
  const celebrated = useRef(book.status === "COMPLETED");
  const [fontRem, setFontRem] = useState(1.15);

  // Page turns are saved one at a time and only the newest page is sent after a burst of
  // clicks, so a slow reply can never overwrite a later page (AC-030).
  const queued = useRef<number | null>(null);
  const running = useRef(false);
  const flush = useCallback(async () => {
    if (running.current) {
      return;
    }
    running.current = true;
    try {
      while (queued.current !== null) {
        const next = queued.current;
        queued.current = null;
        setSave("saving");
        try {
          const saved = await saveProgress(book.book_id, next);
          if (saved.status === "COMPLETED" && !celebrated.current) {
            celebrated.current = true;
            setCelebrate(true);
            toast.show(`You finished ${book.title}!`);
            window.setTimeout(() => {
              setCelebrate(false);
            }, 3500);
          }
          setSave(queued.current === null ? "saved" : "saving");
        } catch (caught) {
          queued.current = null;
          setSave("error");
          if (caught instanceof ApiError && caught.status === 404) {
            setLoadError(caught);
          }
        }
      }
    } finally {
      running.current = false;
    }
  }, [book.book_id, book.title, toast]);

  const goTo = useCallback(
    (next: number) => {
      if (next < 1 || next > book.page_count) {
        return;
      }
      setDirection(next >= pageNo ? "next" : "prev");
      setPageNo(next);
      queued.current = next;
      void flush();
    },
    [book.page_count, flush, pageNo],
  );

  // A chapter link opens the book on a specific page: save that as the new place once.
  useEffect(() => {
    if (start !== book.last_page) {
      queued.current = start;
      void flush();
    }
  }, [start, book.last_page, flush]);

  useEffect(() => {
    const controller = new AbortController();
    getPage(book.book_id, pageNo, controller.signal)
      .then((result) => {
        setContent(result);
        setLoadError(null);
      })
      .catch((caught: unknown) => {
        if (!controller.signal.aborted) {
          setLoadError(
            caught instanceof ApiError
              ? caught
              : new ApiError(0, "error", "Could not load the page."),
          );
        }
      });
    return () => {
      controller.abort();
    };
  }, [book.book_id, pageNo]);

  useEffect(() => {
    void listBookmarks(undefined, book.book_id)
      .then(setMarks)
      .catch(() => undefined);
  }, [book.book_id]);

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      const target = event.target;
      if (
        target instanceof HTMLElement &&
        ["INPUT", "TEXTAREA", "SELECT"].includes(target.tagName)
      ) {
        return;
      }
      if (event.key === "ArrowRight") {
        goTo(pageNo + 1);
      } else if (event.key === "ArrowLeft") {
        goTo(pageNo - 1);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("keydown", onKey);
    };
  }, [goTo, pageNo]);

  const current = marks.find((m) => m.page === pageNo);
  async function toggleBookmark() {
    setMarkError(null);
    try {
      if (current !== undefined) {
        await deleteBookmark(current.id);
        setMarks(marks.filter((m) => m.id !== current.id));
        toast.show("Bookmark removed.");
      } else {
        const created = await addBookmark(book.book_id, pageNo, "");
        setMarks([...marks, created]);
        toast.show(`Bookmarked page ${pageNo}.`);
      }
    } catch (caught) {
      setMarkError(caught instanceof ApiError ? caught : null);
    }
  }

  function submitJump(event: React.FormEvent) {
    event.preventDefault();
    const n = Number(jump);
    if (Number.isInteger(n) && n >= 1 && n <= book.page_count) {
      goTo(n);
      setJump("");
    }
  }

  useEffect(() => {
    document.body.classList.toggle("focus-mode", focus);
    return () => {
      document.body.classList.remove("focus-mode");
    };
  }, [focus]);

  const saveText: Record<SaveState, string> = {
    idle: "",
    saving: "Saving your place…",
    saved: "Your place is saved.",
    error: "Could not save your place. Check your connection.",
  };
  const percent = Math.floor((pageNo * 100) / book.page_count);
  const minutesLeft = Math.max(0, Math.round(((book.page_count - pageNo) * 2300) / 1000));

  return (
    <article aria-labelledby="read-heading" className="reader">
      {celebrate ? <Confetti /> : null}
      <div className="reader-top">
        <div>
          <h1 id="read-heading">{book.title}</h1>
          <p>{book.author}</p>
        </div>
        <button
          type="button"
          aria-pressed={focus}
          onClick={() => {
            setFocus(!focus);
          }}
        >
          {focus ? "Exit focus mode" : "Focus mode"}
        </button>
      </div>
      <div className="reader-tools">
        <div className="size-controls">
          <span>Text</span>
          <button
            type="button"
            aria-label="Smaller text"
            onClick={() => {
              setFontRem((s) => Math.max(0.9, s - 0.1));
            }}
          >
            A−
          </button>
          <button
            type="button"
            aria-label="Larger text"
            onClick={() => {
              setFontRem((s) => Math.min(2, s + 0.1));
            }}
          >
            A+
          </button>
          <button
            type="button"
            onClick={() => {
              setTone(tone === "paper" ? "sepia" : tone === "sepia" ? "dark" : "paper");
            }}
          >
            Page: {tone}
          </button>
          <button
            type="button"
            aria-pressed={sans}
            onClick={() => {
              setSans(!sans);
            }}
          >
            {sans ? "Serif" : "Sans"}
          </button>
        </div>
        {book.chapters.length > 0 ? (
          <label className="chapter-pick">
            <span className="visually-hidden">Chapter</span>
            <select
              aria-label="Chapter"
              value=""
              onChange={(event) => {
                if (event.target.value !== "") {
                  goTo(Number(event.target.value));
                }
              }}
            >
              <option value="">Go to a chapter…</option>
              {book.chapters.map((c) => (
                <option key={c.page} value={c.page}>
                  {c.title} (page {c.page})
                </option>
              ))}
            </select>
          </label>
        ) : null}
      </div>
      {loadError !== null ? (
        <ErrorNote error={loadError} notFound="This book is no longer available." />
      ) : content === null ? (
        <div className="skeletons" role="status" aria-label="Loading">
          <div className="skeleton tall" />
        </div>
      ) : (
        <div
          key={pageNo}
          className={`page-text turn-${direction} tone-${tone}${sans ? " sans" : ""}`}
          lang="en"
          style={{ fontSize: `${fontRem}rem` }}
        >
          {current !== undefined ? <span className="ribbon" aria-label="Bookmarked" /> : null}
          {content.chapter_title !== "" ? <h2>{content.chapter_title}</h2> : null}
          {content.text}
        </div>
      )}
      <div className="scrub">
        <input
          type="range"
          aria-label="Position in the book"
          min={1}
          max={book.page_count}
          value={pageNo}
          onChange={(event) => {
            goTo(Number(event.target.value));
          }}
        />
        <span>
          {percent}% · about {minutesLeft} min left
        </span>
      </div>
      <nav className="reader-nav" aria-label="Page navigation">
        <button
          type="button"
          disabled={pageNo <= 1}
          onClick={() => {
            goTo(pageNo - 1);
          }}
        >
          Previous
        </button>
        <span aria-live="polite">
          Page {pageNo} of {book.page_count}
        </span>
        <button
          type="button"
          disabled={pageNo >= book.page_count}
          onClick={() => {
            goTo(pageNo + 1);
          }}
        >
          Next
        </button>
      </nav>
      <form className="toolbar" onSubmit={submitJump}>
        <label>
          Go to page
          <input
            type="number"
            min={1}
            max={book.page_count}
            value={jump}
            onChange={(event) => {
              setJump(event.target.value);
            }}
          />
        </label>
        <button type="submit">Go</button>
        <button
          type="button"
          aria-pressed={current !== undefined}
          onClick={() => void toggleBookmark()}
        >
          {current !== undefined ? "Remove bookmark" : "Bookmark this page"}
        </button>
      </form>
      <p className="hint">Tip: the left and right arrow keys turn the page.</p>
      {markError !== null ? <ErrorNote error={markError} /> : null}
      <p
        role={save === "error" ? "alert" : "status"}
        className={save === "error" ? "form-error" : "hint"}
      >
        {saveText[save]}
        {save === "error" ? (
          <>
            {" "}
            <button
              type="button"
              onClick={() => {
                goTo(pageNo);
              }}
            >
              Retry
            </button>
          </>
        ) : null}
      </p>
    </article>
  );
}
