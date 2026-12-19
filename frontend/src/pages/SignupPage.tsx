import { useState } from "react";
import type { FormEvent } from "react";
import { Link, useNavigate } from "react-router";

import { ApiError } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import { AuthShell } from "../components/AuthShell";
import { FormField } from "../components/FormField";

type FieldErrors = Readonly<Record<string, readonly string[]>>;

export function SignupPage() {
  const { signUp } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFieldErrors({});
    setFormError(null);
    setPending(true);
    try {
      await signUp({ name, email, password });
      void navigate("/login", {
        replace: true,
        state: { notice: "Account created. Log in to start reading." },
      });
    } catch (caught) {
      if (caught instanceof ApiError && Object.keys(caught.fields).length > 0) {
        setFieldErrors(caught.fields);
      } else {
        setFormError(caught instanceof ApiError ? caught.message : "Something went wrong.");
      }
      setPending(false);
    }
  }

  return (
    <AuthShell>
      <section aria-labelledby="signup-heading">
        <h1 id="signup-heading">Create an account</h1>
        <form onSubmit={(event) => void handleSubmit(event)}>
          <FormField
            label="Name"
            autoComplete="name"
            required
            maxLength={100}
            errors={fieldErrors.name}
            value={name}
            onChange={(event) => {
              setName(event.target.value);
            }}
          />
          <FormField
            label="Email"
            type="email"
            autoComplete="email"
            required
            maxLength={254}
            errors={fieldErrors.email}
            value={email}
            onChange={(event) => {
              setEmail(event.target.value);
            }}
          />
          <FormField
            label="Password"
            type="password"
            autoComplete="new-password"
            required
            minLength={8}
            maxLength={128}
            hint="8 to 128 characters. Avoid common passwords."
            errors={fieldErrors.password}
            value={password}
            onChange={(event) => {
              setPassword(event.target.value);
            }}
          />
          {formError !== null ? (
            <p role="alert" className="form-error">
              {formError}
            </p>
          ) : null}
          <button type="submit" disabled={pending}>
            {pending ? "Creating account…" : "Sign up"}
          </button>
        </form>
        <p>
          Already have an account? <Link to="/login">Log in</Link>
        </p>
      </section>
    </AuthShell>
  );
}
