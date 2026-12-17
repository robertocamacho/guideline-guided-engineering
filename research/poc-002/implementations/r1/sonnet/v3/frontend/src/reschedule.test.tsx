import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { apiError, json, mockApi } from "./test-support/mockApi";
import { ROOMS, WEEKLY_SYNC } from "./test-support/fixtures";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

async function showWeeklySync(extra: Parameters<typeof mockApi>[0] = {}) {
  const calls = mockApi({
    "GET /api/rooms": ROOMS,
    "GET /api/reservations?date=2027-03-15": json(200, {
      reservations: [
        WEEKLY_SYNC,
        { ...WEEKLY_SYNC, id: "r-005", title: "Retro", status: "cancelled" },
      ],
    }),
    ...extra,
  });
  const user = userEvent.setup();
  render(<App />);
  await screen.findByRole("cell", { name: "Andes" });
  await user.type(screen.getByLabelText("Reservations date"), "2027-03-15");
  await user.click(screen.getByRole("button", { name: "Show reservations" }));
  await screen.findByRole("row", { name: /Weekly sync/ });
  return { user, calls };
}

describe("reschedule", () => {
  it("offers Reschedule only for active reservations", async () => {
    await showWeeklySync();

    expect(
      screen.getByRole("button", { name: "Reschedule Weekly sync" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Reschedule Retro" }),
    ).not.toBeInTheDocument();
  });

  it("reveals the new date and time fields only after choosing Reschedule", async () => {
    const { user } = await showWeeklySync();
    expect(screen.queryByLabelText("New date")).not.toBeInTheDocument();

    await user.click(
      screen.getByRole("button", { name: "Reschedule Weekly sync" }),
    );

    expect(screen.getByLabelText("New date")).toHaveFocus();
    expect(screen.getByLabelText("New start time")).toBeInTheDocument();
    expect(screen.getByLabelText("New end time")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Confirm reschedule" }),
    ).toBeInTheDocument();
  });

  it("sends the filled fields, updates the row and announces Rescheduled", async () => {
    const moved = { ...WEEKLY_SYNC, start: "10:00", end: "11:00" };
    const { user, calls } = await showWeeklySync({
      "PATCH /api/reservations/r-001": json(200, moved),
    });

    await user.click(
      screen.getByRole("button", { name: "Reschedule Weekly sync" }),
    );
    await user.type(screen.getByLabelText("New start time"), "10:00");
    await user.type(screen.getByLabelText("New end time"), "11:00");
    await user.click(
      screen.getByRole("button", { name: "Confirm reschedule" }),
    );

    expect(await screen.findByRole("status")).toHaveTextContent("Rescheduled");
    const row = screen.getByRole("row", { name: /Weekly sync/ });
    expect(
      within(row)
        .getAllByRole("cell")
        .map((cell) => cell.textContent)
        .slice(1, 3),
    ).toEqual(["10:00", "11:00"]);
    expect(calls.at(-1)).toEqual({
      method: "PATCH",
      path: "/api/reservations/r-001",
      body: { start: "10:00", end: "11:00" },
    });
    expect(screen.queryByLabelText("New date")).not.toBeInTheDocument();
  });

  it("sends a new date as well", async () => {
    const { user, calls } = await showWeeklySync({
      "PATCH /api/reservations/r-001": json(200, {
        ...WEEKLY_SYNC,
        date: "2027-03-16",
      }),
    });

    await user.click(
      screen.getByRole("button", { name: "Reschedule Weekly sync" }),
    );
    await user.type(screen.getByLabelText("New date"), "2027-03-16");
    await user.click(
      screen.getByRole("button", { name: "Confirm reschedule" }),
    );

    expect(await screen.findByRole("status")).toHaveTextContent(
      "Rescheduled Weekly sync to 2027-03-16",
    );
    expect(calls.at(-1)?.body).toEqual({ date: "2027-03-16" });
  });

  it("shows the server message on a conflict, keeps the row and the form", async () => {
    const { user } = await showWeeklySync({
      "PATCH /api/reservations/r-001": apiError(
        409,
        "reservation_conflict",
        "The room Andes is already booked during part of that time.",
        null,
      ),
    });

    await user.click(
      screen.getByRole("button", { name: "Reschedule Weekly sync" }),
    );
    await user.type(screen.getByLabelText("New start time"), "10:30");
    await user.click(
      screen.getByRole("button", { name: "Confirm reschedule" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "already booked",
    );
    const row = screen.getByRole("row", { name: /Weekly sync/ });
    expect(within(row).getAllByRole("cell")[1]).toHaveTextContent("09:00");
    expect(screen.getByLabelText("New start time")).toHaveValue("10:30");
  });

  it("lets the API reject an empty change", async () => {
    const { user, calls } = await showWeeklySync({
      "PATCH /api/reservations/r-001": apiError(
        422,
        "invalid_request",
        "At least one field is required.",
        null,
      ),
    });

    await user.click(
      screen.getByRole("button", { name: "Reschedule Weekly sync" }),
    );
    await user.click(
      screen.getByRole("button", { name: "Confirm reschedule" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "At least one field",
    );
    expect(calls.at(-1)?.body).toEqual({});
  });
});
