import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { apiError, json, mockApi } from "./test-support/mockApi";
import {
  ANDES,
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

describe("find a room and book", () => {
  it("lists available rooms, each with a Book button naming the room", async () => {
    mockApi({
      "GET /api/rooms": ROOMS,
      [FIND]: json(200, {
        date: "2027-03-15",
        start: "09:00",
        end: "10:00",
        attendees: 3,
        rooms: [TITICACA],
      }),
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });

    await searchRooms(user);

    expect(
      await screen.findByRole("button", { name: "Book Titicaca" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Book Andes" }),
    ).not.toBeInTheDocument();
  });

  it("says No rooms when nothing is available", async () => {
    mockApi({
      "GET /api/rooms": ROOMS,
      [FIND]: json(200, {
        date: "2027-03-15",
        start: "09:00",
        end: "10:00",
        attendees: 3,
        rooms: [],
      }),
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });

    await searchRooms(user);

    expect(await screen.findByText(/No rooms are available/)).toBe(
      screen.getByRole("status"),
    );
  });

  it("submits the search with the Enter key from a field", async () => {
    mockApi({
      "GET /api/rooms": ROOMS,
      [FIND]: json(200, {
        date: "2027-03-15",
        start: "09:00",
        end: "10:00",
        attendees: 3,
        rooms: [ANDES],
      }),
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });
    await user.type(screen.getByLabelText("Date"), "2027-03-15");
    await user.type(screen.getByLabelText("Start time"), "09:00");
    await user.type(screen.getByLabelText("End time"), "10:00");

    await user.type(screen.getByLabelText("Attendees"), "3{Enter}");

    expect(
      await screen.findByRole("button", { name: "Book Andes" }),
    ).toBeInTheDocument();
  });

  it("reveals Title and Confirm booking after Book, books the searched slot and reports Booked", async () => {
    const created = {
      ...WEEKLY_SYNC,
      id: "r-010",
      room_id: "titicaca",
      title: "Kick-off",
      attendees: 3,
    };
    const calls = mockApi({
      "GET /api/rooms": ROOMS,
      [FIND]: json(200, {
        date: "2027-03-15",
        start: "09:00",
        end: "10:00",
        attendees: 3,
        rooms: [ANDES, TITICACA],
      }),
      "POST /api/reservations": json(201, created),
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });
    await searchRooms(user);

    await user.click(
      await screen.findByRole("button", { name: "Book Titicaca" }),
    );
    expect(screen.getByLabelText("Title")).toHaveFocus();
    await user.type(screen.getByLabelText("Title"), "Kick-off");
    await user.type(screen.getByLabelText("Date"), "9");
    await user.click(screen.getByRole("button", { name: "Confirm booking" }));

    expect(
      await screen.findByText(
        /Booked Titicaca on 2027-03-15 from 09:00 to 10:00/,
      ),
    ).toBe(screen.getByRole("status"));
    expect(calls[2]).toEqual({
      method: "POST",
      path: "/api/reservations",
      body: {
        room_id: "titicaca",
        date: "2027-03-15",
        start: "09:00",
        end: "10:00",
        title: "Kick-off",
        attendees: 3,
      },
    });
    expect(screen.queryByLabelText("Title")).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Book Titicaca" }),
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Book Andes" }),
    ).toBeInTheDocument();
  });

  it("shows a booking conflict in an alert and keeps the booking form", async () => {
    mockApi({
      "GET /api/rooms": ROOMS,
      [FIND]: json(200, {
        date: "2027-03-15",
        start: "09:00",
        end: "10:00",
        attendees: 3,
        rooms: [ANDES],
      }),
      "POST /api/reservations": apiError(
        409,
        "reservation_conflict",
        "The room Andes is already booked during part of that time.",
        null,
      ),
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });
    await searchRooms(user);
    await user.click(await screen.findByRole("button", { name: "Book Andes" }));

    await user.type(screen.getByLabelText("Title"), "Planning");
    await user.click(screen.getByRole("button", { name: "Confirm booking" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "already booked during part of that time",
    );
    expect(screen.getByLabelText("Title")).toHaveValue("Planning");
    expect(
      screen.getByRole("button", { name: "Confirm booking" }),
    ).toBeEnabled();
  });
});
