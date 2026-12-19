import { Component } from "react";
import type { ErrorInfo, ReactNode } from "react";

type State = { failed: boolean };

/** If a page crashes while drawing, show a plain message instead of a blank screen. */
export class ErrorBoundary extends Component<{ children: ReactNode }, State> {
  state: State = { failed: false };

  static getDerivedStateFromError(): State {
    return { failed: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    // eslint-disable-next-line no-console
    console.error("Page crashed", error, info.componentStack);
  }

  render(): ReactNode {
    if (!this.state.failed) {
      return this.props.children;
    }
    return (
      <main>
        <h1>Something went wrong</h1>
        <p>This page could not be shown. Your reading progress is safe.</p>
        <p>
          <button
            type="button"
            onClick={() => {
              window.location.assign("/");
            }}
          >
            Back to the home page
          </button>
        </p>
      </main>
    );
  }
}
