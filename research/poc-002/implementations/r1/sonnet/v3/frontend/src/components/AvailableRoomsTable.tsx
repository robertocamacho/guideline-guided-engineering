import type { Room } from "../api/types";
import { messages } from "../i18n";

interface AvailableRoomsTableProps {
  rooms: Room[];
  onBook: (room: Room) => void;
}

export function AvailableRoomsTable({
  rooms,
  onBook,
}: AvailableRoomsTableProps) {
  const t = messages.find;
  return (
    <table>
      <caption className="visually-hidden">{t.resultsCaption}</caption>
      <thead>
        <tr>
          <th scope="col">{t.columnRoom}</th>
          <th scope="col">{t.columnCapacity}</th>
          <th scope="col">{t.columnActions}</th>
        </tr>
      </thead>
      <tbody>
        {rooms.map((room) => (
          <tr key={room.id}>
            <td>{room.name}</td>
            <td>{room.capacity}</td>
            <td>
              <button
                type="button"
                aria-label={t.bookNamed(room.name)}
                onClick={() => onBook(room)}
              >
                {t.book}
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
