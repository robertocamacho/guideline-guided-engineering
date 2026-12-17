import { useState, type FormEvent } from "react";
import {
  api,
  searchPath,
  type Reservation,
  type Room,
  type Search,
} from "./api";
import {
  DateInput,
  Feedback,
  Field,
  SectionTitle,
  textField,
  useFeedback,
} from "./shared";

interface Results {
  query: Search;
  rooms: Room[];
}

export function FindRooms() {
  const [results, setResults] = useState<Results | null>(null);
  const [selected, setSelected] = useState<Room | null>(null);
  const feedback = useFeedback();

  function find(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const query: Search = {
      date: textField(form, "date"),
      start: textField(form, "start"),
      end: textField(form, "end"),
      attendees: Number(form.get("attendees")),
    };
    setSelected(null);
    setResults(null);
    void feedback.run(async () => {
      const response = await api<{ rooms: Room[] }>(searchPath(query));
      setResults({ query, rooms: response.rooms });
      return response.rooms.length
        ? `${response.rooms.length} rooms available`
        : "No rooms available for this time and group size.";
    });
  }

  function book(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selected || !results) return;
    const form = new FormData(event.currentTarget);
    const room = selected;
    const snapshot = results;
    void feedback.run(async () => {
      await api<Reservation>("/reservations", {
        ...snapshot.query,
        room_id: room.id,
        title: textField(form, "title"),
      });
      setSelected(null);
      setResults({
        ...snapshot,
        rooms: snapshot.rooms.filter((item) => item.id !== room.id),
      });
      return `Booked ${room.name} on ${snapshot.query.date}, ${snapshot.query.start}–${snapshot.query.end}.`;
    });
  }

  return (
    <section
      id="find"
      className="panel find-panel"
      aria-labelledby="find-heading"
    >
      <SectionTitle
        number="01"
        title="Find a room"
        description="A little space for your next big idea."
      />
      <h3 id="find-heading" className="sr-only">
        Find an available meeting room
      </h3>
      <form onSubmit={find} className="search-form">
        <Field label="Date">
          <DateInput name="date" />
        </Field>
        <Field label="Start time">
          <input
            type="time"
            name="start"
            defaultValue="09:00"
            step="900"
            min="06:00"
            max="21:45"
            required
          />
        </Field>
        <Field label="End time">
          <input
            type="time"
            name="end"
            defaultValue="10:00"
            step="900"
            min="06:15"
            max="22:00"
            required
          />
        </Field>
        <Field label="Attendees">
          <input
            type="number"
            name="attendees"
            min="1"
            step="1"
            defaultValue="4"
            required
          />
        </Field>
        <button className="primary" disabled={feedback.pending}>
          Find rooms <span aria-hidden="true">↗</span>
        </button>
      </form>
      <p className="hint">
        Opening hours vary by room and date · 15-minute steps · Up to 4 hours
      </p>
      <Feedback {...feedback} />
      {results && results.rooms.length > 0 && (
        <div className="results">
          <div className="results-heading">
            <h3>Available spaces</h3>
            <span>
              {results.query.date} · {results.query.start}–{results.query.end}
            </span>
          </div>
          <div className="table-scroll">
            <table>
              <caption className="sr-only">Available rooms</caption>
              <thead>
                <tr>
                  <th>Room</th>
                  <th>Capacity</th>
                  <th>
                    <span className="sr-only">Action</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {results.rooms.map((room) => (
                  <tr key={room.id}>
                    <td>
                      <strong>{room.name}</strong>
                      <small>{room.id}</small>
                    </td>
                    <td>{room.capacity} people</td>
                    <td className="action-cell">
                      <button
                        type="button"
                        className="secondary"
                        aria-label={`Book ${room.name}`}
                        disabled={feedback.pending}
                        onClick={() => setSelected(room)}
                      >
                        Book <span aria-hidden="true">→</span>
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
      {selected && results && (
        <form
          className="booking-form"
          onSubmit={book}
          aria-label="Confirm your booking"
        >
          <div className="booking-summary">
            <span className="eyebrow">YOUR SELECTED SPACE</span>
            <h3>{selected.name}</h3>
            <p>
              {results.query.date} · {results.query.start}–{results.query.end} ·{" "}
              {results.query.attendees} attendees
            </p>
          </div>
          <Field label="Title">
            <input
              name="title"
              maxLength={120}
              required
              autoFocus
              placeholder="What’s the meeting about?"
            />
          </Field>
          <div className="button-row">
            <button className="primary" disabled={feedback.pending}>
              Confirm booking
            </button>
            <button
              className="text-button"
              type="button"
              disabled={feedback.pending}
              onClick={() => setSelected(null)}
            >
              Dismiss
            </button>
          </div>
        </form>
      )}
    </section>
  );
}
