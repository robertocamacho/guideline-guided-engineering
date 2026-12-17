import type { Interval, ReservationChanges } from "./api/types";

/** A whole number as a number; any other text unchanged, so the API reports the problem. */
export function toWholeNumber(text: string): number | string {
  const trimmed = text.trim();
  return /^[0-9]{1,15}$/.test(trimmed) ? Number(trimmed) : text;
}

/**
 * Opening intervals typed as `09:00-12:00, 14:00-18:00`; empty text means closed. A piece that is
 * not `start-end` is passed on with an empty end, so the API reports it.
 */
export function toIntervals(text: string): Interval[] {
  if (text.trim() === "") return [];
  return text.split(",").map((piece) => {
    const [start = "", end = ""] = piece.split("-").map((part) => part.trim());
    return { start, end };
  });
}

/** Only the filled-in fields; a blank field keeps the current value. */
export function toChanges(fields: {
  date: string;
  start: string;
  end: string;
}): ReservationChanges {
  const changes: ReservationChanges = {};
  if (fields.date.trim() !== "") changes.date = fields.date.trim();
  if (fields.start.trim() !== "") changes.start = fields.start.trim();
  if (fields.end.trim() !== "") changes.end = fields.end.trim();
  return changes;
}
