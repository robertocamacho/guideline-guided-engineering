import { useState, type FormEvent } from "react";
import {
  api,
  WEEKDAYS,
  type CalendarException,
  type Interval,
  type Room,
  type Schedule,
} from "./api";
import {
  DateInput,
  Feedback,
  Field,
  SectionTitle,
  textField,
  useFeedback,
} from "./shared";

function openingText(intervals: Interval[]) {
  return intervals.length
    ? intervals.map(({ start, end }) => `${start}–${end}`).join(", ")
    : "Closed";
}

function parseOpening(value: string): Interval[] {
  if (!value.trim()) return [];
  return value.split(",").map((part) => {
    const match = /^\s*(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})\s*$/.exec(part);
    if (!match)
      throw new Error(
        "Use opening intervals such as 09:00-12:00, 14:00-18:00, or leave empty for closed.",
      );
    return { start: match[1], end: match[2] };
  });
}

export function RoomSchedule({ rooms }: { rooms: Room[] }) {
  const [selected, setSelected] = useState("");
  const roomId = selected || rooms[0]?.id || "";
  const [schedule, setSchedule] = useState<Schedule | null>(null);
  const [exceptions, setExceptions] = useState<CalendarException[]>([]);
  const feedback = useFeedback();

  function show(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void feedback.run(async () => {
      const [weekly, calendar] = await Promise.all([
        api<Schedule>(`/rooms/${roomId}/schedule`),
        api<{ exceptions: CalendarException[] }>(`/rooms/${roomId}/exceptions`),
      ]);
      setSchedule(weekly);
      setExceptions(calendar.exceptions);
      return "Schedule loaded.";
    });
  }

  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    void feedback.run(async () => {
      const date = textField(form, "date");
      const updated = await api<CalendarException>(
        `/rooms/${roomId}/exceptions/${date}`,
        { intervals: parseOpening(textField(form, "opening")) },
        "PUT",
      );
      setExceptions((current) =>
        [...current.filter((item) => item.date !== date), updated].sort(
          (a, b) => a.date.localeCompare(b.date),
        ),
      );
      return `Exception saved for ${date}.`;
    });
  }

  function remove(date: string) {
    void feedback.run(async () => {
      await api<void>(
        `/rooms/${roomId}/exceptions/${date}`,
        undefined,
        "DELETE",
      );
      setExceptions((current) => current.filter((item) => item.date !== date));
      return `Exception removed for ${date}.`;
    });
  }

  return (
    <section id="schedule" className="panel" aria-label="Room schedule">
      <SectionTitle
        number="04"
        title="Room schedule"
        description="Check weekly hours and make room for changes to the calendar."
      />
      <form onSubmit={show} className="reservations-form">
        <div className="field">
          <label htmlFor="schedule-room">Schedule room</label>
          <select
            id="schedule-room"
            value={roomId}
            required
            disabled={feedback.pending || !rooms.length}
            onChange={(event) => {
              setSelected(event.target.value);
              setSchedule(null);
              setExceptions([]);
            }}
          >
            {!rooms.length && <option value="">No rooms</option>}
            {rooms.map((room) => (
              <option key={room.id} value={room.id}>
                {room.name}
              </option>
            ))}
          </select>
        </div>
        <button className="secondary" disabled={feedback.pending || !roomId}>
          Show schedule
        </button>
      </form>
      <Feedback {...feedback} />
      {schedule && (
        <>
          <div className="table-scroll">
            <table aria-label="Weekly opening hours">
              <thead>
                <tr>
                  <th>Weekday</th>
                  <th>Opening intervals</th>
                </tr>
              </thead>
              <tbody>
                {WEEKDAYS.map((day) => (
                  <tr key={day}>
                    <td className="weekday">{day}</td>
                    <td>{openingText(schedule.weekly[day])}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <h3 className="calendar-heading">Calendar exceptions</h3>
          <p className="hint">
            An exception replaces all opening hours on that date. Leave opening
            empty to close the room.
          </p>
          <form onSubmit={save} className="exception-form">
            <Field label="Exception date">
              <DateInput name="date" />
            </Field>
            <Field label="Exception opening">
              <input name="opening" placeholder="09:00-12:00, 14:00-18:00" />
            </Field>
            <button className="secondary" disabled={feedback.pending}>
              Save exception
            </button>
          </form>
          {exceptions.length > 0 && (
            <div className="table-scroll">
              <table aria-label="Calendar exceptions">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Opening intervals</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {exceptions.map((item) => (
                    <tr key={item.date}>
                      <td>{item.date}</td>
                      <td>{openingText(item.intervals)}</td>
                      <td>
                        <button
                          type="button"
                          className="cancel-button"
                          disabled={feedback.pending}
                          aria-label={`Remove exception ${item.date}`}
                          onClick={() => remove(item.date)}
                        >
                          Remove exception
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </section>
  );
}
