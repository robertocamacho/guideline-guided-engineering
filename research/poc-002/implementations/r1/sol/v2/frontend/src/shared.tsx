import { useState, type ReactNode } from "react";

export const INITIAL_DATE = "2027-03-15";

export function useFeedback() {
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function run(action: () => Promise<string>) {
    setPending(true);
    setMessage("");
    setError("");
    try {
      setMessage(await action());
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Unable to connect. Please try again.",
      );
    } finally {
      setPending(false);
    }
  }
  return { pending, message, error, run };
}

export function Feedback({
  pending,
  message,
  error,
}: {
  pending: boolean;
  message: string;
  error: string;
}) {
  return (
    <>
      <div role="status" className="feedback" aria-live="polite">
        {pending ? "Loading…" : message}
      </div>
      {error && (
        <div role="alert" className="error">
          {error}
        </div>
      )}
    </>
  );
}

export function Field({
  label,
  children,
}: {
  label: string;
  children: ReactNode;
}) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}

export function DateInput({
  name,
  defaultValue = INITIAL_DATE,
}: {
  name: string;
  defaultValue?: string;
}) {
  return (
    <input
      type="date"
      name={name}
      defaultValue={defaultValue}
      min="2000-01-01"
      max="2099-12-31"
      required
    />
  );
}

export function SectionTitle({
  number,
  title,
  description,
}: {
  number: string;
  title: string;
  description: string;
}) {
  return (
    <div className="section-title">
      <span className="section-number" aria-hidden="true">
        {number}
      </span>
      <div>
        <h2>{title}</h2>
        <p>{description}</p>
      </div>
    </div>
  );
}

export function textField(form: FormData, name: string): string {
  const value = form.get(name);
  return typeof value === "string" ? value : "";
}
