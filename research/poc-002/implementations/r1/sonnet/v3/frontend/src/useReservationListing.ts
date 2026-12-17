import { useEffect, useRef, useState } from "react";
import {
  cancelReservation,
  listReservations,
  rescheduleReservation,
} from "./api/client";
import type { Reservation, ReservationChanges } from "./api/types";
import type { Feedback } from "./feedback";
import { messages } from "./i18n";

function replaceItem(
  list: Reservation[] | null,
  updated: Reservation,
): Reservation[] | null {
  return list?.map((item) => (item.id === updated.id ? updated : item)) ?? null;
}

export interface ReservationListing {
  reservations: Reservation[] | null;
  show: (date: string) => Promise<void>;
  cancel: (reservation: Reservation) => Promise<void>;
  /** Resolves to true when the reservation was moved. */
  reschedule: (
    reservation: Reservation,
    changes: ReservationChanges,
  ) => Promise<boolean>;
}

/**
 * The reservations of one date. `refreshToken` changes whenever a reservation was booked
 * elsewhere on the page; the date on screen is then reloaded in the background.
 */
export function useReservationListing(
  { run, announce }: Feedback,
  refreshToken: number,
): ReservationListing {
  const [reservations, setReservations] = useState<Reservation[] | null>(null);
  const shownDate = useRef<string | null>(null);

  useEffect(() => {
    const day = shownDate.current;
    if (refreshToken === 0 || day === null) return;
    void run(() => listReservations(day), true).then((latest) => {
      if (latest !== undefined && shownDate.current === day)
        setReservations(latest);
    });
  }, [refreshToken, run]);

  async function show(date: string) {
    const listed = await run(() => listReservations(date));
    if (listed === undefined) return;
    shownDate.current = date;
    setReservations(listed);
    if (listed.length === 0) announce(messages.reservations.none(date));
  }

  async function cancel(reservation: Reservation) {
    const updated = await run(() => cancelReservation(reservation.id));
    if (updated === undefined) return;
    setReservations((current) => replaceItem(current, updated));
    announce(messages.reservations.cancelled(updated.title));
  }

  async function reschedule(
    reservation: Reservation,
    changes: ReservationChanges,
  ) {
    const updated = await run(() =>
      rescheduleReservation(reservation.id, changes),
    );
    if (updated === undefined) return false;
    // The row stays where it is (even if the date changed) until the list is shown again.
    setReservations((current) => replaceItem(current, updated));
    announce(
      messages.reservations.rescheduled(
        updated.title,
        updated.date,
        updated.start,
        updated.end,
      ),
    );
    return true;
  }

  return { reservations, show, cancel, reschedule };
}
