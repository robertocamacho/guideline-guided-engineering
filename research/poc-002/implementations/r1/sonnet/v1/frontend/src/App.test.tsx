import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";

type Handler = (url: string, init?: RequestInit) => { status?: number; body: unknown };

function mockApi(handler: Handler) {
  const fn = vi.fn(async (url: string, init?: RequestInit) => {
    const { status = 200, body } = handler(url, init);
    return new Response(JSON.stringify(body), { status });
  });
  vi.stubGlobal("fetch", fn);
  return fn;
}

const rooms = [
  { id: "andes", name: "Andes", capacity: 8 },
  { id: "titicaca", name: "Titicaca", capacity: 12 },
];
const reservation = {
  id: "r-001", room_id: "andes", date: "2027-03-15", start: "09:00", end: "10:00",
  title: "Weekly sync", attendees: 6, status: "active",
};

beforeEach(() => vi.unstubAllGlobals());
afterEach(() => vi.unstubAllGlobals());

describe("App", () => {
  it("lists rooms and registers a new one", async () => {
    const calls: string[] = [];
    mockApi((url, init) => {
      calls.push(`${init?.method ?? "GET"} ${url}`);
      if (init?.method === "POST") return { status: 201, body: { id: "new-1", name: "New", capacity: 5 } };
      return { body: { rooms } };
    });
    const user = userEvent.setup();
    render(<App />);
    expect(await screen.findByRole("cell", { name: "Titicaca" })).toBeInTheDocument();
    await user.type(screen.getByLabelText("Room ID"), "new-1");
    await user.type(screen.getByLabelText("Name"), "New");
    await user.type(screen.getByLabelText("Capacity"), "5");
    await user.click(screen.getByRole("button", { name: "Register room" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Registered");
    expect(calls).toContain("POST /api/rooms");
  });

  it("shows the server message in an alert and stays usable", async () => {
    mockApi((_url, init) =>
      init?.method === "POST"
        ? { status: 409, body: { error: { code: "room_exists", message: "A room with this id is already registered.", field: "id" } } }
        : { body: { rooms } },
    );
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });
    await user.type(screen.getByLabelText("Room ID"), "andes");
    await user.click(screen.getByRole("button", { name: "Register room" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("already registered");
    expect(screen.getByRole("button", { name: "Register room" })).toBeEnabled();
  });

  it("finds, books and reports Booked", async () => {
    let posted: unknown = null;
    mockApi((url, init) => {
      if (url.startsWith("/api/availability")) return { body: { rooms: [rooms[1]] } };
      if (url === "/api/reservations" && init?.method === "POST") {
        posted = JSON.parse(String(init.body));
        return { status: 201, body: { ...reservation, id: "r-010", room_id: "titicaca", title: "Lunch" } };
      }
      return { body: { rooms } };
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });
    await user.type(screen.getByLabelText("Date"), "2027-03-15");
    await user.type(screen.getByLabelText("Start time"), "09:00");
    await user.type(screen.getByLabelText("End time"), "10:00");
    await user.type(screen.getByLabelText("Attendees"), "3");
    await user.click(screen.getByRole("button", { name: "Find rooms" }));
    await user.click(await screen.findByRole("button", { name: "Book Titicaca" }));
    await user.type(screen.getByLabelText("Title"), "Lunch");
    await user.click(screen.getByRole("button", { name: "Confirm booking" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Booked");
    expect(posted).toEqual({ room_id: "titicaca", date: "2027-03-15", start: "09:00", end: "10:00", title: "Lunch", attendees: 3 });
  });

  it("shows No rooms / No reservations for empty results", async () => {
    mockApi((url) => {
      if (url.startsWith("/api/availability")) return { body: { rooms: [] } };
      if (url.startsWith("/api/reservations")) return { body: { reservations: [] } };
      return { body: { rooms } };
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });
    await user.click(screen.getByRole("button", { name: "Find rooms" }));
    expect(await screen.findByRole("status")).toHaveTextContent("No rooms");
    await user.click(screen.getByRole("button", { name: "Show reservations" }));
    expect(await screen.findByRole("status")).toHaveTextContent("No reservations");
  });

  it("cancels a reservation and shows cancelled", async () => {
    mockApi((url, init) => {
      if (url.endsWith("/cancel")) return { body: { ...reservation, status: "cancelled" } };
      if (url.startsWith("/api/reservations") && init?.method === "GET") return { body: { reservations: [reservation] } };
      return { body: { rooms } };
    });
    const user = userEvent.setup();
    render(<App />);
    await user.type(screen.getByLabelText("Reservations date"), "2027-03-15");
    await user.click(screen.getByRole("button", { name: "Show reservations" }));
    await user.click(await screen.findByRole("button", { name: "Cancel Weekly sync" }));
    const row = (await screen.findByRole("cell", { name: "cancelled" })).closest("tr")!;
    expect(within(row).queryByRole("button")).toBeNull();
  });

  it("reports network failures without breaking the page", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => { throw new TypeError("offline"); }));
    render(<App />);
    expect(await screen.findByRole("alert")).toHaveTextContent("could not be reached");
    expect(screen.getByRole("button", { name: "Find rooms" })).toBeEnabled();
  });

  it("shows a room's weekly schedule with Closed days", async () => {
    const weekly = Object.fromEntries(
      ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"].map((d) => [
        d, d === "sunday" ? [] : [{ start: "08:00", end: "18:00" }],
      ]),
    );
    mockApi((url) => {
      if (url.endsWith("/schedule")) return { body: { room_id: "andes", weekly } };
      if (url.endsWith("/exceptions")) return { body: { room_id: "andes", exceptions: [] } };
      return { body: { rooms } };
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Titicaca" });
    await user.click(screen.getByRole("button", { name: "Show schedule" }));
    const sunday = await screen.findByRole("row", { name: /Sunday/ });
    expect(within(sunday).getByText("Closed")).toBeInTheDocument();
    expect(screen.getByRole("row", { name: /Monday/ })).toHaveTextContent("08:00–18:00");
  });

  it("reschedules a reservation and shows the new values", async () => {
    const bodies: unknown[] = [];
    mockApi((url, init) => {
      if (init?.method === "PATCH") {
        bodies.push(JSON.parse(String(init.body)));
        return { body: { ...reservation, start: "11:00", end: "12:00" } };
      }
      if (url.startsWith("/api/reservations")) return { body: { reservations: [reservation] } };
      return { body: { rooms } };
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Titicaca" });
    await user.type(screen.getByLabelText("Reservations date"), "2027-03-15");
    await user.click(screen.getByRole("button", { name: "Show reservations" }));
    await user.click(await screen.findByRole("button", { name: "Reschedule Weekly sync" }));
    await user.click(screen.getByRole("button", { name: "Confirm reschedule" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Rescheduled");
    expect(bodies).toEqual([{ date: "2027-03-15", start: "09:00", end: "10:00" }]);
    expect(screen.getByRole("row", { name: /Weekly sync/ })).toHaveTextContent("11:00");
  });

  it("rejects malformed exception text locally with an alert", async () => {
    mockApi(() => ({ body: { rooms } }));
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Titicaca" });
    await user.type(screen.getByLabelText("Exception date"), "2027-06-01");
    await user.type(screen.getByLabelText("Exception opening"), "nonsense");
    await user.click(screen.getByRole("button", { name: "Save exception" }));
    expect(await screen.findByRole("alert")).toBeInTheDocument();
  });
});
