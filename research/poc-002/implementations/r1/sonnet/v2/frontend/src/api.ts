import type {
  Interval,
  RescheduleBody,
  Reservation,
  Room,
  RoomException,
  Weekly,
} from "./types";

export class ApiFailure extends Error {
  readonly code: string;
  readonly field: string | null;

  constructor(message: string, code: string, field: string | null) {
    super(message);
    this.name = "ApiFailure";
    this.code = code;
    this.field = field;
  }
}

interface ErrorBody {
  error?: { code?: string; message?: string; field?: string | null };
}

const UNREACHABLE = "Could not reach the server. Please try again.";

function failureFrom(status: number, body: unknown): ApiFailure {
  const detail = (body as ErrorBody | null)?.error;
  const message = detail?.message ?? `The request failed (status ${status}).`;
  return new ApiFailure(
    message,
    detail?.code ?? "unknown",
    detail?.field ?? null,
  );
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, init);
  } catch {
    throw new ApiFailure(UNREACHABLE, "network", null);
  }
  let body: unknown = null;
  try {
    body = await response.json();
  } catch {
    body = null;
  }
  if (!response.ok) {
    throw failureFrom(response.status, body);
  }
  return body as T;
}

function postJson<T>(path: string, payload?: unknown): Promise<T> {
  return request<T>(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload ?? {}),
  });
}

export function messageOf(error: unknown): string {
  return error instanceof Error ? error.message : UNREACHABLE;
}

export async function listRooms(): Promise<Room[]> {
  return (await request<{ rooms: Room[] }>("/api/rooms")).rooms;
}

export function createRoom(room: {
  id: string;
  name: string;
  capacity: number;
}): Promise<Room> {
  return postJson<Room>("/api/rooms", room);
}

export async function findRooms(query: {
  date: string;
  start: string;
  end: string;
  attendees: string;
}): Promise<Room[]> {
  const params = new URLSearchParams(query);
  return (await request<{ rooms: Room[] }>(`/api/availability?${params}`))
    .rooms;
}

export async function listReservations(date: string): Promise<Reservation[]> {
  const params = new URLSearchParams({ date });
  return (
    await request<{ reservations: Reservation[] }>(
      `/api/reservations?${params}`,
    )
  ).reservations;
}

export function createReservation(body: {
  room_id: string;
  date: string;
  start: string;
  end: string;
  title: string;
  attendees: number;
}): Promise<Reservation> {
  return postJson<Reservation>("/api/reservations", body);
}

export function cancelReservation(id: string): Promise<Reservation> {
  return postJson<Reservation>(
    `/api/reservations/${encodeURIComponent(id)}/cancel`,
  );
}

export async function getSchedule(roomId: string): Promise<Weekly> {
  const path = `/api/rooms/${encodeURIComponent(roomId)}/schedule`;
  return (await request<{ weekly: Weekly }>(path)).weekly;
}

export async function getExceptions(roomId: string): Promise<RoomException[]> {
  const path = `/api/rooms/${encodeURIComponent(roomId)}/exceptions`;
  return (await request<{ exceptions: RoomException[] }>(path)).exceptions;
}

export function saveException(
  roomId: string,
  date: string,
  intervals: Interval[],
): Promise<RoomException> {
  // An empty date would address another route; "-" lets the server report it.
  const path = `/api/rooms/${encodeURIComponent(roomId)}/exceptions/${encodeURIComponent(date.trim() || "-")}`;
  return request<RoomException>(path, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ intervals }),
  });
}

export function rescheduleReservation(
  id: string,
  body: RescheduleBody,
): Promise<Reservation> {
  return request<Reservation>(`/api/reservations/${encodeURIComponent(id)}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}
