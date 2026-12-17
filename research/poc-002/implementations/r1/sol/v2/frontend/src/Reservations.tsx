import { useState, type FormEvent } from "react";
import { api, type Reservation, type Room } from "./api";
import { RescheduleForm, type NewTime } from "./RescheduleForm";
import {
  DateInput,
  Feedback,
  Field,
  SectionTitle,
  textField,
  useFeedback,
} from "./shared";

export function Reservations({ rooms }: { rooms: Room[] }) {
  const [records, setRecords] = useState<Reservation[] | null>(null);
  const [loadedDate, setLoadedDate] = useState("");
  const feedback = useFeedback();
  const [editing, setEditing] = useState<Reservation | null>(null);

  function show(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const date = textField(new FormData(event.currentTarget), "date");
    void feedback.run(async () => {
      const response = await api<{ reservations: Reservation[] }>(
        `/reservations?date=${date}`,
      );
      setRecords(response.reservations);
      setEditing(null);
      setLoadedDate(date);
      return response.reservations.length
        ? `${response.reservations.length} reservations for ${date}`
        : "No reservations for this date.";
    });
  }

  function cancel(reservation: Reservation) {
    void feedback.run(async () => {
      const updated = await api<Reservation>(
        `/reservations/${reservation.id}/cancel`,
        {},
      );
      setRecords(
        (current) =>
          current?.map((item) => (item.id === updated.id ? updated : item)) ??
          null,
      );
      if (editing?.id === reservation.id) setEditing(null);
      return `Cancelled ${reservation.title}.`;
    });
  }

  function reschedule(time: NewTime) {
    if (!editing) return;
    void feedback.run(async () => {
      const updated = await api<Reservation>(
        `/reservations/${editing.id}`,
        time,
        "PATCH",
      );
      setRecords(
        (current) =>
          current?.map((item) => (item.id === updated.id ? updated : item)) ??
          null,
      );
      setEditing(null);
      return `Rescheduled ${updated.title} to ${updated.date}, ${updated.start}–${updated.end}.`;
    });
  }

  return (
    <section id="reservations" className="panel" aria-label="Reservations">
      <SectionTitle
        number="02"
        title="Reservations"
        description="Keep the day in view. Plans can change."
      />
      <form onSubmit={show} className="reservations-form">
        <Field label="Reservations date">
          <DateInput name="date" />
        </Field>
        <button className="secondary" disabled={feedback.pending}>
          Show reservations
        </button>
      </form>
      <Feedback {...feedback} />
      {records && records.length > 0 && (
        <div className="table-scroll">
          <table>
            <caption className="sr-only">Reservations on {loadedDate}</caption>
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
                  <span className="sr-only">Action</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {records.map((item) => (
                <tr key={item.id}>
                  <td>
                    <strong>
                      {rooms.find((room) => room.id === item.room_id)?.name ??
                        item.room_id}
                    </strong>
                  </td>
                  <td className="time">{item.date}</td>
                  <td className="time">{item.start}</td>
                  <td className="time">{item.end}</td>
                  <td>{item.title}</td>
                  <td>{item.attendees}</td>
                  <td>
                    <span className={`badge ${item.status}`}>
                      {item.status}
                    </span>
                  </td>
                  <td className="action-cell">
                    {item.status === "active" && (
                      <>
                        <button
                          type="button"
                          className="text-button"
                          aria-label={`Reschedule ${item.title}`}
                          disabled={feedback.pending}
                          onClick={() => setEditing(item)}
                        >
                          Reschedule
                        </button>
                        <button
                          type="button"
                          className="cancel-button"
                          aria-label={`Cancel ${item.title}`}
                          disabled={feedback.pending}
                          onClick={() => cancel(item)}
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
        </div>
      )}
      {editing && (
        <RescheduleForm
          key={editing.id}
          reservation={editing}
          pending={feedback.pending}
          onConfirm={reschedule}
          onDismiss={() => setEditing(null)}
        />
      )}
      {records === null && (
        <div className="placeholder">
          <span aria-hidden="true">▤</span>
          <p>Your day, at a glance</p>
          <small>
            Choose a date to see all active and cancelled reservations.
          </small>
        </div>
      )}
    </section>
  );
}
