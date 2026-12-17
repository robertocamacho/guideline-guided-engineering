import { useState, type FormEvent } from "react";
import { request } from "./api";
import type { AvailableRooms, Reservation, Room } from "./contracts";
import { en } from "./en";
import {
  dateConstraints,
  Feedback,
  Field,
  formValues,
  timeConstraints,
  useRequest,
} from "./shared";

export function FindPanel() {
  const [result, setResult] = useState<AvailableRooms>();
  const [selected, setSelected] = useState<Room>();
  const feedback = useRequest();

  async function find(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = formValues(event.currentTarget);
    const params = new URLSearchParams({
      date: values.get("date") as string,
      start: values.get("start") as string,
      end: values.get("end") as string,
      attendees: values.get("attendees") as string,
    });
    setSelected(undefined);
    setResult(undefined);
    const available = await feedback.run(() =>
      request<AvailableRooms>(`/availability?${params.toString()}`),
    );
    if (available) setResult(available);
  }

  async function book(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!result || !selected) return;
    const title = formValues(event.currentTarget).get("title");
    const reservation = await feedback.run(
      () =>
        request<Reservation>("/reservations", {
          room_id: selected.id,
          date: result.date,
          start: result.start,
          end: result.end,
          attendees: result.attendees,
          title,
        }),
      en.booked,
    );
    if (reservation) {
      setSelected(undefined);
      setResult({
        ...result,
        rooms: result.rooms.filter((room) => room.id !== selected.id),
      });
    }
  }

  return (
    <section aria-labelledby="find-heading" className="find-panel">
      <div className="section-title">
        <span className="step">02</span>
        <div>
          <h2 id="find-heading">{en.find}</h2>
          <p>{en.findIntro}</p>
        </div>
      </div>
      <form
        className="search-form"
        onSubmit={(event) => {
          void find(event);
        }}
      >
        <Field
          label={en.date}
          name="date"
          {...dateConstraints}
          defaultValue="2027-03-15"
        />
        <Field
          label={en.start}
          name="start"
          {...timeConstraints}
          defaultValue="09:00"
        />
        <Field
          label={en.end}
          name="end"
          {...timeConstraints}
          defaultValue="10:00"
        />
        <Field
          label={en.attendees}
          name="attendees"
          type="number"
          min={1}
          step={1}
          defaultValue={4}
        />
        <button disabled={feedback.pending}>{en.findRooms}</button>
      </form>
      {result && (
        <div className="search-results">
          <h3>
            {en.available} <span className="count">{result.rooms.length}</span>
          </h3>
          <p className="mono">
            {result.date} · {result.start}–{result.end} · {en.attendees}:{" "}
            {result.attendees}
          </p>
          {!result.rooms.length ? (
            <p role="status">{en.noRooms}</p>
          ) : (
            <div className="table-wrap">
              <table>
                <caption>{en.available}</caption>
                <thead>
                  <tr>
                    <th>{en.room}</th>
                    <th>{en.capacity}</th>
                    <th>
                      <span className="sr-only">{en.book}</span>
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {result.rooms.map((room) => (
                    <tr key={room.id}>
                      <td>{room.name}</td>
                      <td>{room.capacity}</td>
                      <td>
                        <button
                          type="button"
                          className="secondary"
                          aria-label={`${en.book} ${room.name}`}
                          disabled={feedback.pending}
                          onClick={() => {
                            setSelected(room);
                          }}
                        >
                          {en.book}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
      {selected && (
        <form
          className="booking-form"
          onSubmit={(event) => {
            void book(event);
          }}
        >
          <h3>
            {en.booking}: {selected.name}
          </h3>
          <Field
            key={selected.id}
            label={en.title}
            name="title"
            maxLength={120}
            autoFocus
          />
          <button disabled={feedback.pending}>{en.confirm}</button>
        </form>
      )}
      <Feedback {...feedback} />
    </section>
  );
}
