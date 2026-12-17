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

export interface Search {
  date: string;
  start: string;
  end: string;
  attendees: number;
}

function errorMessage(value: unknown): string {
  if (
    typeof value === "object" &&
    value !== null &&
    "error" in value &&
    typeof value.error === "object" &&
    value.error !== null &&
    "message" in value.error &&
    typeof value.error.message === "string"
  ) {
    return value.error.message;
  }
  return "The request failed. Please try again.";
}

export async function api<T>(
  path: string,
  body?: object,
  method?: "PUT" | "PATCH" | "DELETE",
): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...(method ? { method } : {}),
    ...(body === undefined
      ? {}
      : {
          method: method ?? "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }),
  });
  if (response.status === 204) return undefined as T;
  const value: unknown = await response.json();
  if (!response.ok) throw new Error(errorMessage(value));
  return value as T;
}

export function searchPath(search: Search): string {
  return `/availability?${new URLSearchParams({
    ...search,
    attendees: String(search.attendees),
  }).toString()}`;
}

export const WEEKDAYS = [
  "monday",
  "tuesday",
  "wednesday",
  "thursday",
  "friday",
  "saturday",
  "sunday",
] as const;
export interface Interval {
  start: string;
  end: string;
}
export interface Schedule {
  room_id: string;
  weekly: Record<(typeof WEEKDAYS)[number], Interval[]>;
}
export interface CalendarException {
  date: string;
  intervals: Interval[];
}
