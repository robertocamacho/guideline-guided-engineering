import { en } from "./en";
import type { ErrorCode } from "./contracts";

export type ApiFailure = {
  error: { code: ErrorCode; message: string; field: string | null };
};

/** Same-origin API calls; the server owns validation and the exchange contract. */
export async function request<T>(
  path: string,
  payload?: object,
  method: "POST" | "PUT" | "PATCH" = "POST",
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(
      `/api${path}`,
      payload === undefined
        ? undefined
        : {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          },
    );
  } catch {
    throw new Error(en.networkError);
  }
  let value: unknown;
  try {
    value = await response.json();
  } catch {
    throw new Error(en.responseError);
  }
  if (!response.ok) {
    const failure = value as ApiFailure;
    throw new Error(failure.error?.message || en.responseError);
  }
  return value as T;
}
