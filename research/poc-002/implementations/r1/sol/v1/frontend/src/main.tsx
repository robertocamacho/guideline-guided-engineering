import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

type Room = { id: string; name: string; capacity: number };
type Reservation = {
  id: string;
  room_id: string;
  date: string;
  start: string;
  end: string;
  title: string;
  attendees: number;
  status: "active" | "cancelled";
};
type Search = { date: string; start: string; end: string; attendees: string };
type Result = Omit<Search, "attendees"> & { attendees: number; rooms: Room[] };
type Interval = { start: string; end: string };
const weekdays = [
  "monday",
  "tuesday",
  "wednesday",
  "thursday",
  "friday",
  "saturday",
  "sunday",
] as const;
type Schedule = {
  room_id: string;
  weekly: Record<(typeof weekdays)[number], Interval[]>;
};
type Exception = { date: string; intervals: Interval[] };
const initialDate = "2027-03-15";

async function api<T>(
  path: string,
  value?: object,
  method = "POST",
): Promise<T> {
  const response = await fetch(
    `/api${path}`,
    value === undefined
      ? undefined
      : {
          method,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(value),
        },
  );
  const data = await response.json();
  if (!response.ok)
    throw new Error(
      data.error?.message || "The request could not be completed.",
    );
  return data as T;
}
function searchPath(search: Search | Result) {
  return (
    "/availability?" +
    new URLSearchParams({
      date: search.date,
      start: search.start,
      end: search.end,
      attendees: String(search.attendees),
    })
  );
}
function day(value: string) {
  return new Intl.DateTimeFormat("en", {
    month: "short",
    day: "numeric",
    year: "numeric",
    timeZone: "America/Lima",
  }).format(new Date(`${value}T12:00:00-05:00`));
}
function Arrow() {
  return <span aria-hidden="true">↗</span>;
}
function openingText(intervals: Interval[]) {
  return intervals.length
    ? intervals.map((item) => `${item.start}–${item.end}`).join(", ")
    : "Closed";
}
function parseOpening(value: string): Interval[] {
  if (!value.trim()) return [];
  return value.split(",").map((part) => {
    const match = /^\s*(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})\s*$/.exec(part);
    if (!match)
      throw new Error(
        "Exception opening must use HH:MM-HH:MM intervals separated by commas, or be empty for closed.",
      );
    return { start: match[1], end: match[2] };
  });
}

function App() {
  const [rooms, setRooms] = useState<Room[]>([]);
  const [roomForm, setRoomForm] = useState({ id: "", name: "", capacity: "8" });
  const [search, setSearch] = useState<Search>({
    date: initialDate,
    start: "09:00",
    end: "10:00",
    attendees: "4",
  });
  const [results, setResults] = useState<Result | null>(null);
  const [selected, setSelected] = useState<Room | null>(null);
  const [title, setTitle] = useState("");
  const titleInput = useRef<HTMLInputElement>(null);
  const [reservationsDate, setReservationsDate] = useState(initialDate);
  const [shownDate, setShownDate] = useState(initialDate);
  const [reservations, setReservations] = useState<Reservation[] | null>(null);
  const [busy, setBusy] = useState(true);
  const [feedback, setFeedback] = useState("Loading");
  const [error, setError] = useState("");
  const [scheduleRoom, setScheduleRoom] = useState("");
  const [schedule, setSchedule] = useState<Schedule | null>(null);
  const [exceptions, setExceptions] = useState<Exception[]>([]);
  const [exceptionDate, setExceptionDate] = useState(initialDate);
  const [exceptionOpening, setExceptionOpening] = useState("");
  const [editing, setEditing] = useState<Reservation | null>(null);
  const [newTime, setNewTime] = useState({
    date: initialDate,
    start: "09:00",
    end: "10:00",
  });
  const newDateInput = useRef<HTMLInputElement>(null);
  const chosenScheduleRoom = scheduleRoom || rooms[0]?.id || "";

  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError("");
    setFeedback("Loading");
    try {
      await action();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "The request could not be completed.",
      );
      setFeedback("");
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    void run(async () => {
      const [roomData, reservationData] = await Promise.all([
        api<{ rooms: Room[] }>("/rooms"),
        api<{ reservations: Reservation[] }>(
          `/reservations?date=${initialDate}`,
        ),
      ]);
      setRooms(roomData.rooms);
      setReservations(reservationData.reservations);
      setFeedback("Ready to plan your next meeting.");
    });
  }, []);
  useEffect(() => {
    if (selected) titleInput.current?.focus();
  }, [selected]);
  useEffect(() => {
    if (editing) newDateInput.current?.focus();
  }, [editing]);

  function updateSearch(field: keyof Search, value: string) {
    setSearch((current) => ({ ...current, [field]: value }));
    setResults(null);
    setSelected(null);
    setTitle("");
  }
  function chooseRoom(room: Room) {
    setSelected(room);
    setTitle("");
  }

  return (
    <>
      <header className="site-header">
        <a className="brand" href="#top" aria-label="Office rooms home">
          <span className="brand-icon" aria-hidden="true">
            <i />
            <i />
            <i />
            <i />
          </span>
          office<span className="brand-light">rooms</span>
        </a>
        <nav aria-label="Page sections">
          <a href="#find">Find a room</a>
          <a href="#reservations">Reservations</a>
          <a href="#rooms">Rooms</a>
        </nav>
        <span className="office-tag">
          <span className="dot" /> Lima office
        </span>
      </header>
      <main id="top">
        <section className="intro" aria-labelledby="page-title">
          <div>
            <p className="eyebrow">SPACE TO COME TOGETHER</p>
            <h1 id="page-title">
              Good meetings start
              <br />
              with the right room.
            </h1>
            <p className="intro-copy">
              Find a space, bring your people, and make it happen.
            </p>
          </div>
          <div className="office-note">
            <span className="clock-icon" aria-hidden="true">
              ◷
            </span>
            <div>
              <strong>Room-specific hours</strong>
              <span>Check schedules below</span>
              <small>America/Lima · UTC−05:00</small>
            </div>
          </div>
        </section>
        <div className={`feedback ${error ? "has-error" : ""}`}>
          <div role="status" aria-live="polite" aria-atomic="true">
            {busy ? "Loading…" : feedback}
          </div>
          {error && <div role="alert">{error}</div>}
        </div>

        <section
          id="find"
          className="panel find-panel"
          aria-labelledby="find-title"
        >
          <div className="section-heading">
            <div>
              <p className="eyebrow">01 / PLAN A MEETING</p>
              <h2 id="find-title">Find a room</h2>
            </div>
            <span className="quiet">15-minute slots · Up to 4 hours</span>
          </div>
          <form
            className="search-form"
            onSubmit={(event) => {
              event.preventDefault();
              void run(async () => {
                const found = await api<Result>(searchPath(search));
                setResults(found);
                setSelected(null);
                setFeedback(
                  found.rooms.length
                    ? `${found.rooms.length} rooms available.`
                    : "No rooms available for this time and group size.",
                );
              });
            }}
          >
            <label>
              Date
              <input
                type="date"
                min="2000-01-01"
                max="2099-12-31"
                required
                value={search.date}
                onChange={(e) => updateSearch("date", e.target.value)}
              />
            </label>
            <label>
              Start time
              <input
                type="time"
                min="06:00"
                max="21:45"
                step="900"
                required
                value={search.start}
                onChange={(e) => updateSearch("start", e.target.value)}
              />
            </label>
            <label>
              End time
              <input
                type="time"
                min="06:15"
                max="22:00"
                step="900"
                required
                value={search.end}
                onChange={(e) => updateSearch("end", e.target.value)}
              />
            </label>
            <label>
              Attendees
              <input
                type="number"
                min="1"
                step="1"
                required
                value={search.attendees}
                onChange={(e) => updateSearch("attendees", e.target.value)}
              />
            </label>
            <button className="primary" disabled={busy} type="submit">
              Find rooms <Arrow />
            </button>
          </form>
          {results === null ? (
            <div className="search-placeholder">
              <span aria-hidden="true">⌕</span>
              <p>
                A space for every conversation.
                <small>
                  Choose a date and time to see which rooms are free.
                </small>
              </p>
            </div>
          ) : (
            <div className="search-content">
              <div className="available-list">
                <div className="results-caption">
                  <h3>Available spaces</h3>
                  <span>
                    {day(results.date)} · {results.start}–{results.end}
                  </span>
                </div>
                {results.rooms.length > 0 ? (
                  <div className="table-scroll" tabIndex={0}>
                    <table>
                      <caption className="sr-only">Available rooms</caption>
                      <thead>
                        <tr>
                          <th>Room</th>
                          <th>Capacity</th>
                          <th>
                            <span className="sr-only">Book a room</span>
                          </th>
                        </tr>
                      </thead>
                      <tbody>
                        {results.rooms.map((room) => (
                          <tr
                            key={room.id}
                            className={
                              selected?.id === room.id ? "selected-row" : ""
                            }
                          >
                            <td>
                              <strong>{room.name}</strong>
                              <small>{room.id}</small>
                            </td>
                            <td>
                              <span className="people-icon" aria-hidden="true">
                                ♧
                              </span>{" "}
                              {room.capacity} people
                            </td>
                            <td>
                              <button
                                type="button"
                                className="outline small"
                                disabled={busy}
                                aria-label={`Book ${room.name}`}
                                onClick={() => chooseRoom(room)}
                              >
                                Book <Arrow />
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="empty">
                    No rooms available. Try another time or fewer attendees.
                  </p>
                )}
              </div>
              {selected && (
                <form
                  className="booking-card"
                  onSubmit={(event) => {
                    event.preventDefault();
                    const bookedRoom = selected;
                    const bookingSearch = results;
                    void run(async () => {
                      await api<Reservation>("/reservations", {
                        room_id: bookedRoom.id,
                        date: bookingSearch.date,
                        start: bookingSearch.start,
                        end: bookingSearch.end,
                        attendees: bookingSearch.attendees,
                        title,
                      });
                      setSelected(null);
                      setTitle("");
                      setFeedback(
                        `Booked ${bookedRoom.name}. Your room is reserved.`,
                      );
                      const [available, listed] = await Promise.all([
                        api<Result>(searchPath(bookingSearch)),
                        api<{ reservations: Reservation[] }>(
                          `/reservations?date=${bookingSearch.date}`,
                        ),
                      ]);
                      setResults(available);
                      setReservations(listed.reservations);
                      setReservationsDate(bookingSearch.date);
                      setShownDate(bookingSearch.date);
                    });
                  }}
                >
                  <p className="eyebrow">YOUR MEETING</p>
                  <h3>{selected.name}</h3>
                  <p>
                    {day(results.date)}
                    <br />
                    {results.start}–{results.end} · {results.attendees}{" "}
                    attendees
                  </p>
                  <label>
                    Title
                    <input
                      ref={titleInput}
                      required
                      maxLength={120}
                      value={title}
                      placeholder="What’s on the agenda?"
                      onChange={(e) => setTitle(e.target.value)}
                    />
                  </label>
                  <button className="primary" disabled={busy} type="submit">
                    Confirm booking <Arrow />
                  </button>
                  <button
                    className="text-button"
                    type="button"
                    disabled={busy}
                    onClick={() => setSelected(null)}
                  >
                    Dismiss
                  </button>
                </form>
              )}
            </div>
          )}
        </section>

        <section
          id="reservations"
          className="panel"
          aria-labelledby="reservations-title"
        >
          <div className="section-heading">
            <div>
              <p className="eyebrow">02 / THE DAILY LINEUP</p>
              <h2 id="reservations-title">Reservations</h2>
            </div>
            <span className="count">
              {reservations?.filter((item) => item.status === "active")
                .length ?? "—"}{" "}
              active
            </span>
          </div>
          <form
            className="reservation-filter"
            onSubmit={(event) => {
              event.preventDefault();
              const requestedDate = reservationsDate;
              void run(async () => {
                const data = await api<{ reservations: Reservation[] }>(
                  `/reservations?date=${requestedDate}`,
                );
                setReservations(data.reservations);
                setShownDate(requestedDate);
                setEditing(null);
                setFeedback(
                  data.reservations.length
                    ? `Showing reservations for ${day(requestedDate)}.`
                    : "No reservations for this date.",
                );
              });
            }}
          >
            <label>
              Reservations date
              <input
                type="date"
                required
                min="2000-01-01"
                max="2099-12-31"
                value={reservationsDate}
                onChange={(e) => setReservationsDate(e.target.value)}
              />
            </label>
            <button type="submit" className="outline" disabled={busy}>
              Show reservations
            </button>
            <p>All times are local to the Lima office.</p>
          </form>
          <div className="table-scroll" tabIndex={0}>
            <table className="reservation-table">
              <caption>Schedule for {day(shownDate)}</caption>
              <thead>
                <tr>
                  <th>Room</th>
                  <th>Date</th>
                  <th>Start</th>
                  <th>End</th>
                  <th>Title</th>
                  <th>Attendees</th>
                  <th>Status</th>
                  <th>
                    <span className="sr-only">Actions</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {reservations?.map((item) => (
                  <tr key={item.id}>
                    <td>
                      <strong>
                        {rooms.find((room) => room.id === item.room_id)?.name ??
                          item.room_id}
                      </strong>
                    </td>
                    <td>{item.date}</td>
                    <td className="time-cell">{item.start}</td>
                    <td className="time-cell">{item.end}</td>
                    <td>{item.title}</td>
                    <td>{item.attendees}</td>
                    <td>
                      <span className={`badge ${item.status}`}>
                        <span aria-hidden="true" />
                        {item.status}
                      </span>
                    </td>
                    <td>
                      {item.status === "active" && (
                        <div className="row-actions">
                          <button
                            type="button"
                            className="outline small"
                            disabled={busy}
                            aria-label={`Reschedule ${item.title}`}
                            onClick={() => {
                              setEditing(item);
                              setNewTime({
                                date: item.date,
                                start: item.start,
                                end: item.end,
                              });
                            }}
                          >
                            Reschedule
                          </button>
                          <button
                            type="button"
                            className="cancel-button"
                            disabled={busy}
                            aria-label={`Cancel ${item.title}`}
                            onClick={() => {
                              void run(async () => {
                                const cancelled = await api<Reservation>(
                                  `/reservations/${encodeURIComponent(item.id)}/cancel`,
                                  {},
                                );
                                setReservations(
                                  (current) =>
                                    current?.map((value) =>
                                      value.id === cancelled.id
                                        ? cancelled
                                        : value,
                                    ) ?? null,
                                );
                                if (editing?.id === item.id) setEditing(null);
                                setFeedback(
                                  `Cancelled ${cancelled.title}. The room is available again.`,
                                );
                                if (results && results.date === item.date)
                                  setResults(
                                    await api<Result>(searchPath(results)),
                                  );
                              });
                            }}
                          >
                            Cancel
                          </button>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {editing && (
            <form
              className="edit-form"
              onSubmit={(event) => {
                event.preventDefault();
                const reservation = editing;
                void run(async () => {
                  const updated = await api<Reservation>(
                    `/reservations/${encodeURIComponent(reservation.id)}`,
                    newTime,
                    "PATCH",
                  );
                  const listed = await api<{ reservations: Reservation[] }>(
                    `/reservations?date=${updated.date}`,
                  );
                  setReservations(listed.reservations);
                  setReservationsDate(updated.date);
                  setShownDate(updated.date);
                  setEditing(null);
                  if (results)
                    setResults(await api<Result>(searchPath(results)));
                  setFeedback(
                    `Rescheduled ${updated.title} to ${updated.date}, ${updated.start}–${updated.end}.`,
                  );
                });
              }}
            >
              <h3>Reschedule {editing.title}</h3>
              <div className="edit-fields">
                <label>
                  New date
                  <input
                    ref={newDateInput}
                    type="date"
                    min="2000-01-01"
                    max="2099-12-31"
                    required
                    value={newTime.date}
                    onChange={(e) =>
                      setNewTime({ ...newTime, date: e.target.value })
                    }
                  />
                </label>
                <label>
                  New start time
                  <input
                    type="time"
                    min="06:00"
                    max="21:45"
                    step="900"
                    required
                    value={newTime.start}
                    onChange={(e) =>
                      setNewTime({ ...newTime, start: e.target.value })
                    }
                  />
                </label>
                <label>
                  New end time
                  <input
                    type="time"
                    min="06:15"
                    max="22:00"
                    step="900"
                    required
                    value={newTime.end}
                    onChange={(e) =>
                      setNewTime({ ...newTime, end: e.target.value })
                    }
                  />
                </label>
                <button type="submit" className="primary" disabled={busy}>
                  Confirm reschedule
                </button>
                <button
                  type="button"
                  className="outline"
                  disabled={busy}
                  onClick={() => setEditing(null)}
                >
                  Dismiss reschedule
                </button>
              </div>
            </form>
          )}
          {reservations?.length === 0 && (
            <p className="empty">
              No reservations for this date. A clear day ahead.
            </p>
          )}
        </section>

        <section id="rooms" className="panel" aria-labelledby="rooms-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">03 / OUR SPACES</p>
              <h2 id="rooms-title">Rooms</h2>
            </div>
            <span className="count">{rooms.length} registered</span>
          </div>
          <div className="rooms-layout">
            <div className="table-scroll" tabIndex={0}>
              <table>
                <caption className="sr-only">Registered rooms</caption>
                <thead>
                  <tr>
                    <th>Room ID</th>
                    <th>Name</th>
                    <th>Capacity</th>
                  </tr>
                </thead>
                <tbody>
                  {rooms.map((room) => (
                    <tr key={room.id}>
                      <td className="room-id">{room.id}</td>
                      <td>
                        <strong>{room.name}</strong>
                      </td>
                      <td>{room.capacity} people</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {!busy && rooms.length === 0 && (
                <p className="empty">No rooms registered yet.</p>
              )}
            </div>
            <form
              className="register-form"
              onSubmit={(event) => {
                event.preventDefault();
                void run(async () => {
                  const room = await api<Room>("/rooms", {
                    ...roomForm,
                    capacity: Number(roomForm.capacity),
                  });
                  setRooms((current) =>
                    [...current, room].sort((a, b) =>
                      a.id < b.id ? -1 : a.id > b.id ? 1 : 0,
                    ),
                  );
                  setRoomForm({ id: "", name: "", capacity: "8" });
                  setFeedback(`Registered ${room.name}. Ready for meetings.`);
                });
              }}
            >
              <h3>Add a new space</h3>
              <p>Room details are permanent once registered.</p>
              <label>
                Room ID
                <input
                  required
                  minLength={2}
                  maxLength={32}
                  pattern="[a-z0-9]+(-[a-z0-9]+)*"
                  placeholder="e.g. colca"
                  value={roomForm.id}
                  onChange={(e) =>
                    setRoomForm({ ...roomForm, id: e.target.value })
                  }
                  aria-describedby="room-id-help"
                />
              </label>
              <small id="room-id-help">
                2–32 lowercase letters or digits; single hyphens allowed.
              </small>
              <label>
                Name
                <input
                  required
                  maxLength={80}
                  placeholder="e.g. Colca"
                  value={roomForm.name}
                  onChange={(e) =>
                    setRoomForm({ ...roomForm, name: e.target.value })
                  }
                />
              </label>
              <label>
                Capacity
                <input
                  required
                  type="number"
                  min="1"
                  max="200"
                  step="1"
                  value={roomForm.capacity}
                  onChange={(e) =>
                    setRoomForm({ ...roomForm, capacity: e.target.value })
                  }
                />
              </label>
              <button className="outline" disabled={busy} type="submit">
                Register room <span aria-hidden="true">+</span>
              </button>
            </form>
          </div>
        </section>
        <section
          id="schedule"
          className="panel"
          aria-labelledby="schedule-title"
        >
          <div className="section-heading">
            <div>
              <p className="eyebrow">04 / OPENING HOURS</p>
              <h2 id="schedule-title">Room schedule</h2>
            </div>
            <span className="quiet">Weekly hours & calendar exceptions</span>
          </div>
          <form
            className="reservation-filter"
            onSubmit={(event) => {
              event.preventDefault();
              const room = chosenScheduleRoom;
              void run(async () => {
                const [weekly, calendar] = await Promise.all([
                  api<Schedule>(`/rooms/${room}/schedule`),
                  api<{ exceptions: Exception[] }>(`/rooms/${room}/exceptions`),
                ]);
                setSchedule(weekly);
                setExceptions(calendar.exceptions);
                setFeedback(
                  `Showing schedule for ${rooms.find((item) => item.id === room)?.name}.`,
                );
              });
            }}
          >
            <label>
              Schedule room
              <select
                aria-label="Schedule room"
                required
                disabled={busy}
                value={chosenScheduleRoom}
                onChange={(e) => {
                  setScheduleRoom(e.target.value);
                  setSchedule(null);
                  setExceptions([]);
                }}
              >
                {rooms.map((room) => (
                  <option key={room.id} value={room.id}>
                    {room.name}
                  </option>
                ))}
              </select>
            </label>
            <button
              type="submit"
              className="outline"
              disabled={busy || !chosenScheduleRoom}
            >
              Show schedule
            </button>
          </form>
          {schedule && (
            <div className="table-scroll" tabIndex={0}>
              <table>
                <caption className="sr-only">Weekly opening hours</caption>
                <thead>
                  <tr>
                    <th>Weekday</th>
                    <th>Opening intervals</th>
                  </tr>
                </thead>
                <tbody>
                  {weekdays.map((weekday) => (
                    <tr key={weekday}>
                      <th scope="row" className="weekday">
                        {weekday}
                      </th>
                      <td>{openingText(schedule.weekly[weekday])}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <form
            className="edit-form"
            onSubmit={(event) => {
              event.preventDefault();
              const room = chosenScheduleRoom;
              void run(async () => {
                await api<Exception>(
                  `/rooms/${room}/exceptions/${exceptionDate}`,
                  { intervals: parseOpening(exceptionOpening) },
                  "PUT",
                );
                const calendar = await api<{ exceptions: Exception[] }>(
                  `/rooms/${room}/exceptions`,
                );
                setExceptions(calendar.exceptions);
                if (results) setResults(await api<Result>(searchPath(results)));
                setFeedback(`Saved exception for ${exceptionDate}.`);
              });
            }}
          >
            <h3>Calendar exceptions</h3>
            <p className="form-hint" id="exception-help">
              Override weekly hours for one date. Leave opening empty to close
              the room.
            </p>
            <div className="edit-fields">
              <label>
                Exception date
                <input
                  type="date"
                  min="2000-01-01"
                  max="2099-12-31"
                  required
                  value={exceptionDate}
                  onChange={(e) => setExceptionDate(e.target.value)}
                />
              </label>
              <label className="opening-field">
                Exception opening
                <input
                  type="text"
                  placeholder="09:00-12:00, 14:00-18:00"
                  aria-describedby="exception-help"
                  value={exceptionOpening}
                  onChange={(e) => setExceptionOpening(e.target.value)}
                />
              </label>
              <button
                type="submit"
                className="primary"
                disabled={busy || !chosenScheduleRoom}
              >
                Save exception
              </button>
            </div>
          </form>
          {exceptions.length > 0 && (
            <div className="table-scroll" tabIndex={0}>
              <table>
                <caption className="sr-only">Calendar exceptions</caption>
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Opening intervals</th>
                  </tr>
                </thead>
                <tbody>
                  {exceptions.map((item) => (
                    <tr key={item.date}>
                      <td>{item.date}</td>
                      <td>{openingText(item.intervals)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
        <footer>
          <span className="footer-brand">office rooms</span>
          <span>More space for good work.</span>
          <a href="#top">Back to top ↑</a>
        </footer>
      </main>
    </>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
