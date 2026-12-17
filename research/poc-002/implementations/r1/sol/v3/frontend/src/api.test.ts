import { afterEach, expect, test, vi } from "vitest";
import { request } from "./api";
import { en } from "./en";

afterEach(() => {
  vi.unstubAllGlobals();
});

test("a successful JSON response is returned", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValue(new Response(JSON.stringify({ rooms: [] }))),
  );
  await expect(request("/rooms")).resolves.toEqual({ rooms: [] });
});

test("API errors preserve the server's human-readable message", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn<typeof fetch>().mockResolvedValue(
      new Response(
        JSON.stringify({
          error: {
            code: "room_exists",
            message: "This room exists.",
            field: "id",
          },
        }),
        { status: 409 },
      ),
    ),
  );
  await expect(request("/rooms", { id: "andes" })).rejects.toThrow(
    "This room exists.",
  );
});

test("network failure is reported as a recoverable request failure", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn<typeof fetch>().mockRejectedValue(new TypeError("Connection closed")),
  );
  await expect(request("/rooms")).rejects.toThrow(en.networkError);
});

test("an invalid server response is reported explicitly", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn<typeof fetch>().mockResolvedValue(new Response("not JSON")),
  );
  await expect(request("/rooms")).rejects.toThrow(en.responseError);
});

test("an error without a usable message has an explicit fallback", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValue(new Response("{}", { status: 500 })),
  );
  await expect(request("/rooms")).rejects.toThrow(en.responseError);
});
