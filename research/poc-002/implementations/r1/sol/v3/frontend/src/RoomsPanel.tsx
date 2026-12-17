import { useEffect, useState, type FormEvent } from "react";
import { request } from "./api";
import type { Room, Rooms } from "./contracts";
import { en } from "./en";
import { Feedback, Field, formValues, useRequest } from "./shared";
import { SchedulePanel } from "./SchedulePanel";

export function RoomsPanel() {
  const [rooms, setRooms] = useState<Room[]>([]);
  const feedback = useRequest();
  const { run } = feedback;
  useEffect(() => {
    void run(() => request<Rooms>("/rooms")).then((result) => {
      if (result) setRooms(result.rooms);
    });
  }, [run]);

  async function register(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = formValues(form);
    const room = await run(
      () =>
        request<Room>("/rooms", {
          id: values.get("id"),
          name: values.get("name"),
          capacity: Number(values.get("capacity")),
        }),
      en.registered,
    );
    if (room) {
      setRooms((previous) =>
        [...previous, room].sort((a, b) => a.id.localeCompare(b.id)),
      );
      form.reset();
    }
  }

  return (
    <section aria-labelledby="rooms-heading">
      <div className="section-title">
        <span className="step">01</span>
        <div>
          <h2 id="rooms-heading">{en.rooms}</h2>
          <p>{en.roomsIntro}</p>
        </div>
      </div>
      <div className="room-layout">
        <div className="table-wrap">
          <table>
            <caption>{en.officeRooms}</caption>
            <thead>
              <tr>
                <th>{en.roomId}</th>
                <th>{en.name}</th>
                <th>{en.capacity}</th>
              </tr>
            </thead>
            <tbody>
              {rooms.map((room) => (
                <tr key={room.id}>
                  <td className="mono">{room.id}</td>
                  <td>{room.name}</td>
                  <td>{room.capacity}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {!feedback.pending && !feedback.error && !rooms.length && (
            <p>{en.noRegisteredRooms}</p>
          )}
        </div>
        <form
          onSubmit={(event) => {
            void register(event);
          }}
          className="register-form"
        >
          <Field
            label={en.roomId}
            name="id"
            minLength={2}
            maxLength={32}
            pattern="[a-z0-9]+(-[a-z0-9]+)*"
          />
          <Field label={en.name} name="name" maxLength={80} />
          <Field
            label={en.capacity}
            name="capacity"
            type="number"
            min={1}
            max={200}
            step={1}
          />
          <button disabled={feedback.pending}>{en.register}</button>
        </form>
      </div>
      <Feedback {...feedback} />
      <SchedulePanel rooms={rooms} />
    </section>
  );
}
