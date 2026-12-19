import { useId } from "react";
import type { InputHTMLAttributes } from "react";

type FormFieldProps = {
  label: string;
  errors?: readonly string[];
  hint?: string;
} & Omit<InputHTMLAttributes<HTMLInputElement>, "id">;

/** A labelled input whose server-side error and hint are announced with it. */
export function FormField({ label, errors = [], hint, ...inputProps }: FormFieldProps) {
  const id = useId();
  const hintId = `${id}-hint`;
  const errorId = `${id}-error`;
  const describedBy = [hint ? hintId : null, errors.length > 0 ? errorId : null]
    .filter((value) => value !== null)
    .join(" ");

  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        aria-invalid={errors.length > 0}
        aria-describedby={describedBy === "" ? undefined : describedBy}
        {...inputProps}
      />
      {hint ? (
        <p id={hintId} className="hint">
          {hint}
        </p>
      ) : null}
      {errors.length > 0 ? (
        <p id={errorId} className="field-error">
          {errors.join(" ")}
        </p>
      ) : null}
    </div>
  );
}
