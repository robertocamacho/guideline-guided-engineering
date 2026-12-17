/** Exchange contract with the backend (`/api`): the exact JSON shapes. */

export interface Room {
  id: string;
  name: string;
  capacity: number;
}

export type ReservationStatus = "active" | "cancelled";

export interface Reservation {
  id: string;
  room_id: string;
  date: string;
  start: string;
  end: string;
  title: string;
  attendees: number;
  status: ReservationStatus;
}

export interface AvailabilityQuery {
  date: string;
  start: string;
  end: string;
  attendees: string;
}

export interface Availability {
  date: string;
  start: string;
  end: string;
  attendees: number;
  rooms: Room[];
}

export interface NewRoom {
  id: string;
  name: string;
  /** A number when the text is a whole number; otherwise the raw text, which the API rejects. */
  capacity: number | string;
}

export interface NewReservation {
  room_id: string;
  date: string;
  start: string;
  end: string;
  title: string;
  attendees: number;
}

export interface Interval {
  start: string;
  end: string;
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

export type Weekday = (typeof WEEKDAYS)[number];

export interface Schedule {
  room_id: string;
  weekly: Record<Weekday, Interval[]>;
}

export interface CalendarException {
  date: string;
  intervals: Interval[];
}

/** The fields to change; omitted fields keep their value. */
export interface ReservationChanges {
  date?: string;
  start?: string;
  end?: string;
}
