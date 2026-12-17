import { useState } from "react";
import type { FormEvent } from "react";
import type { Reservation, ReservationChanges } from "../api/types";
import { toChanges } from "../forms";
import { messages } from "../i18n";
import { Field } from "./Field";

interface RescheduleFormProps {
  reservation: Reservation;
  onConfirm: (changes: ReservationChanges) => Promise<void>;
}

/** Revealed by `Reschedule`; blank fields keep the current value, shown as placeholder. */
export function RescheduleForm({
  reservation,
  onConfirm,
}: RescheduleFormProps) {
  const t = messages.reservations;
  const [fields, setFields] = useState({ date: "", start: "", end: "" });

  function submit(event: FormEvent) {
    event.preventDefault();
    void onConfirm(toChanges(fields));
  }

  return (
    <form onSubmit={submit} aria-label={t.rescheduleHeading(reservation.title)}>
      <h3>{t.rescheduleHeading(reservation.title)}</h3>
      <Field
        label={t.newDateLabel}
        value={fields.date}
        placeholder={reservation.date}
        onChange={(date) => setFields({ ...fields, date })}
        autoFocus
      />
      <Field
        label={t.newStartLabel}
        value={fields.start}
        placeholder={reservation.start}
        onChange={(start) => setFields({ ...fields, start })}
      />
      <Field
        label={t.newEndLabel}
        value={fields.end}
        placeholder={reservation.end}
        onChange={(end) => setFields({ ...fields, end })}
      />
      <button type="submit">{t.confirmReschedule}</button>
    </form>
  );
}
