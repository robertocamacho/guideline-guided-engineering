import { createContext, useCallback, useContext, useRef, useState, type ReactNode } from "react";
import { ApiClientError } from "./api";

interface Feedback {
  /** Runs a request: shows Loading while pending and any error in the alert region. */
  run: <T>(task: () => Promise<T>) => Promise<T | undefined>;
  say: (message: string) => void;
  /** Shows a client-side error in the alert region. */
  fail: (message: string, field?: string | null) => void;
  clear: () => void;
  errorField: string | null;
}

const Ctx = createContext<Feedback | null>(null);

export function useFeedback(): Feedback {
  const v = useContext(Ctx);
  if (!v) throw new Error("FeedbackProvider missing");
  return v;
}

export function FeedbackProvider({ children }: { children: ReactNode }) {
  const [pending, setPending] = useState(0);
  const [message, setMessage] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [errorField, setErrorField] = useState<string | null>(null);
  const pendingRef = useRef(0);

  const run = useCallback(async <T,>(task: () => Promise<T>) => {
    pendingRef.current += 1;
    setPending(pendingRef.current);
    setError(null);
    setErrorField(null);
    setMessage("");
    try {
      return await task();
    } catch (e) {
      if (e instanceof ApiClientError) {
        setError(e.message);
        setErrorField(e.field);
      } else {
        setError("Something went wrong. Please try again.");
      }
      return undefined;
    } finally {
      pendingRef.current -= 1;
      setPending(pendingRef.current);
    }
  }, []);

  const say = useCallback((m: string) => {
    setMessage(m);
    setError(null);
    setErrorField(null);
  }, []);
  const fail = useCallback((m: string, field: string | null = null) => {
    setMessage("");
    setError(m);
    setErrorField(field);
  }, []);
  const clear = useCallback(() => setMessage(""), []);

  return (
    <Ctx.Provider value={{ run, say, fail, clear, errorField }}>
      <div className="feedback">
        <div role="status" className="status">
          {pending > 0 ? "Loading…" : message}
        </div>
        {error && (
          <div role="alert" className="alert">
            {error}
          </div>
        )}
      </div>
      {children}
    </Ctx.Provider>
  );
}
