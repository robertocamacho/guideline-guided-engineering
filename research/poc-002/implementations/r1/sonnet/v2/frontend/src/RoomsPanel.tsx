import { useState } from "react";
import type { FormEvent } from "react";
import { createRoom } from "./api";
import type { Feedback } from "./feedback";
import type { Room } from "./types";

interface Props {
  rooms: Room[];
  feedback: Feedback;
  onChanged: () => Promise<void>;
}

export function RoomsPanel({ rooms, feedback, onChanged }: Props) {
  const [id, setId] = useState("");
  const [name, setName] = useState("");
  const [capacity, setCapacity] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    const created = await feedback.run(() =>
      createRoom({ id, name, capacity: parseCapacity(capacity) }),
    );
    if (!created) return;
    setId("");
    setName("");
    setCapacity("");
    await onChanged();
    feedback.say(`Registered room ${created.name}.`);
  }

  return (
    <section aria-labelledby="rooms-heading">
      <h2 id="rooms-heading">Rooms</h2>
      <table>
        <caption>Registered rooms</caption>
        <thead>
          <tr>
            <th scope="col">ID</th>
            <th scope="col">Name</th>
            <th scope="col">Capacity</th>
          </tr>
        </thead>
        <tbody>
          {rooms.map((room) => (
            <tr key={room.id}>
              <td>{room.id}</td>
              <td>{room.name}</td>
              <td>{room.capacity}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <form onSubmit={(e) => void submit(e)}>
        <label>
          Room ID
          <input value={id} onChange={(e) => setId(e.target.value)} />
        </label>
        <label>
          Name
          <input value={name} onChange={(e) => setName(e.target.value)} />
        </label>
        <label>
          Capacity
          <input
            inputMode="numeric"
            value={capacity}
            onChange={(e) => setCapacity(e.target.value)}
          />
        </label>
        <button type="submit">Register room</button>
      </form>
    </section>
  );
}

/** Non-numeric text is sent as a string so the server reports the error. */
function parseCapacity(text: string): number {
  const trimmed = text.trim();
  return (/^-?\d+$/.test(trimmed) ? Number(trimmed) : text) as number;
}
