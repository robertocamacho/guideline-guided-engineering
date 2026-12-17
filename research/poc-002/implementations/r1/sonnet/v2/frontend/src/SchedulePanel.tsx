import { useState } from "react";
import type { FormEvent } from "react";
import { getExceptions, getSchedule, saveException } from "./api";
import type { Feedback } from "./feedback";
import { WEEKDAYS } from "./types";
import type { Interval, Room, RoomException, Weekly } from "./types";

interface Props {
  rooms: Room[];
  feedback: Feedback;
}

interface Shown {
  roomId: string;
  weekly: Weekly;
  exceptions: RoomException[];
}

const formatIntervals = (intervals: Interval[]) =>
  intervals.length === 0
    ? "Closed"
    : intervals.map((i) => `${i.start}–${i.end}`).join(", ");

/** "09:00-12:00, 14:00-18:00" -> intervals; unparseable parts are left for the server to reject. */
export function parseOpening(text: string): Interval[] {
  const parts = text
    .split(",")
    .map((p) => p.trim())
    .filter((p) => p !== "");
  return parts.map((part) => {
    const [start = "", end = ""] = part.split("-").map((t) => t.trim());
    return { start, end };
  });
}

export function SchedulePanel({ rooms, feedback }: Props) {
  const [chosen, setChosen] = useState("");
  const [shown, setShown] = useState<Shown | null>(null);
  const [date, setDate] = useState("");
  const [opening, setOpening] = useState("");
  const roomId = chosen || rooms[0]?.id || "";

  async function load(id: string): Promise<boolean> {
    const loaded = await feedback.run(async () => ({
      weekly: await getSchedule(id),
      exceptions: await getExceptions(id),
    }));
    if (!loaded) return false;
    setShown({ roomId: id, ...loaded });
    return true;
  }

  function show(event: FormEvent) {
    event.preventDefault();
    if (roomId === "") return;
    void load(roomId).then((ok) => {
      if (ok) feedback.say("");
    });
  }

  async function save(event: FormEvent) {
    event.preventDefault();
    if (roomId === "") return;
    const saved = await feedback.run(() =>
      saveException(roomId, date, parseOpening(opening)),
    );
    if (!saved) return;
    if (shown?.roomId === roomId) await load(roomId);
    feedback.say(`Saved exception for ${saved.date}.`);
  }

  return (
    <section aria-labelledby="schedule-heading">
      <h2 id="schedule-heading">Room schedule</h2>
      <form onSubmit={show}>
        <label>
          Schedule room
          <select value={roomId} onChange={(e) => setChosen(e.target.value)}>
            {rooms.map((room) => (
              <option key={room.id} value={room.id}>
                {room.name} ({room.id})
              </option>
            ))}
          </select>
        </label>
        <button type="submit">Show schedule</button>
      </form>
      {shown && (
        <>
          <table>
            <caption>Weekly schedule of {shown.roomId}</caption>
            <thead>
              <tr>
                <th scope="col">Weekday</th>
                <th scope="col">Opening</th>
              </tr>
            </thead>
            <tbody>
              {WEEKDAYS.map((day) => (
                <tr key={day}>
                  <th scope="row">{day}</th>
                  <td>{formatIntervals(shown.weekly[day])}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {shown.exceptions.length > 0 && (
            <table>
              <caption>Calendar exceptions of {shown.roomId}</caption>
              <thead>
                <tr>
                  <th scope="col">Date</th>
                  <th scope="col">Opening</th>
                </tr>
              </thead>
              <tbody>
                {shown.exceptions.map((x) => (
                  <tr key={x.date}>
                    <td>{x.date}</td>
                    <td>{formatIntervals(x.intervals)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </>
      )}
      <form onSubmit={(e) => void save(e)}>
        <label>
          Exception date
          <input
            placeholder="YYYY-MM-DD"
            value={date}
            onChange={(e) => setDate(e.target.value)}
          />
        </label>
        <label>
          Exception opening
          <input
            placeholder="09:00-12:00, 14:00-18:00"
            value={opening}
            onChange={(e) => setOpening(e.target.value)}
          />
        </label>
        <button type="submit">Save exception</button>
      </form>
    </section>
  );
}
