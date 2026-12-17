import type { Room } from "../api/types";
import { messages } from "../i18n";

export function RoomsTable({ rooms }: { rooms: Room[] }) {
  const t = messages.rooms;
  return (
    <>
      <table>
        <caption className="visually-hidden">{t.heading}</caption>
        <thead>
          <tr>
            <th scope="col">{t.columnId}</th>
            <th scope="col">{t.columnName}</th>
            <th scope="col">{t.columnCapacity}</th>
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
      {rooms.length === 0 ? <p>{t.none}</p> : null}
    </>
  );
}
