import { useState } from "react";
import type { FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router";

import { homePathFor } from "../api/auth";
import { ApiError } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import { AuthShell } from "../components/AuthShell";
import { FormField } from "../components/FormField";

function noticeFrom(state: unknown): string | null {
  if (typeof state === "object" && state !== null && "notice" in state) {
    return typeof state.notice === "string" ? state.notice : null;
  }
  return null;
}

export function LoginPage() {
  const { signIn } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);
  const notice = noticeFrom(location.state);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setPending(true);
    try {
      const user = await signIn(email, password);
      void navigate(homePathFor(user.role), { replace: true });
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : "Something went wrong. Try again.");
      setPending(false);
    }
  }

  return (
    <AuthShell>
      <section aria-labelledby="login-heading">
        <h1 id="login-heading">Log in</h1>
        {notice !== null ? <p role="status">{notice}</p> : null}
        <form onSubmit={(event) => void handleSubmit(event)}>
          <FormField
            label="Email"
            type="email"
            autoComplete="email"
            required
            maxLength={254}
            value={email}
            onChange={(event) => {
              setEmail(event.target.value);
            }}
          />
          <FormField
            label="Password"
            type="password"
            autoComplete="current-password"
            required
            maxLength={128}
            value={password}
            onChange={(event) => {
              setPassword(event.target.value);
            }}
          />
          {error !== null ? (
            <p role="alert" className="form-error">
              {error}
            </p>
          ) : null}
          <button type="submit" disabled={pending}>
            {pending ? "Logging in…" : "Log in"}
          </button>
        </form>
        <p>
          New here? <Link to="/signup">Create an account</Link>
        </p>
      </section>
    </AuthShell>
  );
}
