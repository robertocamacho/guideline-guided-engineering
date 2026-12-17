import { useRef, useState } from "react";
import type { FormEvent } from "react";
import { cancelReservation, rescheduleReservation } from "./api";
import type { Feedback } from "./feedback";
import type { Reservation, Room } from "./types";

interface Props {
  rooms: Room[];
  /** The date currently listed, or null before the first search. */
  shownDate: string | null;
  reservations: Reservation[];
  feedback: Feedback;
  onShow: (date: string) => Promise<void>;
  onCancelled: () => Promise<void>;
}

export function ReservationsPanel(props: Props) {
  const { rooms, shownDate, reservations, feedback } = props;
  const [date, setDate] = useState("");
  const newDateRef = useRef<HTMLInputElement>(null);
  const [moving, setMoving] = useState<Reservation | null>(null);
  const [change, setChange] = useState({ date: "", start: "", end: "" });

  function submit(event: FormEvent) {
    event.preventDefault();
    void props.onShow(date);
  }

  async function cancel(reservation: Reservation) {
    const done = await feedback.run(() => cancelReservation(reservation.id));
    if (!done) return;
    await props.onCancelled();
    feedback.say(`Canceled ${reservation.title}.`);
  }

  function startReschedule(reservation: Reservation) {
    setMoving(reservation);
    setChange({
      date: reservation.date,
      start: reservation.start,
      end: reservation.end,
    });
    setTimeout(() => newDateRef.current?.focus(), 0);
  }

  async function confirmReschedule(event: FormEvent) {
    event.preventDefault();
    if (!moving) return;
    const moved = await feedback.run(() =>
      rescheduleReservation(moving.id, change),
    );
    if (!moved) return;
    setMoving(null);
    setDate(moved.date);
    await props.onShow(moved.date);
    feedback.say(
      `Rescheduled ${moved.title} to ${moved.date} from ${moved.start} to ${moved.end}.`,
    );
  }

  const roomLabel = (id: string) => {
    const room = rooms.find((r) => r.id === id);
    return room ? `${room.name} (${id})` : id;
  };

  return (
    <section aria-labelledby="reservations-heading">
      <h2 id="reservations-heading">Reservations</h2>
      <form onSubmit={submit}>
        <label>
          Reservations date
          <input
            placeholder="YYYY-MM-DD"
            value={date}
            onChange={(e) => setDate(e.target.value)}
          />
        </label>
        <button type="submit">Show reservations</button>
      </form>
      {shownDate !== null && reservations.length > 0 && (
        <table>
          <caption>Reservations on {shownDate}</caption>
          <thead>
            <tr>
              <th scope="col">Room</th>
              <th scope="col">Start</th>
              <th scope="col">End</th>
              <th scope="col">Title</th>
              <th scope="col">Attendees</th>
              <th scope="col">Status</th>
              <th scope="col">Action</th>
            </tr>
          </thead>
          <tbody>
            {reservations.map((r) => (
              <tr key={r.id}>
                <td>{roomLabel(r.room_id)}</td>
                <td>{r.start}</td>
                <td>{r.end}</td>
                <td>{r.title}</td>
                <td>{r.attendees}</td>
                <td>{r.status}</td>
                <td>
                  {r.status === "active" && (
                    <>
                      <button
                        type="button"
                        aria-label={`Reschedule ${r.title}`}
                        onClick={() => startReschedule(r)}
                      >
                        Reschedule
                      </button>{" "}
                      <button
                        type="button"
                        aria-label={`Cancel ${r.title}`}
                        onClick={() => void cancel(r)}
                      >
                        Cancel
                      </button>
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {moving && (
        <form onSubmit={(e) => void confirmReschedule(e)}>
          <p>Rescheduling {moving.title}.</p>
          <label>
            New date
            <input
              ref={newDateRef}
              placeholder="YYYY-MM-DD"
              value={change.date}
              onChange={(e) => setChange({ ...change, date: e.target.value })}
            />
          </label>
          <label>
            New start time
            <input
              placeholder="HH:MM"
              value={change.start}
              onChange={(e) => setChange({ ...change, start: e.target.value })}
            />
          </label>
          <label>
            New end time
            <input
              placeholder="HH:MM"
              value={change.end}
              onChange={(e) => setChange({ ...change, end: e.target.value })}
            />
          </label>
          <button type="submit">Confirm reschedule</button>
        </form>
      )}
    </section>
  );
}
