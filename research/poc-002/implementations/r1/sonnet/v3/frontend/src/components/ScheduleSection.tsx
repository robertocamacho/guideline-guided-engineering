import { useState } from "react";
import type { FormEvent } from "react";
import { getSchedule, saveException } from "../api/client";
import type { Room, Schedule } from "../api/types";
import type { Feedback } from "../feedback";
import { toIntervals } from "../forms";
import { messages } from "../i18n";
import { Field } from "./Field";
import { ScheduleTable } from "./ScheduleTable";
import { SelectField } from "./SelectField";

interface ScheduleSectionProps {
  rooms: Room[];
  feedback: Feedback;
}

export function ScheduleSection({ rooms, feedback }: ScheduleSectionProps) {
  const t = messages.schedule;
  const [chosen, setChosen] = useState<string | null>(null);
  const [schedule, setSchedule] = useState<Schedule | null>(null);
  const [date, setDate] = useState("");
  const [opening, setOpening] = useState("");
  // Until the user chooses, the first room is selected, as a native selection shows it.
  const roomId = chosen ?? rooms[0]?.id ?? "";

  async function show(event: FormEvent) {
    event.preventDefault();
    const latest = await feedback.run(() => getSchedule(roomId));
    if (latest !== undefined) setSchedule(latest);
  }

  async function save(event: FormEvent) {
    event.preventDefault();
    const saved = await feedback.run(() =>
      saveException(roomId, date, toIntervals(opening)),
    );
    if (saved === undefined) return;
    feedback.announce(
      t.exceptionSaved(saved.date, saved.intervals.length === 0),
    );
  }

  return (
    <section aria-labelledby="schedule-heading">
      <h2 id="schedule-heading">{t.heading}</h2>
      <form onSubmit={(event) => void show(event)}>
        <SelectField
          label={t.roomLabel}
          value={roomId}
          options={rooms.map((room) => ({ value: room.id, text: room.name }))}
          onChange={(id) => {
            setChosen(id);
            setSchedule(null);
          }}
        />
        <button type="submit">{t.show}</button>
      </form>
      {schedule === null ? null : <ScheduleTable schedule={schedule} />}
      <form onSubmit={(event) => void save(event)}>
        <Field
          label={t.exceptionDateLabel}
          value={date}
          placeholder={messages.formats.datePlaceholder}
          onChange={setDate}
        />
        <Field
          label={t.exceptionOpeningLabel}
          value={opening}
          placeholder={t.exceptionOpeningHint}
          onChange={setOpening}
        />
        <button type="submit">{t.saveException}</button>
      </form>
    </section>
  );
}
