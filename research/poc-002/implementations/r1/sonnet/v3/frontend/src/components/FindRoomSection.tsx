import { useState } from "react";
import type { FormEvent } from "react";
import { bookRoom, findAvailability } from "../api/client";
import type { Availability, Reservation, Room } from "../api/types";
import type { Feedback } from "../feedback";
import { messages } from "../i18n";
import { AvailabilityForm } from "./AvailabilityForm";
import { AvailableRoomsTable } from "./AvailableRoomsTable";
import { BookingForm } from "./BookingForm";

interface FindRoomSectionProps {
  feedback: Feedback;
  /** Called after a successful booking, so listings of that date can refresh. */
  onBooked: (reservation: Reservation) => void;
}

/** The searched date, times and attendees: what a booking from the results is made for. */
function pick({ date, start, end, attendees }: Availability) {
  return { date, start, end, attendees };
}

const EMPTY_QUERY = { date: "", start: "", end: "", attendees: "" };

export function FindRoomSection({ feedback, onBooked }: FindRoomSectionProps) {
  const t = messages.find;
  const [query, setQuery] = useState(EMPTY_QUERY);
  // The answer that is shown; booking uses its date and times, not what is typed meanwhile.
  const [found, setFound] = useState<Availability | null>(null);
  const [selected, setSelected] = useState<Room | null>(null);

  async function search(event: FormEvent) {
    event.preventDefault();
    setSelected(null);
    const result = await feedback.run(() => findAvailability(query));
    setFound(result ?? null);
    if (result?.rooms.length === 0) feedback.announce(t.none);
  }

  async function confirm(title: string) {
    if (found === null || selected === null) return;
    const room = selected;
    const reservation = await feedback.run(() =>
      bookRoom({ ...pick(found), room_id: room.id, title }),
    );
    if (reservation === undefined) return;
    setSelected(null);
    setFound({
      ...found,
      rooms: found.rooms.filter((candidate) => candidate.id !== room.id),
    });
    onBooked(reservation);
    feedback.announce(
      t.booked(room.name, reservation.date, reservation.start, reservation.end),
    );
  }

  return (
    <section aria-labelledby="find-heading">
      <h2 id="find-heading">{t.heading}</h2>
      <AvailabilityForm
        query={query}
        onChange={setQuery}
        onSubmit={(event) => void search(event)}
      />
      {found !== null && found.rooms.length > 0 ? (
        <AvailableRoomsTable rooms={found.rooms} onBook={setSelected} />
      ) : null}
      {selected === null ? null : (
        <BookingForm
          key={selected.id}
          roomName={selected.name}
          onConfirm={confirm}
        />
      )}
    </section>
  );
}
