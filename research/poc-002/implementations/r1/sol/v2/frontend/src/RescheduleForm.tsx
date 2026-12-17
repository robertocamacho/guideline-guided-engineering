import type { FormEvent } from "react";
import type { Reservation } from "./api";
import { DateInput, Field, textField } from "./shared";

export interface NewTime {
  date: string;
  start: string;
  end: string;
}

export function RescheduleForm({
  reservation,
  pending,
  onConfirm,
  onDismiss,
}: {
  reservation: Reservation;
  pending: boolean;
  onConfirm: (time: NewTime) => void;
  onDismiss: () => void;
}) {
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    onConfirm({
      date: textField(form, "date"),
      start: textField(form, "start"),
      end: textField(form, "end"),
    });
  }
  return (
    <form
      onSubmit={submit}
      className="reschedule-form"
      aria-label={`Reschedule ${reservation.title}`}
    >
      <h3>Reschedule {reservation.title}</h3>
      <Field label="New date">
        <DateInput name="date" defaultValue={reservation.date} />
      </Field>
      <Field label="New start time">
        <input
          autoFocus
          name="start"
          type="time"
          step="900"
          min="06:00"
          max="21:45"
          defaultValue={reservation.start}
          required
        />
      </Field>
      <Field label="New end time">
        <input
          name="end"
          type="time"
          step="900"
          min="06:15"
          max="22:00"
          defaultValue={reservation.end}
          required
        />
      </Field>
      <div className="button-row">
        <button className="primary" disabled={pending}>
          Confirm reschedule
        </button>
        <button
          className="text-button"
          type="button"
          disabled={pending}
          onClick={onDismiss}
        >
          Dismiss
        </button>
      </div>
    </form>
  );
}
