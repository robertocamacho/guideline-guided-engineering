import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { apiError, json, mockApi } from "./test-support/mockApi";
import {
  FIND,
  ROOMS,
  TITICACA,
  WEEKLY_SYNC,
  searchRooms,
} from "./test-support/fixtures";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("reservations", () => {
  async function showReservations(reservations: unknown[]) {
    mockApi({
      "GET /api/rooms": ROOMS,
      "GET /api/reservations?date=2027-03-15": json(200, { reservations }),
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });
    await user.type(screen.getByLabelText("Reservations date"), "2027-03-15");
    await user.click(screen.getByRole("button", { name: "Show reservations" }));
    return user;
  }

  it("lists reservations with room, times, title, attendees and status", async () => {
    await showReservations([
      WEEKLY_SYNC,
      { ...WEEKLY_SYNC, id: "r-005", title: "Retro", status: "cancelled" },
    ]);

    const row = await screen.findByRole("row", { name: /Weekly sync/ });
    expect(
      within(row)
        .getAllByRole("cell")
        .map((cell) => cell.textContent)
        .slice(0, 6),
    ).toEqual(["Andes", "09:00", "10:00", "Weekly sync", "6", "active"]);
    expect(
      screen.getByRole("button", { name: "Cancel Weekly sync" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Cancel Retro" }),
    ).not.toBeInTheDocument();
  });

  it("says No reservations for an empty day", async () => {
    await showReservations([]);

    expect(await screen.findByText("No reservations on 2027-03-15.")).toBe(
      screen.getByRole("status"),
    );
  });

  it("cancels a reservation and shows it as cancelled", async () => {
    const user = await showReservations([WEEKLY_SYNC]);
    mockApi({
      "POST /api/reservations/r-001/cancel": json(200, {
        ...WEEKLY_SYNC,
        status: "cancelled",
      }),
    });

    await user.click(
      await screen.findByRole("button", { name: "Cancel Weekly sync" }),
    );

    const row = await screen.findByRole("row", { name: /Weekly sync/ });
    expect(within(row).getByText("cancelled")).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Cancel Weekly sync" }),
    ).not.toBeInTheDocument();
  });

  it("keeps the row active and shows the alert when cancelling fails", async () => {
    const user = await showReservations([WEEKLY_SYNC]);
    mockApi({
      "POST /api/reservations/r-001/cancel": apiError(
        404,
        "reservation_not_found",
        "There is no reservation 'r-001'.",
        null,
      ),
    });

    await user.click(
      await screen.findByRole("button", { name: "Cancel Weekly sync" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "There is no reservation 'r-001'.",
    );
    expect(
      screen.getByRole("button", { name: "Cancel Weekly sync" }),
    ).toBeEnabled();
  });

  it("renders markup in titles as plain text", async () => {
    await showReservations([
      { ...WEEKLY_SYNC, title: "<img src=x onerror=alert(1)>" },
    ]);

    expect(
      await screen.findByText("<img src=x onerror=alert(1)>"),
    ).toBeInTheDocument();
    expect(document.querySelector("img")).toBeNull();
  });

  it("refreshes the listed date after a booking made on that date", async () => {
    const booked = {
      ...WEEKLY_SYNC,
      id: "r-010",
      title: "Kick-off",
      start: "11:00",
      end: "12:00",
    };
    const user = await showReservations([WEEKLY_SYNC]);
    await screen.findByRole("row", { name: /Weekly sync/ });
    mockApi({
      [FIND]: json(200, {
        date: "2027-03-15",
        start: "09:00",
        end: "10:00",
        attendees: 3,
        rooms: [TITICACA],
      }),
      "POST /api/reservations": json(201, booked),
      "GET /api/reservations?date=2027-03-15": json(200, {
        reservations: [WEEKLY_SYNC, booked],
      }),
    });

    await searchRooms(user);
    await user.click(
      await screen.findByRole("button", { name: "Book Titicaca" }),
    );
    await user.type(screen.getByLabelText("Title"), "Kick-off");
    await user.click(screen.getByRole("button", { name: "Confirm booking" }));

    expect(
      await screen.findByRole("row", { name: /Kick-off/ }),
    ).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("Booked");
  });
});
