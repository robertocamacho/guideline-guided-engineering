import { useEffect, useState, type FormEvent } from "react";
import { api, type Room } from "./api";
import {
  Feedback,
  Field,
  SectionTitle,
  textField,
  useFeedback,
} from "./shared";

export function Rooms({ onRooms }: { onRooms: (rooms: Room[]) => void }) {
  const [rooms, setRooms] = useState<Room[]>([]);
  const [initial, setInitial] = useState({ pending: true, error: "" });
  const feedback = useFeedback();

  useEffect(() => {
    let active = true;
    api<{ rooms: Room[] }>("/rooms")
      .then((response) => {
        if (active) {
          setRooms(response.rooms);
          onRooms(response.rooms);
          setInitial({ pending: false, error: "" });
        }
      })
      .catch((error: unknown) => {
        if (active) {
          setInitial({
            pending: false,
            error:
              error instanceof Error ? error.message : "Unable to load rooms.",
          });
        }
      });
    return () => {
      active = false;
    };
  }, [onRooms]);

  function register(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const element = event.currentTarget;
    const form = new FormData(element);
    void feedback.run(async () => {
      const room = await api<Room>("/rooms", {
        id: textField(form, "id"),
        name: textField(form, "name"),
        capacity: Number(form.get("capacity")),
      });
      const response = await api<{ rooms: Room[] }>("/rooms");
      setRooms(response.rooms);
      onRooms(response.rooms);
      setInitial({ pending: false, error: "" });
      element.reset();
      return `${room.name} registered.`;
    });
  }

  return (
    <section id="rooms" className="panel" aria-label="Rooms">
      <SectionTitle
        number="03"
        title="Rooms"
        description="Good meetings start with the right space."
      />
      <Feedback
        pending={initial.pending || feedback.pending}
        message={
          feedback.message ||
          (!initial.pending && !rooms.length ? "No rooms registered." : "")
        }
        error={feedback.error || initial.error}
      />
      <div className="rooms-layout">
        <div className="table-scroll">
          <table>
            <caption className="sr-only">Registered rooms</caption>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Capacity</th>
              </tr>
            </thead>
            <tbody>
              {rooms.map((room) => (
                <tr key={room.id}>
                  <td>
                    <code>{room.id}</code>
                  </td>
                  <td>
                    <strong>{room.name}</strong>
                  </td>
                  <td>{room.capacity} people</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <form onSubmit={register} className="register-form">
          <h3>Make room for more</h3>
          <p className="hint">Register a new meeting space.</p>
          <Field label="Room ID">
            <input
              name="id"
              minLength={2}
              maxLength={32}
              pattern="[a-z0-9]+(-[a-z0-9]+)*"
              placeholder="e.g. lima-2"
              required
            />
          </Field>
          <Field label="Name">
            <input
              name="name"
              maxLength={80}
              placeholder="e.g. Lima"
              required
            />
          </Field>
          <Field label="Capacity">
            <input
              name="capacity"
              type="number"
              min="1"
              max="200"
              step="1"
              placeholder="Number of people"
              required
            />
          </Field>
          <button className="secondary" disabled={feedback.pending}>
            Register room
          </button>
        </form>
      </div>
    </section>
  );
}
