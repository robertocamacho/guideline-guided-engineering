import type { FormEvent } from "react";
import type { Reservation } from "./contracts";
import { en } from "./en";
import { dateConstraints, Field, formValues, timeConstraints } from "./shared";

export type NewTime = Pick<Reservation, "date" | "start" | "end">;

export function RescheduleForm({
  reservation,
  pending,
  onConfirm,
}: {
  reservation: Reservation;
  pending: boolean;
  onConfirm: (changes: NewTime) => Promise<void>;
}) {
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = formValues(event.currentTarget);
    void onConfirm({
      date: values.get("date") as string,
      start: values.get("start") as string,
      end: values.get("end") as string,
    });
  }
  return (
    <form
      onSubmit={submit}
      aria-label={`${en.reschedule} ${reservation.title}`}
    >
      <h3>
        {en.reschedule} · {reservation.title}
      </h3>
      <Field
        label={en.newDate}
        name="date"
        {...dateConstraints}
        defaultValue={reservation.date}
        autoFocus
      />
      <Field
        label={en.newStart}
        name="start"
        {...timeConstraints}
        defaultValue={reservation.start}
      />
      <Field
        label={en.newEnd}
        name="end"
        {...timeConstraints}
        defaultValue={reservation.end}
      />
      <button disabled={pending}>{en.confirmReschedule}</button>
    </form>
  );
}
