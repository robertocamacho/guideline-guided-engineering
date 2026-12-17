import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import "@testing-library/jest-dom/vitest";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { api } from "./api";

const rooms = [
  { id: "andes", name: "Andes", capacity: 8 },
  { id: "atacama", name: "Atacama", capacity: 4 },
];
const reservation = {
  id: "booking-10",
  room_id: "andes",
  date: "2027-03-15",
  start: "09:00",
  end: "10:00",
  title: "Planning",
  attendees: 4,
  status: "active",
};
function json(value: unknown, status = 200) {
  return new Response(JSON.stringify(value), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}
const fetchMock =
  vi.fn<(path: string, init?: RequestInit) => Promise<Response>>();

beforeEach(() => {
  fetchMock.mockReset();
  fetchMock.mockImplementation((path) => {
    if (path === "/api/rooms") return Promise.resolve(json({ rooms }));
    if (path.startsWith("/api/availability"))
      return Promise.resolve(json({ rooms }));
    if (path.startsWith("/api/reservations?"))
      return Promise.resolve(json({ reservations: [reservation] }));
    if (path.endsWith("/cancel"))
      return Promise.resolve(json({ ...reservation, status: "cancelled" }));
    return Promise.resolve(json(reservation, 201));
  });
  vi.stubGlobal("fetch", fetchMock);
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

async function ready() {
  render(<App />);
  await within(
    screen.getByRole("table", { name: "Registered rooms" }),
  ).findByText("Andes");
}
function click(name: string | RegExp) {
  fireEvent.click(screen.getByRole("button", { name }));
}

describe("office workflows", () => {
  it("searches a captured interval, books a room, lists and cancels the reservation", async () => {
    await ready();
    click("Find rooms");
    await screen.findByRole("button", { name: "Book Andes" });
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/availability?date=2027-03-15&start=09%3A00&end=10%3A00&attendees=4",
      {},
    );
    click("Book Andes");
    expect(screen.getByLabelText("Title")).toHaveFocus();
    // Editing search controls must not silently change the selected result's interval.
    fireEvent.change(screen.getByLabelText("Start time"), {
      target: { value: "11:00" },
    });
    fireEvent.change(screen.getByLabelText("Title"), {
      target: { value: "Planning" },
    });
    click("Confirm booking");
    await screen.findByText(/Booked Andes/);
    const bookingCall = fetchMock.mock.calls.find(
      ([path]) => path === "/api/reservations",
    );
    expect(bookingCall?.[1]?.body).toBe(
      JSON.stringify({
        date: "2027-03-15",
        start: "09:00",
        end: "10:00",
        attendees: 4,
        room_id: "andes",
        title: "Planning",
      }),
    );
    expect(screen.queryByLabelText("Title")).not.toBeInTheDocument();
    click("Show reservations");
    await screen.findByText("Planning");
    click("Cancel Planning");
    await screen.findByText("cancelled");
    expect(
      screen.queryByRole("button", { name: "Cancel Planning" }),
    ).not.toBeInTheDocument();
  });

  it("registers a room and updates the table with the server's trimmed name", async () => {
    await ready();
    const newRoom = { id: "lima-2", name: "Lima", capacity: 10 };
    fetchMock.mockImplementation((path, init) =>
      Promise.resolve(
        json(
          path === "/api/rooms" && init?.method === "POST"
            ? newRoom
            : { rooms: [...rooms, newRoom] },
          init?.method === "POST" ? 201 : 200,
        ),
      ),
    );
    fireEvent.change(screen.getByLabelText("Room ID"), {
      target: { value: "lima-2" },
    });
    fireEvent.change(screen.getByLabelText("Name"), {
      target: { value: "  Lima  " },
    });
    fireEvent.change(screen.getByLabelText("Capacity"), {
      target: { value: "10" },
    });
    click("Register room");
    await screen.findByText("Lima registered.");
    expect(
      within(screen.getByRole("table", { name: "Registered rooms" })).getByText(
        "Lima",
      ),
    ).toBeInTheDocument();
    expect(screen.getByLabelText("Room ID")).toHaveValue("");
  });

  it("announces pending requests and empty results", async () => {
    await ready();
    let resolveRequest: ((response: Response) => void) | undefined;
    fetchMock.mockImplementationOnce(
      () =>
        new Promise((resolve) => {
          resolveRequest = resolve;
        }),
    );
    click("Find rooms");
    expect(screen.getByText("Loading…")).toHaveAttribute("role", "status");
    expect(screen.getByRole("button", { name: /Find rooms/ })).toBeDisabled();
    await act(async () => {
      resolveRequest?.(json({ rooms: [] }));
      await Promise.resolve();
    });
    await screen.findByText(/No rooms/);
    fetchMock.mockResolvedValueOnce(json({ reservations: [] }));
    click("Show reservations");
    await screen.findByText(/No reservations/);
  });

  it("shows server errors and recovers without losing the booking title", async () => {
    await ready();
    click("Find rooms");
    await screen.findByRole("button", { name: "Book Andes" });
    click("Book Andes");
    fireEvent.change(screen.getByLabelText("Title"), {
      target: { value: "Planning" },
    });
    fetchMock.mockResolvedValueOnce(
      json(
        {
          error: {
            code: "reservation_conflict",
            message: "This room is already booked at that time.",
            field: null,
          },
        },
        409,
      ),
    );
    click("Confirm booking");
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "This room is already booked at that time.",
    );
    expect(screen.getByLabelText("Title")).toHaveValue("Planning");
    click("Dismiss");
    expect(screen.queryByLabelText("Title")).not.toBeInTheDocument();
    click("Find rooms");
    await screen.findByText("2 rooms available");
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("keeps the page usable after a failed search and a failed cancellation", async () => {
    await ready();
    fetchMock.mockRejectedValueOnce(new Error("Connection interrupted."));
    click("Find rooms");
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Connection interrupted.",
    );
    click("Find rooms");
    await screen.findByRole("button", { name: "Book Andes" });
    click("Show reservations");
    await screen.findByText("Planning");
    fetchMock.mockResolvedValueOnce(
      json({ error: { message: "Please try again." } }, 422),
    );
    click("Cancel Planning");
    await screen.findByRole("alert");
    expect(
      screen.getByRole("button", { name: "Cancel Planning" }),
    ).toBeEnabled();
    click("Cancel Planning");
    await screen.findByText("cancelled");
  });

  it("allows room registration after an initial load error", async () => {
    fetchMock.mockRejectedValueOnce(new Error("Unable to load rooms."));
    render(<App />);
    await screen.findByRole("alert");
    expect(screen.getByRole("button", { name: "Register room" })).toBeEnabled();
    fireEvent.change(screen.getByLabelText("Room ID"), {
      target: { value: "new-room" },
    });
    fireEvent.change(screen.getByLabelText("Name"), {
      target: { value: "New" },
    });
    fireEvent.change(screen.getByLabelText("Capacity"), {
      target: { value: "8" },
    });
    fetchMock.mockResolvedValueOnce(
      json({ id: "new-room", name: "New", capacity: 8 }, 201),
    );
    click("Register room");
    await screen.findByText("New registered.");
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("retains room inputs when registration is rejected", async () => {
    await ready();
    fireEvent.change(screen.getByLabelText("Room ID"), {
      target: { value: "andes" },
    });
    fireEvent.change(screen.getByLabelText("Name"), {
      target: { value: "Andes" },
    });
    fireEvent.change(screen.getByLabelText("Capacity"), {
      target: { value: "8" },
    });
    fetchMock.mockResolvedValueOnce(
      json({ error: { message: "That room ID is already registered." } }, 409),
    );
    click("Register room");
    await screen.findByRole("alert");
    expect(screen.getByLabelText("Room ID")).toHaveValue("andes");
    await waitFor(() =>
      expect(
        screen.getByRole("button", { name: "Register room" }),
      ).toBeEnabled(),
    );
  });
});

it("uses an English fallback for unexpected error responses", async () => {
  fetchMock.mockResolvedValueOnce(json({ detail: "unexpected" }, 500));
  await expect(api("/rooms")).rejects.toThrow(
    "The request failed. Please try again.",
  );
});

const weekly = {
  monday: [{ start: "08:00", end: "18:00" }],
  tuesday: [{ start: "08:00", end: "18:00" }],
  wednesday: [],
  thursday: [],
  friday: [],
  saturday: [],
  sunday: [],
};

function mockSchedule() {
  fetchMock.mockImplementation((path, init) => {
    if (path === "/api/rooms") return Promise.resolve(json({ rooms }));
    if (path.endsWith("/schedule"))
      return Promise.resolve(json({ room_id: "andes", weekly }));
    if (path.endsWith("/exceptions"))
      return Promise.resolve(json({ room_id: "andes", exceptions: [] }));
    if (init?.method === "DELETE")
      return Promise.resolve(new Response(null, { status: 204 }));
    if (init?.method === "PUT")
      return Promise.resolve(
        json({
          date: "2027-03-15",
          intervals: (
            JSON.parse(typeof init.body === "string" ? init.body : "{}") as {
              intervals: unknown;
            }
          ).intervals,
        }),
      );
    return Promise.resolve(json({ reservations: [reservation] }));
  });
}

describe("calendar and rescheduling workflows", () => {
  it("loads all weekdays, saves and removes an exception, and changes room", async () => {
    mockSchedule();
    await ready();
    click("Show schedule");
    const table = await screen.findByRole("table", {
      name: "Weekly opening hours",
    });
    expect(within(table).getAllByRole("row")).toHaveLength(8);
    expect(within(table).getAllByText("Closed")).toHaveLength(5);
    fireEvent.change(screen.getByLabelText("Exception opening"), {
      target: { value: "09:00-12:00, 14:00-18:00" },
    });
    click("Save exception");
    await screen.findByText("Exception saved for 2027-03-15.");
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/rooms/andes/exceptions/2027-03-15",
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          intervals: [
            { start: "09:00", end: "12:00" },
            { start: "14:00", end: "18:00" },
          ],
        }),
      },
    );
    expect(
      screen.getByRole("table", { name: "Calendar exceptions" }),
    ).toHaveTextContent("09:00–12:00, 14:00–18:00");
    click("Remove exception 2027-03-15");
    await screen.findByText("Exception removed for 2027-03-15.");
    expect(
      screen.queryByRole("table", { name: "Calendar exceptions" }),
    ).not.toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Schedule room"), {
      target: { value: "atacama" },
    });
    expect(
      screen.queryByRole("table", { name: "Weekly opening hours" }),
    ).not.toBeInTheDocument();
    click("Show schedule");
    await screen.findByRole("table", { name: "Weekly opening hours" });
    expect(fetchMock).toHaveBeenCalledWith("/api/rooms/atacama/schedule", {});
  });

  it("handles invalid exception text and server conflict, then saves an empty closure", async () => {
    mockSchedule();
    await ready();
    click("Show schedule");
    await screen.findByRole("table", { name: "Weekly opening hours" });
    fireEvent.change(screen.getByLabelText("Exception opening"), {
      target: { value: "bad input" },
    });
    click("Save exception");
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Use opening intervals",
    );
    expect(screen.getByLabelText("Exception opening")).toHaveValue("bad input");
    fireEvent.change(screen.getByLabelText("Exception opening"), {
      target: { value: "" },
    });
    fetchMock.mockResolvedValueOnce(
      json(
        {
          error: {
            message: "The opening change would exclude an active reservation.",
          },
        },
        409,
      ),
    );
    click("Save exception");
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "exclude an active reservation",
    );
    expect(
      screen.getByRole("button", { name: "Save exception" }),
    ).toBeEnabled();
    click("Save exception");
    await screen.findByText("Exception saved for 2027-03-15.");
    expect(
      screen.getByRole("table", { name: "Calendar exceptions" }),
    ).toHaveTextContent("Closed");
    expect(fetchMock).toHaveBeenLastCalledWith(
      "/api/rooms/andes/exceptions/2027-03-15",
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ intervals: [] }),
      },
    );
  });

  it("recovers after a schedule load failure", async () => {
    mockSchedule();
    await ready();
    fetchMock.mockRejectedValueOnce(new Error("Unable to load the schedule."));
    click("Show schedule");
    await screen.findByRole("alert");
    expect(screen.getByRole("button", { name: "Show schedule" })).toBeEnabled();
    click("Show schedule");
    await screen.findByRole("table", { name: "Weekly opening hours" });
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("reschedules to a different date and updates the row with server values", async () => {
    await ready();
    click("Show reservations");
    await screen.findByText("Planning");
    click("Reschedule Planning");
    expect(screen.getByLabelText("New start time")).toHaveFocus();
    expect(screen.getByLabelText("New date")).toHaveValue("2027-03-15");
    fireEvent.change(screen.getByLabelText("New date"), {
      target: { value: "2027-03-16" },
    });
    fireEvent.change(screen.getByLabelText("New start time"), {
      target: { value: "10:00" },
    });
    fireEvent.change(screen.getByLabelText("New end time"), {
      target: { value: "11:00" },
    });
    fetchMock.mockResolvedValueOnce(
      json({
        ...reservation,
        date: "2027-03-16",
        start: "10:00",
        end: "11:00",
      }),
    );
    click("Confirm reschedule");
    await screen.findByText(/Rescheduled Planning/);
    expect(fetchMock).toHaveBeenLastCalledWith("/api/reservations/booking-10", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        date: "2027-03-16",
        start: "10:00",
        end: "11:00",
      }),
    });
    const row = within(screen.getByRole("row", { name: /Planning/ }));
    expect(row.getByRole("cell", { name: "2027-03-16" })).toBeInTheDocument();
    expect(row.getByRole("cell", { name: "10:00" })).toBeInTheDocument();
    expect(row.getByRole("cell", { name: "11:00" })).toBeInTheDocument();
    expect(screen.queryByLabelText("New date")).not.toBeInTheDocument();
  });

  it("keeps reschedule inputs after an error and supports dismissal and cancellation", async () => {
    await ready();
    click("Show reservations");
    await screen.findByText("Planning");
    click("Reschedule Planning");
    fireEvent.change(screen.getByLabelText("New start time"), {
      target: { value: "09:15" },
    });
    fetchMock.mockResolvedValueOnce(
      json(
        { error: { message: "This room is already booked at that time." } },
        409,
      ),
    );
    click("Confirm reschedule");
    await screen.findByRole("alert");
    expect(screen.getByLabelText("New start time")).toHaveValue("09:15");
    expect(screen.getByRole("row", { name: /Planning/ })).toHaveTextContent(
      "09:00",
    );
    click("Dismiss");
    expect(screen.queryByLabelText("New date")).not.toBeInTheDocument();
    click("Reschedule Planning");
    click("Cancel Planning");
    await screen.findByText("cancelled");
    expect(screen.queryByLabelText("New date")).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Reschedule Planning" }),
    ).not.toBeInTheDocument();
  });
});
