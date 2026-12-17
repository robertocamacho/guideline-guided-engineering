import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import {
  api,
  numberOrRaw,
  parseOpening,
  WEEKDAYS,
  type Interval,
  type Reservation,
  type Room,
  type Schedule,
  type ScheduleException,
} from "./api";
import { FeedbackProvider, useFeedback } from "./feedback";

function RoomsSection({ rooms, onRegistered }: { rooms: Room[]; onRegistered: () => void }) {
  const { run, say, errorField } = useFeedback();
  const [id, setId] = useState("");
  const [name, setName] = useState("");
  const [capacity, setCapacity] = useState("");

  async function submit(e: FormEvent) {
    e.preventDefault();
    const created = await run(() => api.createRoom({ id, name, capacity: numberOrRaw(capacity) }));
    if (created) {
      setId("");
      setName("");
      setCapacity("");
      onRegistered();
      say(`Registered room ${created.name}.`);
    }
  }

  return (
    <section aria-labelledby="rooms-h">
      <h2 id="rooms-h">Rooms</h2>
      <table>
        <caption className="sr-only">Registered rooms</caption>
        <thead>
          <tr>
            <th scope="col">ID</th>
            <th scope="col">Name</th>
            <th scope="col">Capacity</th>
          </tr>
        </thead>
        <tbody>
          {rooms.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.name}</td>
              <td>{r.capacity}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <form onSubmit={submit} noValidate>
        <div className="field">
          <label htmlFor="room-id">Room ID</label>
          <input id="room-id" value={id} onChange={(e) => setId(e.target.value)} aria-invalid={errorField === "id" || undefined} autoComplete="off" />
        </div>
        <div className="field">
          <label htmlFor="room-name">Name</label>
          <input id="room-name" value={name} onChange={(e) => setName(e.target.value)} aria-invalid={errorField === "name" || undefined} autoComplete="off" />
        </div>
        <div className="field">
          <label htmlFor="room-capacity">Capacity</label>
          <input id="room-capacity" type="number" inputMode="numeric" value={capacity} onChange={(e) => setCapacity(e.target.value)} aria-invalid={errorField === "capacity" || undefined} />
        </div>
        <button type="submit">Register room</button>
      </form>
    </section>
  );
}

interface Search {
  date: string;
  start: string;
  end: string;
  attendees: string;
}

function FindSection({ onBooked }: { onBooked: (r: Reservation) => void }) {
  const { run, say, errorField } = useFeedback();
  const [date, setDate] = useState("");
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const [attendees, setAttendees] = useState("");
  const [searched, setSearched] = useState<Search | null>(null);
  const [results, setResults] = useState<Room[] | null>(null);
  const [selected, setSelected] = useState<Room | null>(null);
  const [title, setTitle] = useState("");
  const titleRef = useRef<HTMLInputElement>(null);
  const seq = useRef(0);

  useEffect(() => {
    if (selected) titleRef.current?.focus();
  }, [selected]);

  async function find(e: FormEvent) {
    e.preventDefault();
    const query = { date, start, end, attendees };
    const mine = ++seq.current;
    setSelected(null);
    setTitle("");
    const rooms = await run(() => api.availability(query));
    if (mine !== seq.current || !rooms) return;
    setSearched(query);
    setResults(rooms);
    if (rooms.length === 0) say("No rooms are available for this time.");
  }

  async function confirm(e: FormEvent) {
    e.preventDefault();
    if (!selected || !searched) return;
    const room = selected;
    const reservation = await run(() =>
      api.createReservation({
        room_id: room.id,
        date: searched.date,
        start: searched.start,
        end: searched.end,
        title,
        attendees: numberOrRaw(searched.attendees),
      }),
    );
    if (reservation) {
      setSelected(null);
      setTitle("");
      setResults((rs) => (rs ? rs.filter((r) => r.id !== room.id) : rs));
      onBooked(reservation);
      say(`Booked ${room.name} on ${reservation.date} from ${reservation.start} to ${reservation.end}: ${reservation.title}.`);
    }
  }

  const hasResults = results !== null && results.length > 0;

  return (
    <section aria-labelledby="find-h">
      <h2 id="find-h">Find a room</h2>
      <form onSubmit={find} noValidate>
        <div className="field">
          <label htmlFor="find-date">Date</label>
          <input id="find-date" type="date" value={date} onChange={(e) => setDate(e.target.value)} aria-invalid={errorField === "date" || undefined} />
        </div>
        <div className="field">
          <label htmlFor="find-start">Start time</label>
          <input id="find-start" type="time" step={900} value={start} onChange={(e) => setStart(e.target.value)} aria-invalid={errorField === "start" || undefined} />
        </div>
        <div className="field">
          <label htmlFor="find-end">End time</label>
          <input id="find-end" type="time" step={900} value={end} onChange={(e) => setEnd(e.target.value)} aria-invalid={errorField === "end" || undefined} />
        </div>
        <div className="field">
          <label htmlFor="find-attendees">Attendees</label>
          <input id="find-attendees" type="number" inputMode="numeric" value={attendees} onChange={(e) => setAttendees(e.target.value)} aria-invalid={errorField === "attendees" || undefined} />
        </div>
        <button type="submit">Find rooms</button>
      </form>
      {hasResults && searched && (
        <>
          <table>
            <caption className="sr-only">Available rooms</caption>
            <thead>
              <tr>
                <th scope="col">Room</th>
                <th scope="col">Capacity</th>
                <th scope="col">Action</th>
              </tr>
            </thead>
            <tbody>
              {results!.map((r) => (
                <tr key={r.id} aria-selected={selected?.id === r.id || undefined}>
                  <td>{r.name}</td>
                  <td>{r.capacity}</td>
                  <td>
                    <button type="button" aria-label={`Book ${r.name}`} onClick={() => { setSelected(r); setTitle(""); }}>
                      Book
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
      {selected && searched && (
        <form onSubmit={confirm} noValidate className="booking" onKeyDown={(e) => { if (e.key === "Escape") setSelected(null); }}>
          <p>
            Booking {selected.name} on {searched.date}, {searched.start}–{searched.end}, for {searched.attendees} attendees.
          </p>
          <div className="field">
            <label htmlFor="booking-title">Title</label>
            <input id="booking-title" ref={titleRef} value={title} onChange={(e) => setTitle(e.target.value)} aria-invalid={errorField === "title" || undefined} autoComplete="off" />
          </div>
          <button type="submit">Confirm booking</button>
        </form>
      )}
    </section>
  );
}

const showIntervals = (list: Interval[]) =>
  list.length === 0 ? "Closed" : list.map((i) => `${i.start}–${i.end}`).join(", ");
const capital = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

function ScheduleSection({ rooms }: { rooms: Room[] }) {
  const { run, say, fail, errorField } = useFeedback();
  const [roomId, setRoomId] = useState("");
  const [shown, setShown] = useState<{ room: string; schedule: Schedule; exceptions: ScheduleException[] } | null>(null);
  const [date, setDate] = useState("");
  const [opening, setOpening] = useState("");
  const seq = useRef(0);

  const room = roomId || rooms[0]?.id || "";

  const load = useCallback(
    async (id: string) => {
      const mine = ++seq.current;
      const out = await run(async () => {
        const [schedule, exceptions] = await Promise.all([api.getSchedule(id), api.listExceptions(id)]);
        return { schedule, exceptions };
      });
      if (mine !== seq.current || !out) return false;
      setShown({ room: id, ...out });
      return true;
    },
    [run],
  );

  async function show(e: FormEvent) {
    e.preventDefault();
    if (room) await load(room);
  }

  async function save(e: FormEvent) {
    e.preventDefault();
    if (!room) return;
    const intervals = parseOpening(opening);
    if (intervals === null) {
      fail("Exception opening must look like 09:00-12:00, 14:00-18:00 (leave empty for closed).", "intervals");
      return;
    }
    const saved = await run(() => api.putException(room, date, intervals));
    if (saved) {
      setOpening("");
      if (shown?.room === room) await load(room);
      say(`Saved exception for ${saved.date}: ${showIntervals(saved.intervals)}.`);
    }
  }

  async function remove(d: string) {
    const ok = await run(() => api.deleteException(room, d).then(() => true));
    if (ok) {
      await load(room);
      say(`Removed exception for ${d}.`);
    }
  }

  return (
    <section aria-labelledby="sched-h">
      <h2 id="sched-h">Opening hours</h2>
      <form onSubmit={show} noValidate>
        <div className="field">
          <label htmlFor="sched-room">Schedule room</label>
          <select id="sched-room" value={room} onChange={(e) => setRoomId(e.target.value)}>
            {rooms.map((r) => (
              <option key={r.id} value={r.id}>
                {r.name} ({r.id})
              </option>
            ))}
          </select>
        </div>
        <button type="submit">Show schedule</button>
      </form>
      {shown && (
        <>
          <table>
            <caption className="sr-only">Weekly schedule of {shown.room}</caption>
            <thead>
              <tr>
                <th scope="col">Weekday</th>
                <th scope="col">Opening</th>
              </tr>
            </thead>
            <tbody>
              {WEEKDAYS.map((d) => (
                <tr key={d}>
                  <td>{capital(d)}</td>
                  <td>{showIntervals(shown.schedule.weekly[d] ?? [])}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {shown.exceptions.length > 0 && (
            <table>
              <caption className="sr-only">Calendar exceptions of {shown.room}</caption>
              <thead>
                <tr>
                  <th scope="col">Exception date</th>
                  <th scope="col">Opening</th>
                  <th scope="col">Action</th>
                </tr>
              </thead>
              <tbody>
                {shown.exceptions.map((x) => (
                  <tr key={x.date}>
                    <td>{x.date}</td>
                    <td>{showIntervals(x.intervals)}</td>
                    <td>
                      <button type="button" aria-label={`Remove exception ${x.date}`} onClick={() => remove(x.date)}>
                        Remove
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </>
      )}
      <form onSubmit={save} noValidate>
        <div className="field">
          <label htmlFor="exc-date">Exception date</label>
          <input id="exc-date" type="date" value={date} onChange={(e) => setDate(e.target.value)} aria-invalid={errorField === "date" || undefined} />
        </div>
        <div className="field">
          <label htmlFor="exc-opening">Exception opening</label>
          <input id="exc-opening" value={opening} onChange={(e) => setOpening(e.target.value)} placeholder="09:00-12:00, 14:00-18:00" aria-invalid={errorField === "intervals" || undefined} autoComplete="off" />
        </div>
        <button type="submit">Save exception</button>
      </form>
    </section>
  );
}

function ReservationsSection({ refreshKey, bookedDate }: { refreshKey: number; bookedDate: string | null }) {
  const { run, say, errorField } = useFeedback();
  const [date, setDate] = useState("");
  const [shown, setShown] = useState<string | null>(null);
  const [rows, setRows] = useState<Reservation[] | null>(null);
  const [roomNames, setRoomNames] = useState<Record<string, string>>({});
  const seq = useRef(0);
  const [moving, setMoving] = useState<Reservation | null>(null);
  const [newDate, setNewDate] = useState("");
  const [newStart, setNewStart] = useState("");
  const [newEnd, setNewEnd] = useState("");
  const newDateRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (moving) newDateRef.current?.focus();
  }, [moving]);

  const load = useCallback(
    async (d: string, quiet: boolean) => {
      const mine = ++seq.current;
      const task = async () => {
        const [reservations, rooms] = await Promise.all([api.listReservations(d), api.listRooms()]);
        return { reservations, rooms };
      };
      const out = quiet ? await task().catch(() => undefined) : await run(task);
      if (mine !== seq.current || !out) return;
      setRoomNames(Object.fromEntries(out.rooms.map((r) => [r.id, r.name])));
      setShown(d);
      setRows(out.reservations);
      if (!quiet && out.reservations.length === 0) say(`No reservations on ${d}.`);
    },
    [run, say],
  );

  // After a booking, silently refresh the list when it shows the booked date.
  useEffect(() => {
    if (refreshKey > 0 && shown && shown === bookedDate) void load(shown, true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [refreshKey]);

  async function show(e: FormEvent) {
    e.preventDefault();
    await load(date, false);
  }

  async function cancel(r: Reservation) {
    const updated = await run(() => api.cancelReservation(r.id));
    if (updated) {
      setRows((rs) => (rs ? rs.map((x) => (x.id === updated.id ? updated : x)) : rs));
      say(`Cancelled ${updated.title}.`);
    }
  }

  function startMove(r: Reservation) {
    setMoving(r);
    setNewDate(r.date);
    setNewStart(r.start);
    setNewEnd(r.end);
  }

  async function confirmMove(e: FormEvent) {
    e.preventDefault();
    if (!moving) return;
    const target = moving;
    const updated = await run(() => api.reschedule(target.id, { date: newDate, start: newStart, end: newEnd }));
    if (updated) {
      setRows((rs) => (rs ? rs.map((x) => (x.id === updated.id ? updated : x)) : rs));
      setMoving(null);
      say(`Rescheduled ${updated.title} to ${updated.date} from ${updated.start} to ${updated.end}.`);
    }
  }

  return (
    <section aria-labelledby="res-h">
      <h2 id="res-h">Reservations</h2>
      <form onSubmit={show} noValidate>
        <div className="field">
          <label htmlFor="res-date">Reservations date</label>
          <input id="res-date" type="date" value={date} onChange={(e) => setDate(e.target.value)} aria-invalid={errorField === "date" || undefined} />
        </div>
        <button type="submit">Show reservations</button>
      </form>
      {rows !== null && rows.length > 0 && (
        <table>
          <caption className="sr-only">Reservations on {shown}</caption>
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
            {rows.map((r) => (
              <tr key={r.id} className={r.status}>
                <td>{roomNames[r.room_id] ? `${roomNames[r.room_id]} (${r.room_id})` : r.room_id}</td>
                <td>{r.start}</td>
                <td>{r.end}</td>
                <td>{r.title}</td>
                <td>{r.attendees}</td>
                <td>{r.status}</td>
                <td>
                  {r.status === "active" && (
                    <>
                      <button type="button" aria-label={`Reschedule ${r.title}`} onClick={() => startMove(r)}>
                        Reschedule
                      </button>{" "}
                      <button type="button" aria-label={`Cancel ${r.title}`} onClick={() => cancel(r)}>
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
        <form onSubmit={confirmMove} noValidate className="booking" onKeyDown={(e) => { if (e.key === "Escape") setMoving(null); }}>
          <p>Rescheduling {moving.title}.</p>
          <div className="field">
            <label htmlFor="new-date">New date</label>
            <input id="new-date" ref={newDateRef} type="date" value={newDate} onChange={(e) => setNewDate(e.target.value)} aria-invalid={errorField === "date" || undefined} />
          </div>
          <div className="field">
            <label htmlFor="new-start">New start time</label>
            <input id="new-start" type="time" step={900} value={newStart} onChange={(e) => setNewStart(e.target.value)} aria-invalid={errorField === "start" || undefined} />
          </div>
          <div className="field">
            <label htmlFor="new-end">New end time</label>
            <input id="new-end" type="time" step={900} value={newEnd} onChange={(e) => setNewEnd(e.target.value)} aria-invalid={errorField === "end" || undefined} />
          </div>
          <button type="submit">Confirm reschedule</button>{" "}
          <button type="button" onClick={() => setMoving(null)}>Close</button>
        </form>
      )}
    </section>
  );
}

function Page() {
  const { run } = useFeedback();
  const [rooms, setRooms] = useState<Room[]>([]);
  const [refreshKey, setRefreshKey] = useState(0);
  const [bookedDate, setBookedDate] = useState<string | null>(null);

  const loadRooms = useCallback(async () => {
    const r = await run(() => api.listRooms());
    if (r) setRooms(r);
  }, [run]);

  useEffect(() => {
    void loadRooms();
  }, [loadRooms]);

  return (
    <main>
      <h1>Meeting-room reservations</h1>
      <p className="hint">All times are local to the office (America/Lima, UTC−05:00). Opening hours depend on the room; see Opening hours below.</p>
      <RoomsSection rooms={rooms} onRegistered={loadRooms} />
      <FindSection
        onBooked={(r) => {
          setBookedDate(r.date);
          setRefreshKey((k) => k + 1);
        }}
      />
      <ScheduleSection rooms={rooms} />
      <ReservationsSection refreshKey={refreshKey} bookedDate={bookedDate} />
    </main>
  );
}

export default function App() {
  return (
    <FeedbackProvider>
      <Page />
    </FeedbackProvider>
  );
}
