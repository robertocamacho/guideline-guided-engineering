import { useState } from "react";
import type { FormEvent } from "react";
import { registerRoom } from "../api/client";
import type { Room } from "../api/types";
import type { Feedback } from "../feedback";
import { toWholeNumber } from "../forms";
import { messages } from "../i18n";
import { Field } from "./Field";
import { RoomsTable } from "./RoomsTable";

interface RoomsSectionProps {
  rooms: Room[];
  feedback: Feedback;
  /** Called after a room was registered so the list can be refreshed. */
  onRegistered: () => Promise<void>;
}

const EMPTY_FORM = { id: "", name: "", capacity: "" };

export function RoomsSection({
  rooms,
  feedback,
  onRegistered,
}: RoomsSectionProps) {
  const t = messages.rooms;
  const [form, setForm] = useState(EMPTY_FORM);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const room = await feedback.run(() =>
      registerRoom({
        id: form.id,
        name: form.name,
        capacity: toWholeNumber(form.capacity),
      }),
    );
    if (room === undefined) return;
    setForm(EMPTY_FORM);
    await onRegistered();
    feedback.announce(t.registered(room.name));
  }

  return (
    <section aria-labelledby="rooms-heading">
      <h2 id="rooms-heading">{t.heading}</h2>
      <RoomsTable rooms={rooms} />
      <form onSubmit={(event) => void submit(event)}>
        <Field
          label={t.idLabel}
          value={form.id}
          onChange={(id) => setForm({ ...form, id })}
        />
        <Field
          label={t.nameLabel}
          value={form.name}
          onChange={(name) => setForm({ ...form, name })}
        />
        <Field
          label={t.capacityLabel}
          value={form.capacity}
          inputMode="numeric"
          onChange={(capacity) => setForm({ ...form, capacity })}
        />
        <button type="submit">{t.register}</button>
      </form>
    </section>
  );
}
