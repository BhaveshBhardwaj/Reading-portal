import { useState } from "react";
import type { MouseEvent } from "react";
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

const tilt = {
  onMouseMove(event: MouseEvent<HTMLElement>) {
    const box = event.currentTarget.getBoundingClientRect();
    const x = (event.clientX - box.left) / box.width - 0.5;
    const y = (event.clientY - box.top) / box.height - 0.5;
    const style = event.currentTarget.style;
    style.setProperty("--ry", `${(x * 18).toFixed(1)}deg`);
    style.setProperty("--rx", `${(-y * 18).toFixed(1)}deg`);
    style.setProperty("--gx", `${((x + 0.5) * 100).toFixed(0)}%`);
    style.setProperty("--gy", `${((y + 0.5) * 100).toFixed(0)}%`);
  },
  onMouseLeave(event: MouseEvent<HTMLElement>) {
    const style = event.currentTarget.style;
    style.setProperty("--ry", "0deg");
    style.setProperty("--rx", "0deg");
  },
};

/** A book cover that tilts toward the pointer and catches a little light. */
export function Cover({
  url,
  title,
  author,
  large = false,
  small = false,
}: {
  url: string;
  title: string;
  author?: string;
  large?: boolean;
  small?: boolean;
}) {
  const [broken, setBroken] = useState(false);
  const size = large ? "cover cover-lg" : small ? "cover cover-sm" : "cover";
  if (url === "" || broken) {
    return (
      <div
        className={size}
        role="img"
        aria-label={author === undefined ? `Cover of ${title}` : `Cover of ${title} by ${author}`}
        style={{ background: coverColour(title) }}
        {...tilt}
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
    <div className={`${size} cover-img`} {...tilt}>
      <img
        src={url}
        alt={`Cover of ${title}`}
        loading="lazy"
        onError={() => {
          setBroken(true);
        }}
      />
    </div>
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
      <div
        className="meter"
        role="progressbar"
        aria-label="Progress"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={percent}
      >
        <div className="meter-fill" style={{ width: `${percent}%` }} />
      </div>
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
