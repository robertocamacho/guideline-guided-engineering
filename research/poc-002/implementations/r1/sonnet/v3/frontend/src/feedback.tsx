import { useCallback, useMemo, useState } from "react";
import { ApiFailure } from "./api/client";
import { messages } from "./i18n";

interface FeedbackState {
  pending: number;
  message: string;
  error: string | null;
}

export interface Feedback {
  /** Text of the single `status` region: loading, or the latest outcome. */
  statusText: string;
  /** Text of the single `alert` region, or null when the last request did not fail. */
  errorText: string | null;
  /**
   * Runs one request with feedback: shows "Loading" while it is pending, clears the previous
   * outcome and reports a failure in the alert region. Resolves to undefined on failure, so the
   * page stays usable. A `quiet` run (background refresh) reports failures only.
   */
  run: <T>(
    operation: () => Promise<T>,
    quiet?: boolean,
  ) => Promise<T | undefined>;
  announce: (text: string) => void;
}

function describeFailure(failure: unknown): string {
  if (failure instanceof ApiFailure) return failure.message;
  console.error(failure);
  return messages.feedback.unexpectedError;
}

export function useFeedback(): Feedback {
  const [state, setState] = useState<FeedbackState>({
    pending: 0,
    message: "",
    error: null,
  });

  const run = useCallback(
    async <T,>(
      operation: () => Promise<T>,
      quiet = false,
    ): Promise<T | undefined> => {
      if (!quiet)
        setState((s) => ({ pending: s.pending + 1, message: "", error: null }));
      try {
        return await operation();
      } catch (failure) {
        const error = describeFailure(failure);
        setState((s) => ({ ...s, error }));
        return undefined;
      } finally {
        if (!quiet) setState((s) => ({ ...s, pending: s.pending - 1 }));
      }
    },
    [],
  );

  const announce = useCallback((message: string) => {
    setState((s) => ({ ...s, message }));
  }, []);

  return useMemo(
    () => ({
      statusText: state.pending > 0 ? messages.feedback.loading : state.message,
      errorText: state.error,
      run,
      announce,
    }),
    [state, run, announce],
  );
}

/** The page's only `status` and `alert` regions. */
export function FeedbackRegions({ feedback }: { feedback: Feedback }) {
  return (
    <div className="feedback">
      <div role="status">{feedback.statusText}</div>
      {feedback.errorText === null ? null : (
        <div role="alert">{feedback.errorText}</div>
      )}
    </div>
  );
}
