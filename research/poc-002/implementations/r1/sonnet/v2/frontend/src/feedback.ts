import { useCallback, useState } from "react";
import { messageOf } from "./api";

export interface Feedback {
  /** Text for the status region ("Loading…" while any request is pending). */
  status: string;
  /** Text for the alert region, or null when there is no error. */
  error: string | null;
  say: (message: string) => void;
  /** Runs a request, tracking loading and errors. Resolves to undefined on failure. */
  run: <T>(task: () => Promise<T>) => Promise<T | undefined>;
}

export function useFeedback(): Feedback {
  const [pending, setPending] = useState(0);
  const [message, setMessage] = useState("");
  const [error, setError] = useState<string | null>(null);

  const run = useCallback(async <T>(task: () => Promise<T>) => {
    setPending((n) => n + 1);
    setError(null);
    try {
      return await task();
    } catch (failure) {
      setError(messageOf(failure));
      return undefined;
    } finally {
      setPending((n) => n - 1);
    }
  }, []);

  return {
    status: pending > 0 ? "Loading…" : message,
    error,
    say: setMessage,
    run,
  };
}
