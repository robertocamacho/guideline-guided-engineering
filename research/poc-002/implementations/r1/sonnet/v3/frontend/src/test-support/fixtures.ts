import userEvent from "@testing-library/user-event";
import { screen } from "@testing-library/react";
import { json } from "./mockApi";

export const ANDES = { id: "andes", name: "Andes", capacity: 8 };
export const TITICACA = { id: "titicaca", name: "Titicaca", capacity: 12 };
export const ROOMS = json(200, { rooms: [ANDES, TITICACA] });
export const FIND =
  "GET /api/availability?date=2027-03-15&start=09%3A00&end=10%3A00&attendees=3";

export const WEEKLY_SYNC = {
  id: "r-001",
  room_id: "andes",
  date: "2027-03-15",
  start: "09:00",
  end: "10:00",
  title: "Weekly sync",
  attendees: 6,
  status: "active",
};

export type User = ReturnType<typeof userEvent.setup>;

export async function searchRooms(user: User) {
  await user.type(screen.getByLabelText("Date"), "2027-03-15");
  await user.type(screen.getByLabelText("Start time"), "09:00");
  await user.type(screen.getByLabelText("End time"), "10:00");
  await user.type(screen.getByLabelText("Attendees"), "3");
  await user.click(screen.getByRole("button", { name: "Find rooms" }));
}

export const WEEK = {
  monday: [
    { start: "07:00", end: "12:00" },
    { start: "13:00", end: "19:00" },
  ],
  tuesday: [{ start: "08:00", end: "18:00" }],
  wednesday: [{ start: "08:00", end: "18:00" }],
  thursday: [{ start: "08:00", end: "18:00" }],
  friday: [{ start: "08:00", end: "18:00" }],
  saturday: [],
  sunday: [],
};
