import { useState } from "react";
import type { FormEvent } from "react";
import type { Reservation, Room } from "../api/types";
import type { Feedback } from "../feedback";
import { messages } from "../i18n";
import { useReservationListing } from "../useReservationListing";
import { Field } from "./Field";
import { RescheduleForm } from "./RescheduleForm";
import { ReservationsTable } from "./ReservationsTable";

interface ReservationsSectionProps {
  rooms: Room[];
  feedback: Feedback;
  /** Changes whenever a reservation was booked elsewhere; the shown date is then reloaded. */
  refreshToken: number;
}

export function ReservationsSection({
  rooms,
  feedback,
  refreshToken,
}: ReservationsSectionProps) {
  const t = messages.reservations;
  const [date, setDate] = useState("");
  const [moving, setMoving] = useState<Reservation | null>(null);
  const { reservations, show, cancel, reschedule } = useReservationListing(
    feedback,
    refreshToken,
  );

  function submit(event: FormEvent) {
    event.preventDefault();
    setMoving(null);
    void show(date);
  }

  return (
    <section aria-labelledby="reservations-heading">
      <h2 id="reservations-heading">{t.heading}</h2>
      <form onSubmit={submit}>
        <Field
          label={t.dateLabel}
          value={date}
          placeholder={messages.formats.datePlaceholder}
          onChange={setDate}
        />
        <button type="submit">{t.show}</button>
      </form>
      {reservations !== null && reservations.length > 0 ? (
        <ReservationsTable
          reservations={reservations}
          rooms={rooms}
          onCancel={(reservation) => void cancel(reservation)}
          onReschedule={setMoving}
        />
      ) : null}
      {moving === null ? null : (
        <RescheduleForm
          key={moving.id}
          reservation={moving}
          onConfirm={async (changes) => {
            if (await reschedule(moving, changes)) setMoving(null);
          }}
        />
      )}
    </section>
  );
}
