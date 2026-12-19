import { useState } from "react";
import type { ReactNode } from "react";
import { Link } from "react-router";

import type { ApiError } from "../api/client";
import { describeError } from "../hooks/useResource";
import type { Resource } from "../hooks/useResource";

/** A stable, muted colour per title, so books without a cover image still look published. */
function coverColour(title: string): string {
  let hash = 0;
  for (const char of title) {
    hash = (hash * 31 + (char.codePointAt(0) ?? 0)) % 360;
  }
  return `hsl(${hash} 38% 27%)`;
}

export function Cover({
  url,
  title,
  author,
  large = false,
}: {
  url: string;
  title: string;
  author?: string;
  large?: boolean;
}) {
  const [broken, setBroken] = useState(false);
  const size = large ? "cover cover-lg" : "cover";
  if (url === "" || broken) {
    return (
      <div
        className={size}
        role="img"
        aria-label={author === undefined ? `Cover of ${title}` : `Cover of ${title} by ${author}`}
        style={{ background: coverColour(title) }}
      >
        <span>
          <span className="cover-rule" />
          <span className="cover-title">{title}</span>
        </span>
        {author === undefined ? null : <span className="cover-author">{author}</span>}
      </div>
    );
  }
  return (
    <img
      className={size}
      src={url}
      alt={`Cover of ${title}`}
      loading="lazy"
      onError={() => {
        setBroken(true);
      }}
    />
  );
}

export function ErrorNote({ error, notFound }: { error: ApiError; notFound?: string }) {
  return (
    <p role="alert" className="form-error">
      {describeError(error, notFound)}
    </p>
  );
}

/** Shows loading, error (with retry) or the content once loaded. */
export function Loaded<T>({
  resource,
  notFound,
  children,
}: {
  resource: Resource<T>;
  notFound?: string;
  children: (data: T) => ReactNode;
}) {
  if (resource.data !== null) {
    return <>{children(resource.data)}</>;
  }
  if (resource.error !== null) {
    return (
      <div>
        <ErrorNote error={resource.error} notFound={notFound} />
        {resource.error.status === 404 ? null : (
          <button type="button" onClick={resource.reload}>
            Try again
          </button>
        )}
      </div>
    );
  }
  return (
    <div className="skeletons" role="status" aria-label="Loading">
      <span className="visually-hidden">Loading…</span>
      <div className="skeleton" />
      <div className="skeleton" />
      <div className="skeleton short" />
    </div>
  );
}

export function ProgressBar({
  percent,
  page,
  pages,
}: {
  percent: number;
  page: number;
  pages: number;
}) {
  return (
    <div className="progress">
      <progress max={100} value={percent} aria-label="Progress">
        {percent}%
      </progress>
      <span>
        Page {page} of {pages} · {percent}%
      </span>
    </div>
  );
}

export function Pager({
  page,
  totalPages,
  onChange,
}: {
  page: number;
  totalPages: number;
  onChange: (page: number) => void;
}) {
  if (totalPages <= 1) {
    return null;
  }
  return (
    <nav className="pager" aria-label="Pages of results">
      <button
        type="button"
        disabled={page <= 1}
        onClick={() => {
          onChange(page - 1);
        }}
      >
        Previous
      </button>
      <span>
        Page {page} of {totalPages}
      </span>
      <button
        type="button"
        disabled={page >= totalPages}
        onClick={() => {
          onChange(page + 1);
        }}
      >
        Next
      </button>
    </nav>
  );
}

export function BookLink({ id, children }: { id: number; children: ReactNode }) {
  return <Link to={`/books/${id}`}>{children}</Link>;
}
