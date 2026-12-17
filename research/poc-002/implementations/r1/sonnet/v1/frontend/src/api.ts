export interface Room {
  id: string;
  name: string;
  capacity: number;
}

export interface Reservation {
  id: string;
  room_id: string;
  date: string;
  start: string;
  end: string;
  title: string;
  attendees: number;
  status: "active" | "cancelled";
}

export interface Interval {
  start: string;
  end: string;
}

export const WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"] as const;

export interface Schedule {
  room_id: string;
  weekly: Record<string, Interval[]>;
}

export interface ScheduleException {
  date: string;
  intervals: Interval[];
}

export class ApiClientError extends Error {
  code: string;
  field: string | null;
  constructor(code: string, message: string, field: string | null) {
    super(message);
    this.code = code;
    this.field = field;
  }
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      method,
      headers: body === undefined ? undefined : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiClientError("network_error", "The server could not be reached. Please try again.", null);
  }
  let payload: unknown = null;
  try {
    payload = response.status === 204 ? null : await response.json();
  } catch {
    payload = null;
  }
  if (!response.ok) {
    const e = (payload as { error?: { code?: string; message?: string; field?: string | null } } | null)?.error;
    throw new ApiClientError(
      e?.code ?? "unknown_error",
      e?.message ?? `The request failed with status ${response.status}.`,
      e?.field ?? null,
    );
  }
  return payload as T;
}

const qs = (params: Record<string, string>) => new URLSearchParams(params).toString();

export const api = {
  listRooms: () => request<{ rooms: Room[] }>("GET", "/api/rooms").then((r) => r.rooms),
  createRoom: (room: { id: string; name: string; capacity: unknown }) =>
    request<Room>("POST", "/api/rooms", room),
  availability: (p: { date: string; start: string; end: string; attendees: string }) =>
    request<{ rooms: Room[] }>("GET", `/api/availability?${qs(p)}`).then((r) => r.rooms),
  listReservations: (date: string) =>
    request<{ reservations: Reservation[] }>("GET", `/api/reservations?${qs({ date })}`).then(
      (r) => r.reservations,
    ),
  createReservation: (body: {
    room_id: string;
    date: string;
    start: string;
    end: string;
    title: string;
    attendees: unknown;
  }) => request<Reservation>("POST", "/api/reservations", body),
  cancelReservation: (id: string) =>
    request<Reservation>("POST", `/api/reservations/${encodeURIComponent(id)}/cancel`, {}),
  reschedule: (id: string, body: { date: string; start: string; end: string }) =>
    request<Reservation>("PATCH", `/api/reservations/${encodeURIComponent(id)}`, body),
  getSchedule: (roomId: string) =>
    request<Schedule>("GET", `/api/rooms/${encodeURIComponent(roomId)}/schedule`),
  listExceptions: (roomId: string) =>
    request<{ exceptions: ScheduleException[] }>("GET", `/api/rooms/${encodeURIComponent(roomId)}/exceptions`).then(
      (r) => r.exceptions,
    ),
  putException: (roomId: string, date: string, intervals: Interval[]) =>
    request<ScheduleException>(
      "PUT",
      `/api/rooms/${encodeURIComponent(roomId)}/exceptions/${encodeURIComponent(date)}`,
      { intervals },
    ),
  deleteException: (roomId: string, date: string) =>
    request<null>("DELETE", `/api/rooms/${encodeURIComponent(roomId)}/exceptions/${encodeURIComponent(date)}`),
};

/**
 * Parses text such as "09:00-12:00, 14:00-18:00" into intervals (empty text = closed).
 * Returns null when the text is not of that shape; the server validates the actual values.
 */
export function parseOpening(text: string): Interval[] | null {
  const t = text.trim();
  if (t === "") return [];
  const out: Interval[] = [];
  for (const part of t.split(",")) {
    const m = /^\s*(\d{1,2}:\d{2})\s*[-–]\s*(\d{1,2}:\d{2})\s*$/.exec(part);
    if (!m) return null;
    const pad = (x: string) => (x.length === 4 ? `0${x}` : x);
    out.push({ start: pad(m[1]), end: pad(m[2]) });
  }
  return out;
}

/** Whole numbers are sent as JSON integers; anything else is passed on so the server rejects it. */
export function numberOrRaw(value: string): number | string {
  const t = value.trim();
  return /^-?\d+$/.test(t) ? Number(t) : value;
}
