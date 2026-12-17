import type { Schedule } from "../api/types";
import { WEEKDAYS } from "../api/types";
import { messages } from "../i18n";

export function describeOpening(
  intervals: { start: string; end: string }[],
): string {
  return intervals.length === 0
    ? messages.schedule.closed
    : intervals.map((i) => `${i.start}–${i.end}`).join(", ");
}

export function ScheduleTable({ schedule }: { schedule: Schedule }) {
  const t = messages.schedule;
  return (
    <table>
      <caption className="visually-hidden">{t.caption}</caption>
      <thead>
        <tr>
          <th scope="col">{t.columnWeekday}</th>
          <th scope="col">{t.columnOpening}</th>
        </tr>
      </thead>
      <tbody>
        {WEEKDAYS.map((weekday) => (
          <tr key={weekday}>
            <th scope="row">{t.weekdays[weekday]}</th>
            <td>{describeOpening(schedule.weekly[weekday])}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
