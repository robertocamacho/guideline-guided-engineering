import { useState } from "react";
import type { FormEvent } from "react";
import { messages } from "../i18n";
import { Field } from "./Field";

interface BookingFormProps {
  roomName: string;
  onConfirm: (title: string) => Promise<void>;
}

/** Revealed by choosing `Book`; takes keyboard focus so the title can be typed at once. */
export function BookingForm({ roomName, onConfirm }: BookingFormProps) {
  const t = messages.find;
  const [title, setTitle] = useState("");

  function submit(event: FormEvent) {
    event.preventDefault();
    void onConfirm(title);
  }

  return (
    <form onSubmit={submit} aria-label={t.bookingHeading(roomName)}>
      <h3>{t.bookingHeading(roomName)}</h3>
      <Field label={t.titleLabel} value={title} onChange={setTitle} autoFocus />
      <button type="submit">{t.confirm}</button>
    </form>
  );
}
