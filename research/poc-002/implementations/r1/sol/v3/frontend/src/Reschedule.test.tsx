import "@testing-library/jest-dom/vitest";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { ReservationsPanel } from "./ReservationsPanel";
import { en } from "./en";
import type { Reservation } from "./contracts";

const active: Reservation = {
  id: "r-001",
  room_id: "andes",
  date: "2027-03-15",
  start: "09:00",
  end: "10:00",
  title: "Weekly sync",
  attendees: 6,
  status: "active",
};
function json(value: object, status = 200) {
  return new Response(JSON.stringify(value), { status });
}
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("reschedule keeps fields on rejection, then updates the row and announces success", async () => {
  const moved = { ...active, date: "2027-03-18", start: "10:00", end: "11:00" };
  const fetchMock = vi
    .fn<typeof fetch>()
    .mockResolvedValueOnce(json({ reservations: [active] }))
    .mockResolvedValueOnce(
      json(
        {
          error: {
            code: "reservation_conflict",
            message: "Already booked.",
            field: null,
          },
        },
        409,
      ),
    )
    .mockResolvedValueOnce(json(moved));
  vi.stubGlobal("fetch", fetchMock);
  render(<ReservationsPanel />);
  fireEvent.click(screen.getByRole("button", { name: en.show }));
  fireEvent.click(
    await screen.findByRole("button", { name: "Reschedule Weekly sync" }),
  );
  expect(screen.getByLabelText(en.newDate)).toHaveFocus();
  fireEvent.change(screen.getByLabelText(en.newDate), {
    target: { value: "2027-03-18" },
  });
  fireEvent.change(screen.getByLabelText(en.newStart), {
    target: { value: "10:00" },
  });
  fireEvent.change(screen.getByLabelText(en.newEnd), {
    target: { value: "11:00" },
  });
  fireEvent.click(screen.getByRole("button", { name: en.confirmReschedule }));
  expect(await screen.findByRole("alert")).toHaveTextContent("Already booked.");
  expect(screen.getByLabelText(en.newStart)).toHaveValue("10:00");
  expect(
    screen.getByRole("row", { name: /andes 2027-03-15 09:00 10:00/ }),
  ).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: en.confirmReschedule }));
  expect(await screen.findByText(en.rescheduled)).toBeVisible();
  expect(
    screen.getByRole("row", { name: /andes 2027-03-18 10:00 11:00/ }),
  ).toBeVisible();
  expect(screen.queryByLabelText(en.newStart)).not.toBeInTheDocument();
  expect(fetchMock).toHaveBeenLastCalledWith("/api/reservations/r-001", {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ date: "2027-03-18", start: "10:00", end: "11:00" }),
  });
});

test("cancel closes its reschedule form and cancelled rows offer no move", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(json({ reservations: [active] }))
      .mockResolvedValueOnce(json({ ...active, status: "cancelled" })),
  );
  render(<ReservationsPanel />);
  fireEvent.click(screen.getByRole("button", { name: en.show }));
  fireEvent.click(
    await screen.findByRole("button", { name: "Reschedule Weekly sync" }),
  );
  fireEvent.click(screen.getByRole("button", { name: "Cancel Weekly sync" }));
  expect(await screen.findByText(en.cancelled)).toBeVisible();
  expect(screen.queryByLabelText(en.newDate)).not.toBeInTheDocument();
  const row = screen.getByText("Weekly sync").closest("tr")!;
  expect(within(row).queryByRole("button")).not.toBeInTheDocument();
});

test("moving a reservation later restores chronological row order", async () => {
  const second = {
    ...active,
    id: "r-002",
    title: "Design review",
    start: "10:30",
    end: "11:30",
  };
  const moved = { ...active, start: "11:30", end: "12:30" };
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(json({ reservations: [active, second] }))
      .mockResolvedValueOnce(json(moved)),
  );
  render(<ReservationsPanel />);
  fireEvent.click(screen.getByRole("button", { name: en.show }));
  fireEvent.click(
    await screen.findByRole("button", { name: "Reschedule Weekly sync" }),
  );
  fireEvent.change(screen.getByLabelText(en.newStart), {
    target: { value: "11:30" },
  });
  fireEvent.change(screen.getByLabelText(en.newEnd), {
    target: { value: "12:30" },
  });
  fireEvent.click(screen.getByRole("button", { name: en.confirmReschedule }));
  expect(await screen.findByText(en.rescheduled)).toBeVisible();
  expect(screen.getAllByRole("row")[1]).toHaveTextContent("Design review");
  expect(screen.getAllByRole("row")[2]).toHaveTextContent("Weekly sync");
  expect(screen.getAllByRole("row")[2]).toHaveTextContent("11:30");
});
