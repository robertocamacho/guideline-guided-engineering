import { useState, type FormEvent } from "react";
import { request } from "./api";
import type { CalendarException, Room, RoomSchedule } from "./contracts";
import { en } from "./en";
import {
  dateConstraints,
  Feedback,
  Field,
  formValues,
  useRequest,
} from "./shared";

export function SchedulePanel({ rooms }: { rooms: Room[] }) {
  const [roomId, setRoomId] = useState("");
  const [schedule, setSchedule] = useState<RoomSchedule>();
  const feedback = useRequest();
  const selected = roomId || rooms[0]?.id || "";

  async function show(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSchedule(undefined);
    const result = await feedback.run(() =>
      request<RoomSchedule>(`/rooms/${encodeURIComponent(selected)}/schedule`),
    );
    if (result) setSchedule(result);
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = formValues(event.currentTarget);
    const opening = (values.get("opening") as string).trim();
    const intervals =
      opening === ""
        ? []
        : opening.split(",").map((part) => {
            const [start, end, ...extra] = part.trim().split("-");
            return {
              start: start?.trim(),
              end: extra.length ? part : end?.trim(),
            };
          });
    await feedback.run(
      () =>
        request<CalendarException>(
          `/rooms/${encodeURIComponent(selected)}/exceptions/${encodeURIComponent(values.get("date") as string)}`,
          { intervals },
          "PUT",
        ),
      en.exceptionSaved,
    );
  }

  return (
    <div className="schedule-panel" aria-labelledby="schedule-heading">
      <h3 id="schedule-heading">{en.schedule}</h3>
      <form
        onSubmit={(event) => {
          void show(event);
        }}
      >
        <label>
          {en.scheduleRoom}
          <select
            required
            value={selected}
            disabled={feedback.pending}
            onChange={(event) => {
              setRoomId(event.target.value);
              setSchedule(undefined);
            }}
          >
            {rooms.map((room) => (
              <option key={room.id} value={room.id}>
                {room.name}
              </option>
            ))}
          </select>
        </label>
        <button disabled={feedback.pending || !selected}>
          {en.showSchedule}
        </button>
      </form>
      {schedule && (
        <div className="table-wrap">
          <table>
            <caption>
              {en.schedule} · {schedule.room_id}
            </caption>
            <thead>
              <tr>
                <th>{en.weekday}</th>
                <th>{en.opening}</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(schedule.weekly).map(([day, intervals]) => (
                <tr key={day}>
                  <th scope="row">
                    {en.weekdays[day as keyof typeof en.weekdays]}
                  </th>
                  <td>
                    {intervals.length
                      ? intervals
                          .map(
                            (interval) => `${interval.start}–${interval.end}`,
                          )
                          .join(", ")
                      : en.closed}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <form
        onSubmit={(event) => {
          void save(event);
        }}
      >
        <Field
          label={en.exceptionDate}
          name="date"
          {...dateConstraints}
          defaultValue="2027-03-17"
        />
        <Field
          label={en.exceptionOpening}
          name="opening"
          required={false}
          aria-describedby="exception-help"
        />
        <p id="exception-help">{en.exceptionHelp}</p>
        <button disabled={feedback.pending || !selected}>
          {en.saveException}
        </button>
      </form>
      <Feedback {...feedback} />
    </div>
  );
}
