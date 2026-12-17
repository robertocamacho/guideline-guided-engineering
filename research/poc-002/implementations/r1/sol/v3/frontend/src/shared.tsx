import { useCallback, useState, type InputHTMLAttributes } from "react";
import { en } from "./en";

export function useRequest() {
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const run = useCallback(
    async <T,>(
      action: () => Promise<T>,
      success = "",
    ): Promise<T | undefined> => {
      setPending(true);
      setMessage(en.loading);
      setError("");
      try {
        const result = await action();
        setMessage(success);
        return result;
      } catch (failure) {
        setMessage("");
        setError(failure instanceof Error ? failure.message : en.responseError);
        return undefined;
      } finally {
        setPending(false);
      }
    },
    [],
  );
  return { pending, message, error, run };
}

export function Feedback({
  message,
  error,
}: {
  message: string;
  error: string;
}) {
  return (
    <div className="feedback">
      <div role="status">{message}</div>
      {error && <div role="alert">{error}</div>}
    </div>
  );
}

export function Field({
  label,
  ...props
}: InputHTMLAttributes<HTMLInputElement> & { label: string }) {
  return (
    <label>
      {label}
      <input required {...props} />
    </label>
  );
}

export function formValues(form: HTMLFormElement): FormData {
  return new FormData(form);
}

export const dateConstraints = {
  type: "date",
  min: "2000-01-01",
  max: "2099-12-31",
};
export const timeConstraints = {
  type: "time",
  min: "06:00",
  max: "22:00",
  step: 900,
};
