import type { Reservation, Room } from "../api/types";
import { messages } from "../i18n";

interface ReservationsTableProps {
  reservations: Reservation[];
  rooms: Room[];
  onCancel: (reservation: Reservation) => void;
  onReschedule: (reservation: Reservation) => void;
}

export function ReservationsTable({
  reservations,
  rooms,
  onCancel,
  onReschedule,
}: ReservationsTableProps) {
  const t = messages.reservations;
  const roomName = (id: string) =>
    rooms.find((room) => room.id === id)?.name ?? id;
  return (
    <table>
      <caption className="visually-hidden">{t.caption}</caption>
      <thead>
        <tr>
          <th scope="col">{t.columnRoom}</th>
          <th scope="col">{t.columnStart}</th>
          <th scope="col">{t.columnEnd}</th>
          <th scope="col">{t.columnTitle}</th>
          <th scope="col">{t.columnAttendees}</th>
          <th scope="col">{t.columnStatus}</th>
          <th scope="col">{t.columnActions}</th>
        </tr>
      </thead>
      <tbody>
        {reservations.map((reservation) => (
          <tr key={reservation.id}>
            <td>{roomName(reservation.room_id)}</td>
            <td>{reservation.start}</td>
            <td>{reservation.end}</td>
            <td>{reservation.title}</td>
            <td>{reservation.attendees}</td>
            <td>{reservation.status}</td>
            <td>
              {reservation.status === "active" ? (
                <>
                  <button
                    type="button"
                    aria-label={t.rescheduleNamed(reservation.title)}
                    onClick={() => onReschedule(reservation)}
                  >
                    {t.reschedule}
                  </button>
                  <button
                    type="button"
                    aria-label={t.cancelNamed(reservation.title)}
                    onClick={() => onCancel(reservation)}
                  >
                    {t.cancel}
                  </button>
                </>
              ) : null}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
