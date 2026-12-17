import { useRef, useState } from "react";
import type { FormEvent } from "react";
import { createReservation, findRooms } from "./api";
import type { Feedback } from "./feedback";
import type { Room, Search } from "./types";

interface Props {
  feedback: Feedback;
  onBooked: () => Promise<void>;
}

interface Results {
  search: Search;
  rooms: Room[];
}

const EMPTY: Search = { date: "", start: "", end: "", attendees: "" };

export function FindPanel({ feedback, onBooked }: Props) {
  const [form, setForm] = useState<Search>(EMPTY);
  const [results, setResults] = useState<Results | null>(null);
  const [booking, setBooking] = useState<Room | null>(null);
  const [title, setTitle] = useState("");
  const titleRef = useRef<HTMLInputElement>(null);

  const field = (key: keyof Search) => ({
    value: form[key],
    onChange: (e: { target: { value: string } }) =>
      setForm({ ...form, [key]: e.target.value }),
  });

  async function search(criteria: Search) {
    const rooms = await feedback.run(() => findRooms(criteria));
    if (!rooms) return;
    setResults({ search: criteria, rooms });
    setBooking(null);
    feedback.say(
      rooms.length === 0
        ? "No rooms available for that time."
        : `${rooms.length} available room${rooms.length === 1 ? "" : "s"} found.`,
    );
  }

  function submitSearch(event: FormEvent) {
    event.preventDefault();
    void search({ ...form });
  }

  function choose(room: Room) {
    setBooking(room);
    setTitle("");
    setTimeout(() => titleRef.current?.focus(), 0);
  }

  async function confirm(event: FormEvent) {
    event.preventDefault();
    if (!results || !booking) return;
    const { date, start, end, attendees } = results.search;
    const made = await feedback.run(() =>
      createReservation({
        room_id: booking.id,
        date,
        start,
        end,
        title,
        attendees: Number(attendees),
      }),
    );
    if (!made) return;
    setBooking(null);
    setTitle("");
    await search(results.search);
    await onBooked();
    feedback.say(`Booked ${booking.name} on ${date} from ${start} to ${end}.`);
  }

  return (
    <section aria-labelledby="find-heading">
      <h2 id="find-heading">Find a room</h2>
      <form onSubmit={submitSearch}>
        <label>
          Date
          <input placeholder="YYYY-MM-DD" {...field("date")} />
        </label>
        <label>
          Start time
          <input placeholder="HH:MM" {...field("start")} />
        </label>
        <label>
          End time
          <input placeholder="HH:MM" {...field("end")} />
        </label>
        <label>
          Attendees
          <input inputMode="numeric" {...field("attendees")} />
        </label>
        <button type="submit">Find rooms</button>
      </form>
      {results && results.rooms.length > 0 && (
        <ResultsTable rooms={results.rooms} onBook={choose} />
      )}
      {booking && (
        <form onSubmit={(e) => void confirm(e)}>
          <p>
            Booking {booking.name} on {results?.search.date} from{" "}
            {results?.search.start} to {results?.search.end}.
          </p>
          <label>
            Title
            <input
              ref={titleRef}
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
          </label>
          <button type="submit">Confirm booking</button>
        </form>
      )}
    </section>
  );
}

function ResultsTable(props: { rooms: Room[]; onBook: (room: Room) => void }) {
  return (
    <table>
      <caption>Available rooms</caption>
      <thead>
        <tr>
          <th scope="col">Room</th>
          <th scope="col">Capacity</th>
          <th scope="col">Action</th>
        </tr>
      </thead>
      <tbody>
        {props.rooms.map((room) => (
          <tr key={room.id}>
            <td>{room.name}</td>
            <td>{room.capacity}</td>
            <td>
              <button
                type="button"
                aria-label={`Book ${room.name}`}
                onClick={() => props.onBook(room)}
              >
                Book
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
