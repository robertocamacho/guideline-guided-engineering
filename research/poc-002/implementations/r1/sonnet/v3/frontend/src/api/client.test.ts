import { afterEach, describe, expect, it, vi } from "vitest";
import {
  ApiFailure,
  cancelReservation,
  findAvailability,
  listReservations,
  getSchedule,
  listRooms,
  registerRoom,
  rescheduleReservation,
  saveException,
} from "./client";
import {
  apiError,
  json,
  mockApi,
  mockNetworkDown,
} from "../test-support/mockApi";

afterEach(() => vi.unstubAllGlobals());

describe("api client", () => {
  it("returns the rooms of a successful response", async () => {
    mockApi({
      "GET /api/rooms": json(200, {
        rooms: [{ id: "andes", name: "Andes", capacity: 8 }],
      }),
    });

    expect(await listRooms()).toEqual([
      { id: "andes", name: "Andes", capacity: 8 },
    ]);
  });

  it("encodes query values and path segments", async () => {
    const calls = mockApi({
      "GET /api/availability?date=2027-03-15&start=09%3A00&end=10%3A00&attendees=a%26b":
        json(200, {
          date: "2027-03-15",
          start: "09:00",
          end: "10:00",
          attendees: 1,
          rooms: [],
        }),
      "POST /api/reservations/r%2F1%3F/cancel": json(200, {}),
    });

    await findAvailability({
      date: "2027-03-15",
      start: "09:00",
      end: "10:00",
      attendees: "a&b",
    });
    await cancelReservation("r/1?");

    expect(calls.map((call) => call.path)).toEqual([
      "/api/availability?date=2027-03-15&start=09%3A00&end=10%3A00&attendees=a%26b",
      "/api/reservations/r%2F1%3F/cancel",
    ]);
  });

  it("sends JSON bodies for registrations", async () => {
    const calls = mockApi({
      "POST /api/rooms": json(201, { id: "ab", name: "N", capacity: 2 }),
    });

    await registerRoom({ id: "ab", name: "N", capacity: 2 });

    expect(calls[0]).toEqual({
      method: "POST",
      path: "/api/rooms",
      body: { id: "ab", name: "N", capacity: 2 },
    });
  });

  it("sends the date as an encoded query for reservations", async () => {
    const calls = mockApi({
      "GET /api/reservations?date=2027-03-15": json(200, { reservations: [] }),
    });

    expect(await listReservations("2027-03-15")).toEqual([]);
    expect(calls).toHaveLength(1);
  });

  it("turns an API error into a failure carrying code, message and field", async () => {
    mockApi({
      "POST /api/rooms": apiError(409, "room_exists", "Room taken.", "id"),
    });

    const failure = await registerRoom({
      id: "ab",
      name: "N",
      capacity: 2,
    }).catch((e: unknown) => e);

    expect(failure).toBeInstanceOf(ApiFailure);
    expect(failure).toMatchObject({
      code: "room_exists",
      message: "Room taken.",
      field: "id",
    });
  });

  it("reports an unreachable server as a network failure", async () => {
    mockNetworkDown();

    await expect(listRooms()).rejects.toMatchObject({ code: "network_error" });
  });

  it("reports a non-JSON body as an unexpected response", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(() => Promise.resolve(new Response("<html>", { status: 502 }))),
    );

    await expect(listRooms()).rejects.toMatchObject({
      code: "unexpected_response",
    });
  });

  it("reports an error status without the error envelope as an unexpected response", async () => {
    mockApi({ "GET /api/rooms": json(500, { oops: true }) });

    await expect(listRooms()).rejects.toMatchObject({
      code: "unexpected_response",
    });
  });

  it("reads a schedule with the room id encoded in the path", async () => {
    const calls = mockApi({
      "GET /api/rooms/a%2Fb/schedule": json(200, {
        room_id: "a/b",
        weekly: {},
      }),
    });

    await getSchedule("a/b");

    expect(calls[0]?.path).toBe("/api/rooms/a%2Fb/schedule");
  });

  it("puts an exception with its intervals as the JSON body", async () => {
    const calls = mockApi({
      "PUT /api/rooms/andes/exceptions/2027-05-01": json(200, {
        date: "2027-05-01",
        intervals: [],
      }),
    });

    await saveException("andes", "2027-05-01", []);

    expect(calls[0]?.body).toEqual({ intervals: [] });
  });

  it("keeps a typed date inside its path segment", async () => {
    const calls = mockApi({
      "PUT /api/rooms/andes/exceptions/..%2Fx": apiError(
        422,
        "invalid_request",
        "bad date",
        "date",
      ),
    });

    await expect(saveException("andes", "../x", [])).rejects.toMatchObject({
      code: "invalid_request",
      field: "date",
    });
    expect(calls[0]?.path).toBe("/api/rooms/andes/exceptions/..%2Fx");
  });

  it("patches a reservation with only the given changes", async () => {
    const calls = mockApi({
      "PATCH /api/reservations/r-001": json(200, { id: "r-001" }),
    });

    await rescheduleReservation("r-001", { start: "10:00" });

    expect(calls[0]).toEqual({
      method: "PATCH",
      path: "/api/reservations/r-001",
      body: { start: "10:00" },
    });
  });
});
