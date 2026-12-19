import { useCallback, useEffect, useState } from "react";

import { ApiError } from "../api/client";

export type Resource<T> = {
  data: T | null;
  error: ApiError | null;
  loading: boolean;
  reload: () => void;
};

type Outcome<T> = {
  load: unknown;
  tick: number;
  data: T | null;
  error: ApiError | null;
};

/** Loads data when the component appears and whenever `load` changes; the old request is dropped. */
export function useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> {
  const [outcome, setOutcome] = useState<Outcome<T> | null>(null);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    load(controller.signal)
      .then((data) => {
        setOutcome({ load, tick, data, error: null });
      })
      .catch((caught: unknown) => {
        if (controller.signal.aborted) {
          return;
        }
        const error =
          caught instanceof ApiError
            ? caught
            : new ApiError(0, "error", "Something went wrong. Try again.");
        setOutcome((previous) => ({ load, tick, data: previous?.data ?? null, error }));
      });
    return () => {
      controller.abort();
    };
  }, [load, tick]);

  const reload = useCallback(() => {
    setTick((n) => n + 1);
  }, []);
  const current = outcome !== null && outcome.load === load && outcome.tick === tick;
  return {
    // Keep showing the last data while a refresh is under way; hide it only on a hard error.
    data: outcome?.error ? null : (outcome?.data ?? null),
    error: current || outcome?.error ? (outcome?.error ?? null) : null,
    loading: !current,
    reload,
  };
}

/** A friendly message for any failure; "not found" gets a specific one. */
export function describeError(error: ApiError, notFound = "That item no longer exists."): string {
  return error.status === 404 ? notFound : error.message;
}
