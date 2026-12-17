import { FindPanel } from "./FindPanel";
import { ReservationsPanel } from "./ReservationsPanel";
import { RoomsPanel } from "./RoomsPanel";
import { en } from "./en";

export function App() {
  return (
    <>
      <title>{en.pageTitle}</title>
      <header>
        <div className="brand">
          <span className="brand-icon" aria-hidden="true">
            ◫
          </span>
          {en.product}
        </div>
        <span className="timezone">{en.timezone}</span>
      </header>
      <main>
        <div className="hero">
          <div className="eyebrow">{en.hours}</div>
          <h1>{en.heading}</h1>
          <p>{en.intro}</p>
        </div>
        <RoomsPanel />
        <FindPanel />
        <ReservationsPanel />
      </main>
      <footer>
        {en.footer}
        <span>{en.timezone}</span>
      </footer>
    </>
  );
}
