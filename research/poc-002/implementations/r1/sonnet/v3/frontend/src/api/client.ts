import { messages } from "../i18n";
import type {
  Availability,
  AvailabilityQuery,
  NewReservation,
  NewRoom,
  Reservation,
  ReservationChanges,
  Room,
  Schedule,
  CalendarException,
  Interval,
} from "./types";

/** A failed request: an API error (stable `code`, server `message`) or a transport problem. */
export class ApiFailure extends Error {
  constructor(
    readonly code: string,
    message: string,
    readonly field: string | null,
  ) {
    super(message);
    this.name = "ApiFailure";
  }
}

interface ErrorEnvelope {
  error: { code: string; message: string; field: string | null };
}

function isErrorEnvelope(value: unknown): value is ErrorEnvelope {
  if (typeof value !== "object" || value === null || !("error" in value))
    return false;
  const error = value.error;
  return (
    typeof error === "object" &&
    error !== null &&
    "code" in error &&
    typeof error.code === "string" &&
    "message" in error &&
    typeof error.message === "string"
  );
}

async function readJson(response: Response): Promise<unknown> {
  try {
    return (await response.json()) as unknown;
  } catch {
    throw new ApiFailure(
      "unexpected_response",
      messages.feedback.unexpectedResponse,
      null,
    );
  }
}

async function send<T>(
  method: "GET" | "POST" | "PUT" | "PATCH",
  path: string,
  body?: unknown,
): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      method,
      headers:
        body === undefined ? undefined : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiFailure("network_error", messages.feedback.networkError, null);
  }
  const payload = await readJson(response);
  if (response.ok) return payload as T;
  if (isErrorEnvelope(payload)) {
    const { code, message, field } = payload.error;
    throw new ApiFailure(code, message, field ?? null);
  }
  throw new ApiFailure(
    "unexpected_response",
    messages.feedback.unexpectedResponse,
    null,
  );
}

export async function listRooms(): Promise<Room[]> {
  return (await send<{ rooms: Room[] }>("GET", "/api/rooms")).rooms;
}

export function registerRoom(room: NewRoom): Promise<Room> {
  return send<Room>("POST", "/api/rooms", room);
}

export function findAvailability(
  query: AvailabilityQuery,
): Promise<Availability> {
  const params = new URLSearchParams({ ...query });
  return send<Availability>("GET", `/api/availability?${params.toString()}`);
}

export function bookRoom(reservation: NewReservation): Promise<Reservation> {
  return send<Reservation>("POST", "/api/reservations", reservation);
}

export async function listReservations(date: string): Promise<Reservation[]> {
  const params = new URLSearchParams({ date });
  const path = `/api/reservations?${params.toString()}`;
  return (await send<{ reservations: Reservation[] }>("GET", path))
    .reservations;
}

export function cancelReservation(id: string): Promise<Reservation> {
  return send<Reservation>(
    "POST",
    `/api/reservations/${encodeURIComponent(id)}/cancel`,
  );
}

export function getSchedule(roomId: string): Promise<Schedule> {
  return send<Schedule>(
    "GET",
    `/api/rooms/${encodeURIComponent(roomId)}/schedule`,
  );
}

export function saveException(
  roomId: string,
  date: string,
  intervals: Interval[],
): Promise<CalendarException> {
  // The date is user text: encoding keeps it inside its path segment so the API reports it.
  return send<CalendarException>(
    "PUT",
    `/api/rooms/${encodeURIComponent(roomId)}/exceptions/${encodeURIComponent(date)}`,
    { intervals },
  );
}

export function rescheduleReservation(
  id: string,
  changes: ReservationChanges,
): Promise<Reservation> {
  return send<Reservation>(
    "PATCH",
    `/api/reservations/${encodeURIComponent(id)}`,
    changes,
  );
}
