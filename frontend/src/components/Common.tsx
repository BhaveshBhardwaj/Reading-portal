import { useState } from "react";
import type { ReactNode } from "react";
import { Link } from "react-router";

import type { ApiError } from "../api/client";
import { describeError } from "../hooks/useResource";
import type { Resource } from "../hooks/useResource";

export function Cover({ url, title }: { url: string; title: string }) {
  const [broken, setBroken] = useState(false);
  if (url === "" || broken) {
    return (
      <div className="cover cover-placeholder" role="img" aria-label={`No cover for ${title}`}>
        {title.slice(0, 1).toUpperCase()}
      </div>
    );
  }
  return (
    <img
      className="cover"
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
  return <p role="status">Loading…</p>;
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
