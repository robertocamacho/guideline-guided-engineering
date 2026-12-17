import { vi } from "vitest";

export interface RecordedCall {
  method: string;
  path: string;
  body: unknown;
}

export interface MockResponse {
  status: number;
  body: unknown;
}

type Responder = MockResponse | (() => Promise<MockResponse>);

export function json(status: number, body: unknown): MockResponse {
  return { status, body };
}

export function apiError(
  status: number,
  code: string,
  message: string,
  field: string | null,
) {
  return json(status, { error: { code, message, field } });
}

/**
 * Replaces `fetch` with a scripted API. Keys are "METHOD /path?query"; each key answers every
 * request it matches with the same response. An unscripted request fails the test.
 */
export function mockApi(script: Record<string, Responder>): RecordedCall[] {
  const calls: RecordedCall[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      const method = init?.method ?? "GET";
      const body =
        typeof init?.body === "string"
          ? (JSON.parse(init.body) as unknown)
          : undefined;
      calls.push({ method, path, body });
      const responder = script[`${method} ${path}`];
      if (responder === undefined)
        throw new Error(`Unscripted request: ${method} ${path}`);
      const answer =
        typeof responder === "function" ? await responder() : responder;
      return new Response(JSON.stringify(answer.body), {
        status: answer.status,
        headers: { "Content-Type": "application/json" },
      });
    }),
  );
  return calls;
}

export function mockNetworkDown(): void {
  vi.stubGlobal(
    "fetch",
    vi.fn(() => Promise.reject(new TypeError("Failed to fetch"))),
  );
}
