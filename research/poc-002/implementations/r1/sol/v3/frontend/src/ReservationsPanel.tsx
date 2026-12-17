import { useState, type FormEvent } from "react";
import { request } from "./api";
import type { Reservation, Reservations } from "./contracts";
import { en } from "./en";
import { RescheduleForm, type NewTime } from "./RescheduleForm";
import {
  dateConstraints,
  Feedback,
  Field,
  formValues,
  useRequest,
} from "./shared";

export function ReservationsPanel() {
  const [reservations, setReservations] = useState<Reservation[]>();
  const [editing, setEditing] = useState<Reservation>();
  const feedback = useRequest();

  async function show(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const date = formValues(event.currentTarget).get("date") as string;
    setReservations(undefined);
    setEditing(undefined);
    const result = await feedback.run(() =>
      request<Reservations>(
        `/reservations?${new URLSearchParams({ date }).toString()}`,
      ),
    );
    if (result) setReservations(result.reservations);
  }

  async function cancel(reservation: Reservation) {
    const result = await feedback.run(
      () =>
        request<Reservation>(
          `/reservations/${encodeURIComponent(reservation.id)}/cancel`,
          {},
        ),
      en.cancelled,
    );
    if (result)
      setReservations((previous) =>
        previous?.map((item) => (item.id === result.id ? result : item)),
      );
    if (result && editing?.id === result.id) setEditing(undefined);
  }

  async function reschedule(changes: NewTime) {
    if (!editing) return;
    const result = await feedback.run(
      () =>
        request<Reservation>(
          `/reservations/${encodeURIComponent(editing.id)}`,
          changes,
          "PATCH",
        ),
      en.rescheduled,
    );
    if (result) {
      setReservations((previous) =>
        previous
          ?.map((item) => (item.id === result.id ? result : item))
          .sort(
            (a, b) =>
              a.room_id.localeCompare(b.room_id) ||
              a.start.localeCompare(b.start) ||
              a.id.localeCompare(b.id),
          ),
      );
      setEditing(undefined);
    }
  }

  return (
    <section aria-labelledby="reservations-heading">
      <div className="section-title">
        <span className="step">03</span>
        <div>
          <h2 id="reservations-heading">{en.reservations}</h2>
          <p>{en.reservationsIntro}</p>
        </div>
      </div>
      <form
        className="reservation-search"
        onSubmit={(event) => {
          void show(event);
        }}
      >
        <Field
          label={en.reservationsDate}
          name="date"
          {...dateConstraints}
          defaultValue="2027-03-15"
        />
        <button disabled={feedback.pending}>{en.show}</button>
      </form>
      {reservations &&
        (reservations.length ? (
          <div className="table-wrap">
            <table>
              <caption>{en.dailyReservations}</caption>
              <thead>
                <tr>
                  <th>{en.room}</th>
                  <th>{en.date}</th>
                  <th>{en.start}</th>
                  <th>{en.end}</th>
                  <th>{en.title}</th>
                  <th>{en.attendees}</th>
                  <th>{en.status}</th>
                  <th>
                    <span className="sr-only">{en.cancel}</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {reservations.map((item) => (
                  <tr key={item.id}>
                    <td className="mono">{item.room_id}</td>
                    <td>{item.date}</td>
                    <td>{item.start}</td>
                    <td>{item.end}</td>
                    <td>{item.title}</td>
                    <td>{item.attendees}</td>
                    <td>
                      <span className={`badge ${item.status}`}>
                        {item.status}
                      </span>
                    </td>
                    <td>
                      {item.status === "active" && (
                        <>
                          <button
                            type="button"
                            className="secondary"
                            disabled={feedback.pending}
                            aria-label={`${en.cancel} ${item.title}`}
                            onClick={() => {
                              void cancel(item);
                            }}
                          >
                            {en.cancel}
                          </button>
                          <button
                            type="button"
                            className="secondary"
                            disabled={feedback.pending}
                            aria-label={`${en.reschedule} ${item.title}`}
                            onClick={() => {
                              setEditing(item);
                            }}
                          >
                            {en.reschedule}
                          </button>
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p role="status">{en.noReservations}</p>
        ))}
      {editing && (
        <RescheduleForm
          key={editing.id}
          reservation={editing}
          pending={feedback.pending}
          onConfirm={reschedule}
        />
      )}
      <Feedback {...feedback} />
    </section>
  );
}
