import {
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import type { Reservation, Room, RoomException } from "./types";

interface Fake {
  rooms: Room[];
  reservations: Reservation[];
  calls: { method: string; url: string; body: unknown }[];
  fail: boolean;
  exceptions: RoomException[];
}

function json(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function apiError(status: number, code: string, message: string) {
  return json(status, { error: { code, message, field: null } });
}

function install(fake: Fake) {
  vi.stubGlobal(
    "fetch",
    vi.fn((input: string, init?: RequestInit) => {
      const method = init?.method ?? "GET";
      const body = init?.body
        ? (JSON.parse(init.body as string) as unknown)
        : null;
      fake.calls.push({ method, url: input, body });
      if (fake.fail) return Promise.reject(new TypeError("offline"));
      return Promise.resolve(route(fake, method, input, body));
    }),
  );
}

function route(
  fake: Fake,
  method: string,
  url: string,
  body: unknown,
): Response {
  if (url === "/api/rooms" && method === "GET")
    return json(200, { rooms: fake.rooms });
  if (url === "/api/rooms") {
    const room = body as Room;
    if (fake.rooms.some((r) => r.id === room.id)) {
      return apiError(
        409,
        "room_exists",
        "A room with this id is already registered.",
      );
    }
    fake.rooms.push(room);
    return json(201, room);
  }
  if (url.startsWith("/api/availability")) {
    const params = new URL(url, "http://x").searchParams;
    const taken = fake.reservations.some(
      (r) =>
        r.status === "active" &&
        r.start < params.get("end")! &&
        r.end > params.get("start")!,
    );
    const rooms = fake.rooms.filter(
      (r) => r.capacity >= Number(params.get("attendees")),
    );
    return json(200, { rooms: taken ? rooms.slice(1) : rooms });
  }
  if (url.startsWith("/api/reservations?")) {
    return json(200, { reservations: fake.reservations });
  }
  if (url === "/api/reservations") {
    const made = {
      id: "r-100",
      status: "active",
      ...(body as object),
    } as Reservation;
    fake.reservations.push(made);
    return json(201, made);
  }
  const extra = routeSchedules(fake, method, url, body);
  if (extra) return extra;
  const cancel = /^\/api\/reservations\/([^/]+)\/cancel$/.exec(url);
  const found = fake.reservations.find((r) => r.id === cancel?.[1]);
  if (!found)
    return apiError(
      404,
      "reservation_not_found",
      "The reservation does not exist.",
    );
  found.status = "cancelled";
  return json(200, found);
}

const DAYS = [
  "monday",
  "tuesday",
  "wednesday",
  "thursday",
  "friday",
  "saturday",
  "sunday",
];

function routeSchedules(
  fake: Fake,
  method: string,
  url: string,
  body: unknown,
): Response | null {
  if (/^\/api\/rooms\/[^/]+\/schedule$/.test(url)) {
    return json(200, {
      room_id: "andes",
      weekly: Object.fromEntries(
        DAYS.map((d) => [
          d,
          d === "sunday" ? [] : [{ start: "08:00", end: "20:00" }],
        ]),
      ),
    });
  }
  if (/^\/api\/rooms\/[^/]+\/exceptions$/.test(url)) {
    return json(200, { room_id: "andes", exceptions: fake.exceptions });
  }
  const put = /^\/api\/rooms\/[^/]+\/exceptions\/(.+)$/.exec(url);
  if (put && method === "PUT") {
    const intervals = (body as { intervals: { start: string; end: string }[] })
      .intervals;
    if (intervals.some((i) => i.end === "")) {
      return apiError(422, "invalid_request", "Each interval is malformed.");
    }
    const saved = { date: decodeURIComponent(put[1] ?? ""), intervals };
    fake.exceptions = [...fake.exceptions, saved];
    return json(200, saved);
  }
  const patch = /^\/api\/reservations\/([^/]+)$/.exec(url);
  if (patch && method === "PATCH") {
    const found = fake.reservations.find((r) => r.id === patch[1]);
    const change = body as Partial<Reservation>;
    if (change.start === "07:00") {
      return apiError(
        422,
        "outside_opening_hours",
        "The room is not open at the requested start time on this date.",
      );
    }
    Object.assign(found as Reservation, change);
    return json(200, found);
  }
  return null;
}

const andes: Room = { id: "andes", name: "Andes", capacity: 8 };
const atacama: Room = { id: "atacama", name: "Atacama", capacity: 4 };
const sync: Reservation = {
  id: "r-001",
  room_id: "andes",
  date: "2027-03-15",
  start: "09:00",
  end: "10:00",
  title: "Weekly sync",
  attendees: 6,
  status: "active",
};

let fake: Fake;

function type(label: string, value: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
}

beforeEach(() => {
  fake = {
    rooms: [andes, atacama],
    reservations: [{ ...sync }],
    calls: [],
    fail: false,
    exceptions: [],
  };
  install(fake);
});

afterEach(() => {
  vi.unstubAllGlobals();
});

function search(
  date = "2027-03-15",
  start = "11:00",
  end = "12:00",
  attendees = "2",
) {
  type("Date", date);
  type("Start time", start);
  type("End time", end);
  type("Attendees", attendees);
  fireEvent.click(screen.getByRole("button", { name: "Find rooms" }));
}

describe("rooms", () => {
  it("lists rooms from the API", async () => {
    render(<App />);
    expect(await screen.findByText("Atacama")).toBeInTheDocument();
    expect(screen.getByText("andes")).toBeInTheDocument();
  });

  it("shows No rooms when none are registered", async () => {
    fake.rooms = [];
    render(<App />);
    expect(await screen.findByText(/No rooms/)).toBeInTheDocument();
  });

  it("registers a room and shows it in the table", async () => {
    render(<App />);
    await screen.findByText("Atacama");
    type("Room ID", "misti");
    type("Name", "Misti");
    type("Capacity", "6");
    fireEvent.click(screen.getByRole("button", { name: "Register room" }));
    expect(await screen.findByText("Misti")).toBeInTheDocument();
    expect(fake.calls.at(-2)?.body).toEqual({
      id: "misti",
      name: "Misti",
      capacity: 6,
    });
    expect(screen.getByLabelText("Room ID")).toHaveValue("");
  });

  it("shows the server message for a duplicate room and stays usable", async () => {
    render(<App />);
    await screen.findByText("Atacama");
    type("Room ID", "andes");
    type("Name", "Again");
    type("Capacity", "abc");
    fireEvent.click(screen.getByRole("button", { name: "Register room" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "already registered",
    );
    expect(fake.calls.at(-1)?.body).toEqual({
      id: "andes",
      name: "Again",
      capacity: "abc",
    });
    fireEvent.click(screen.getByRole("button", { name: "Register room" }));
    expect(await screen.findByRole("alert")).toBeInTheDocument();
  });
});

describe("find and book", () => {
  it("books a room and refreshes the results", async () => {
    render(<App />);
    await screen.findByText("Atacama");
    search();
    fireEvent.click(await screen.findByRole("button", { name: "Book Andes" }));
    expect(screen.getByLabelText("Title")).toBeInTheDocument();
    type("Title", "Planning");
    fireEvent.click(screen.getByRole("button", { name: "Confirm booking" }));
    expect(await screen.findByText(/Booked Andes/)).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("Booked");
    expect(screen.queryByLabelText("Title")).not.toBeInTheDocument();
    expect(fake.calls.find((c) => c.url === "/api/reservations")?.body).toEqual(
      {
        room_id: "andes",
        date: "2027-03-15",
        start: "11:00",
        end: "12:00",
        title: "Planning",
        attendees: 2,
      },
    );
  });

  it("refreshes a shown reservation list after booking", async () => {
    render(<App />);
    await screen.findByText("Atacama");
    type("Reservations date", "2027-03-15");
    fireEvent.click(screen.getByRole("button", { name: "Show reservations" }));
    await screen.findByText("Weekly sync");
    search();
    fireEvent.click(
      await screen.findByRole("button", { name: "Book Atacama" }),
    );
    type("Title", "Extra");
    fireEvent.click(screen.getByRole("button", { name: "Confirm booking" }));
    expect(await screen.findByText("Extra")).toBeInTheDocument();
  });

  it("reports No rooms for empty results", async () => {
    render(<App />);
    await screen.findByText("Atacama");
    search("2027-03-15", "11:00", "12:00", "50");
    expect(await screen.findByText(/No rooms available/)).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: /^Book/ }),
    ).not.toBeInTheDocument();
  });

  it("shows API errors on booking and keeps the form", async () => {
    render(<App />);
    await screen.findByText("Atacama");
    search();
    fireEvent.click(await screen.findByRole("button", { name: "Book Andes" }));
    fake.fail = true;
    fireEvent.click(screen.getByRole("button", { name: "Confirm booking" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Could not reach the server",
    );
    expect(screen.getByLabelText("Title")).toBeInTheDocument();
  });
});

describe("reservations", () => {
  async function show() {
    render(<App />);
    await screen.findByText("Atacama");
    type("Reservations date", "2027-03-15");
    fireEvent.click(screen.getByRole("button", { name: "Show reservations" }));
    return screen.findByText("Weekly sync");
  }

  it("lists reservations and cancels one", async () => {
    await show();
    const row = screen.getByRole("row", { name: /Weekly sync/ });
    expect(within(row).getByText("active")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Cancel Weekly sync" }));
    expect(
      await within(screen.getByRole("row", { name: /Weekly sync/ })).findByText(
        "cancelled",
      ),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: /Cancel Weekly/ }),
    ).not.toBeInTheDocument();
  });

  it("reports No reservations", async () => {
    fake.reservations = [];
    render(<App />);
    await screen.findByText("Atacama");
    type("Reservations date", "2027-03-16");
    fireEvent.click(screen.getByRole("button", { name: "Show reservations" }));
    expect(await screen.findByText(/No reservations/)).toBeInTheDocument();
  });

  it("shows an error when cancelling a vanished reservation", async () => {
    await show();
    fake.reservations = [];
    fireEvent.click(screen.getByRole("button", { name: "Cancel Weekly sync" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "does not exist",
    );
  });

  it("shows Loading while a request is pending", async () => {
    let release: (r: Response) => void = () => undefined;
    vi.stubGlobal(
      "fetch",
      vi.fn(() => new Promise<Response>((resolve) => (release = resolve))),
    );
    render(<App />);
    await waitFor(() =>
      expect(screen.getByRole("status")).toHaveTextContent("Loading"),
    );
    release(json(200, { rooms: [andes] }));
    expect(await screen.findByText("Andes")).toBeInTheDocument();
    expect(screen.getByRole("status")).not.toHaveTextContent("Loading");
  });

  it("handles responses that are not JSON", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(() => Promise.resolve(new Response("oops", { status: 500 }))),
    );
    render(<App />);
    expect(await screen.findByRole("alert")).toHaveTextContent("status 500");
  });
});

describe("room schedule", () => {
  it("shows the weekly schedule with Closed days", async () => {
    render(<App />);
    await screen.findByText("Atacama");
    await waitFor(() =>
      expect(screen.getByLabelText("Schedule room")).toHaveValue("andes"),
    );
    fireEvent.change(screen.getByLabelText("Schedule room"), {
      target: { value: "atacama" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Show schedule" }));
    const table = await screen.findByRole("table", {
      name: /Weekly schedule/,
    });
    expect(
      within(table).getByRole("row", { name: /monday/ }),
    ).toHaveTextContent("08:00–20:00");
    expect(
      within(table).getByRole("row", { name: /sunday/ }),
    ).toHaveTextContent("Closed");
    expect(fake.calls.at(-2)?.url).toBe("/api/rooms/atacama/schedule");
  });

  it("saves an exception and lists it", async () => {
    render(<App />);
    await screen.findByText("Atacama");
    fireEvent.click(screen.getByRole("button", { name: "Show schedule" }));
    await screen.findByRole("table", { name: /Weekly schedule/ });
    type("Exception date", "2027-04-02");
    type("Exception opening", "09:00-12:00, 14:00 - 18:00");
    fireEvent.click(screen.getByRole("button", { name: "Save exception" }));
    const table = await screen.findByRole("table", {
      name: /Calendar exceptions/,
    });
    expect(table).toHaveTextContent("09:00–12:00, 14:00–18:00");
    const put = fake.calls.find((c) => c.method === "PUT");
    expect(put?.url).toBe("/api/rooms/andes/exceptions/2027-04-02");
    expect(put?.body).toEqual({
      intervals: [
        { start: "09:00", end: "12:00" },
        { start: "14:00", end: "18:00" },
      ],
    });
    expect(screen.getByRole("status")).toHaveTextContent("Saved exception");
  });

  it("closes a date with an empty opening and reports errors", async () => {
    render(<App />);
    await screen.findByText("Atacama");
    fireEvent.click(screen.getByRole("button", { name: "Save exception" }));
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Saved exception",
    );
    const put = fake.calls.find((c) => c.method === "PUT");
    expect(put?.url).toBe("/api/rooms/andes/exceptions/-");
    expect(put?.body).toEqual({ intervals: [] });
    type("Exception opening", "09:00");
    fireEvent.click(screen.getByRole("button", { name: "Save exception" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("malformed");
  });
});

describe("reschedule", () => {
  async function open() {
    render(<App />);
    await screen.findByText("Atacama");
    type("Reservations date", "2027-03-15");
    fireEvent.click(screen.getByRole("button", { name: "Show reservations" }));
    fireEvent.click(
      await screen.findByRole("button", { name: "Reschedule Weekly sync" }),
    );
  }

  it("moves a reservation and shows the new values", async () => {
    await open();
    expect(screen.getByLabelText("New start time")).toHaveValue("09:00");
    type("New start time", "09:30");
    type("New end time", "10:30");
    fireEvent.click(screen.getByRole("button", { name: "Confirm reschedule" }));
    await waitFor(() =>
      expect(screen.getByRole("status")).toHaveTextContent("Rescheduled"),
    );
    const patch = fake.calls.find((c) => c.method === "PATCH");
    expect(patch?.url).toBe("/api/reservations/r-001");
    expect(patch?.body).toEqual({
      date: "2027-03-15",
      start: "09:30",
      end: "10:30",
    });
    expect(screen.getByRole("row", { name: /Weekly sync/ })).toHaveTextContent(
      "09:30",
    );
    expect(screen.queryByLabelText("New date")).not.toBeInTheDocument();
  });

  it("keeps the form open and shows the server message on failure", async () => {
    await open();
    type("New start time", "07:00");
    fireEvent.click(screen.getByRole("button", { name: "Confirm reschedule" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("not open");
    expect(screen.getByLabelText("New start time")).toHaveValue("07:00");
  });
});
