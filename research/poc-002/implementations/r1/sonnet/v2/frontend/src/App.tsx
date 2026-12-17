import { useCallback, useEffect, useState } from "react";
import { listReservations, listRooms } from "./api";
import { useFeedback } from "./feedback";
import { FindPanel } from "./FindPanel";
import { ReservationsPanel } from "./ReservationsPanel";
import { RoomsPanel } from "./RoomsPanel";
import { SchedulePanel } from "./SchedulePanel";
import type { Reservation, Room } from "./types";

export function App() {
  const feedback = useFeedback();
  const { run, say } = feedback;
  const [rooms, setRooms] = useState<Room[]>([]);
  const [shownDate, setShownDate] = useState<string | null>(null);
  const [reservations, setReservations] = useState<Reservation[]>([]);

  const loadRooms = useCallback(async () => {
    const loaded = await run(listRooms);
    if (!loaded) return;
    setRooms(loaded);
    say(loaded.length === 0 ? "No rooms registered." : "");
  }, [run, say]);

  const showReservations = useCallback(
    async (date: string) => {
      const loaded = await run(() => listReservations(date));
      if (!loaded) return;
      setShownDate(date);
      setReservations(loaded);
      say(loaded.length === 0 ? "No reservations on this date." : "");
    },
    [run, say],
  );

  useEffect(() => {
    // Deferred so the initial load starts after the first render has committed.
    void Promise.resolve().then(loadRooms);
  }, [loadRooms]);

  const refreshReservations = async () => {
    if (shownDate !== null) await showReservations(shownDate);
  };

  return (
    <main>
      <h1>Meeting rooms</h1>
      <div role="status">{feedback.status}</div>
      {feedback.error !== null && <div role="alert">{feedback.error}</div>}
      <RoomsPanel rooms={rooms} feedback={feedback} onChanged={loadRooms} />
      <SchedulePanel rooms={rooms} feedback={feedback} />
      <FindPanel feedback={feedback} onBooked={refreshReservations} />
      <ReservationsPanel
        rooms={rooms}
        shownDate={shownDate}
        reservations={reservations}
        feedback={feedback}
        onShow={showReservations}
        onCancelled={refreshReservations}
      />
    </main>
  );
}
