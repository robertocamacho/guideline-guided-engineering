import { useCallback, useEffect, useState } from "react";
import { listRooms } from "./api/client";
import type { Room } from "./api/types";
import { FindRoomSection } from "./components/FindRoomSection";
import { ReservationsSection } from "./components/ReservationsSection";
import { RoomsSection } from "./components/RoomsSection";
import { ScheduleSection } from "./components/ScheduleSection";
import { FeedbackRegions, useFeedback } from "./feedback";
import { messages } from "./i18n";

export function App() {
  const feedback = useFeedback();
  const { run } = feedback;
  const [rooms, setRooms] = useState<Room[]>([]);
  const [bookings, setBookings] = useState(0);

  const reloadRooms = useCallback(async () => {
    const latest = await run(listRooms);
    if (latest !== undefined) setRooms(latest);
  }, [run]);

  useEffect(() => {
    void run(listRooms).then((latest) => {
      if (latest !== undefined) setRooms(latest);
    });
  }, [run]);

  return (
    <main>
      <h1>{messages.appTitle}</h1>
      <FeedbackRegions feedback={feedback} />
      <RoomsSection
        rooms={rooms}
        feedback={feedback}
        onRegistered={reloadRooms}
      />
      <ScheduleSection rooms={rooms} feedback={feedback} />
      <FindRoomSection
        feedback={feedback}
        onBooked={() => setBookings((n) => n + 1)}
      />
      <ReservationsSection
        rooms={rooms}
        feedback={feedback}
        refreshToken={bookings}
      />
    </main>
  );
}
