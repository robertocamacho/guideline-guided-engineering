import { useState } from "react";
import type { Room } from "./api";
import { FindRooms } from "./FindRooms";
import { Reservations } from "./Reservations";
import { Rooms } from "./Rooms";
import { RoomSchedule } from "./RoomSchedule";

export function App() {
  const [rooms, setRooms] = useState<Room[]>([]);
  return (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <header className="site-header">
        <a href="#" className="brand" aria-label="Gather home">
          <span className="brand-mark" aria-hidden="true">
            g
          </span>
          gather<span className="brand-dot">.</span>
        </a>
        <nav aria-label="Main navigation">
          <a href="#find">Find a room</a>
          <a href="#reservations">Reservations</a>
          <a href="#rooms">Rooms</a>
        </nav>
        <span className="office-tag">
          <span aria-hidden="true">●</span> Lima office
        </span>
      </header>
      <main id="main">
        <div className="intro">
          <div>
            <p className="eyebrow">SPACE TO COME TOGETHER</p>
            <h1>
              Make room for
              <br />
              <em>good conversations.</em>
            </h1>
            <p className="intro-description">
              Find your space. Bring your people. Get things moving.
            </p>
          </div>
          <aside className="office-card">
            <div className="office-icon" aria-hidden="true">
              <svg viewBox="0 0 80 80" fill="none">
                <path
                  d="M15 63V18L43 10V63M43 25H65V63M9 64H71M24 26V31M34 23V28M24 39V44M34 36V41M24 52V57M34 49V54M53 34V39M53 47V52"
                  stroke="currentColor"
                  strokeWidth="2.5"
                  strokeLinecap="round"
                />
              </svg>
            </div>
            <div>
              <span className="eyebrow">LIMA, PERU</span>
              <strong>One office. Plenty of possibilities.</strong>
              <p>
                America/Lima · UTC−05:00
                <br />
                See each room’s opening hours
              </p>
            </div>
          </aside>
        </div>
        <FindRooms />
        <Reservations rooms={rooms} />
        <Rooms onRooms={setRooms} />
        <RoomSchedule rooms={rooms} />
      </main>
      <footer>
        <span className="footer-brand">gather.</span>
        <span>A place for every conversation.</span>
        <span>All times are local to Lima.</span>
      </footer>
    </>
  );
}
