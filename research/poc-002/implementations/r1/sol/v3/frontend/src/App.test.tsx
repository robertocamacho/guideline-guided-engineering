import "@testing-library/jest-dom/vitest";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { App } from "./App";
import { FindPanel } from "./FindPanel";
import { ReservationsPanel } from "./ReservationsPanel";
import { RoomsPanel } from "./RoomsPanel";
import { en } from "./en";
import type { AvailableRooms, Reservation } from "./contracts";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const andes = { id: "andes", name: "Andes", capacity: 8 };
const availability: AvailableRooms = {
  date: "2027-03-15",
  start: "09:00",
  end: "10:00",
  attendees: 4,
  rooms: [andes, { id: "titicaca", name: "Titicaca", capacity: 12 }],
};
const active: Reservation = {
  id: "new-id",
  room_id: "andes",
  date: "2027-03-15",
  start: "09:00",
  end: "10:00",
  attendees: 4,
  title: "Team plan",
  status: "active",
};

test("a failed room fetch does not claim that the directory is empty", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn<typeof fetch>().mockRejectedValue(new TypeError("Offline")),
  );
  render(<RoomsPanel />);
  expect(await screen.findByRole("alert")).toHaveTextContent(en.networkError);
  expect(screen.queryByText(en.noRegisteredRooms)).not.toBeInTheDocument();
});

test("a successful empty room directory has explicit feedback", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn<typeof fetch>().mockResolvedValue(json({ rooms: [] })),
  );
  render(<RoomsPanel />);
  expect(await screen.findByText(en.noRegisteredRooms)).toBeVisible();
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
});
function json(value: object, status = 200) {
  return new Response(JSON.stringify(value), { status });
}

test("initial rooms load with a visible loading state and labelled controls", async () => {
  let complete: (response: Response) => void = () => {
    throw new Error("Request has not started");
  };
  vi.stubGlobal(
    "fetch",
    vi.fn<typeof fetch>().mockImplementation(
      () =>
        new Promise((resolve) => {
          complete = resolve;
        }),
    ),
  );
  render(<App />);
  expect(screen.getByText(en.loading)).toHaveAttribute("role", "status");
  expect(screen.getByRole("button", { name: en.register })).toBeDisabled();
  complete(json({ rooms: [andes] }));
  expect(
    await screen.findByRole("row", { name: "andes Andes 8" }),
  ).toBeVisible();
  expect(screen.getByRole("button", { name: en.register })).toBeEnabled();
  expect(screen.getByLabelText(en.date, { exact: true })).toBeVisible();
  expect(screen.getByLabelText(en.reservationsDate)).toBeVisible();
});

test("room registration adds the trimmed server result, preserves sorting and resets the form", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(json({ rooms: [andes] }))
      .mockResolvedValueOnce(
        json({ id: "aa", name: "New room", capacity: 2 }, 201),
      ),
  );
  render(<RoomsPanel />);
  await screen.findByRole("row", { name: "andes Andes 8" });
  fireEvent.change(screen.getByLabelText(en.roomId), {
    target: { value: "aa" },
  });
  fireEvent.change(screen.getByLabelText(en.name), {
    target: { value: " New room " },
  });
  fireEvent.change(screen.getByLabelText(en.capacity), {
    target: { value: "2" },
  });
  fireEvent.click(screen.getByRole("button", { name: en.register }));
  expect(await screen.findByText(en.registered)).toBeVisible();
  expect(screen.getAllByRole("row")[1]).toHaveTextContent("aaNew room2");
  expect(screen.getByLabelText(en.name)).toHaveValue("");
});

test("room fetch failure and registration error show alerts and retain entered fields", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockRejectedValueOnce(new TypeError("Offline"))
      .mockResolvedValueOnce(
        json(
          {
            error: {
              code: "room_exists",
              message: "Duplicate room.",
              field: "id",
            },
          },
          409,
        ),
      ),
  );
  render(<RoomsPanel />);
  expect(await screen.findByRole("alert")).toHaveTextContent(en.networkError);
  fireEvent.change(screen.getByLabelText(en.roomId), {
    target: { value: "andes" },
  });
  fireEvent.change(screen.getByLabelText(en.name), {
    target: { value: "Andes" },
  });
  fireEvent.change(screen.getByLabelText(en.capacity), {
    target: { value: "8" },
  });
  fireEvent.click(screen.getByRole("button", { name: en.register }));
  await waitFor(() => {
    expect(screen.getByRole("alert")).toHaveTextContent("Duplicate room.");
  });
  expect(screen.getByLabelText(en.roomId)).toHaveValue("andes");
  expect(screen.getByRole("button", { name: en.register })).toBeEnabled();
});

test("find and book displays success and removes only the booked room", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(json(availability))
      .mockResolvedValueOnce(json(active, 201)),
  );
  render(<FindPanel />);
  fireEvent.click(screen.getByRole("button", { name: en.findRooms }));
  fireEvent.click(await screen.findByRole("button", { name: "Book Andes" }));
  expect(screen.getByLabelText(en.title)).toHaveFocus();
  fireEvent.change(screen.getByLabelText(en.title), {
    target: { value: "Team plan" },
  });
  fireEvent.click(screen.getByRole("button", { name: en.confirm }));
  expect(await screen.findByText(en.booked)).toBeVisible();
  expect(
    screen.queryByRole("button", { name: "Book Andes" }),
  ).not.toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Book Titicaca" })).toBeVisible();
  expect(screen.queryByLabelText(en.title)).not.toBeInTheDocument();
});

test("booking conflict retains the selection and allows a successful retry", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(json(availability))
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
      .mockResolvedValueOnce(json(active, 201)),
  );
  render(<FindPanel />);
  fireEvent.click(screen.getByRole("button", { name: en.findRooms }));
  fireEvent.click(await screen.findByRole("button", { name: "Book Andes" }));
  fireEvent.change(screen.getByLabelText(en.title), {
    target: { value: "Team plan" },
  });
  fireEvent.click(screen.getByRole("button", { name: en.confirm }));
  expect(await screen.findByRole("alert")).toHaveTextContent("Already booked.");
  expect(screen.getByLabelText(en.title)).toHaveValue("Team plan");
  fireEvent.click(screen.getByRole("button", { name: en.confirm }));
  expect(await screen.findByText(en.booked)).toBeVisible();
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
});

test("empty availability and a later failed search do not retain stale book buttons", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(json({ ...availability, rooms: [] }))
      .mockRejectedValueOnce(new TypeError("Offline")),
  );
  render(<FindPanel />);
  fireEvent.click(screen.getByRole("button", { name: en.findRooms }));
  expect(await screen.findByText(en.noRooms)).toHaveAttribute("role", "status");
  fireEvent.click(screen.getByRole("button", { name: en.findRooms }));
  expect(await screen.findByRole("alert")).toHaveTextContent(en.networkError);
  expect(screen.queryByText(en.noRooms)).not.toBeInTheDocument();
});

test("listing preserves both statuses and cancellation updates only its row", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(
        json({
          reservations: [
            active,
            { ...active, id: "other", title: "Old plan", status: "cancelled" },
          ],
        }),
      )
      .mockResolvedValueOnce(json({ ...active, status: "cancelled" })),
  );
  render(<ReservationsPanel />);
  fireEvent.click(screen.getByRole("button", { name: en.show }));
  const cancel = await screen.findByRole("button", {
    name: "Cancel Team plan",
  });
  expect(
    screen.queryByRole("button", { name: "Cancel Old plan" }),
  ).not.toBeInTheDocument();
  fireEvent.click(cancel);
  expect(await screen.findByText(en.cancelled)).toBeVisible();
  const row = screen.getByText("Team plan").closest("tr")!;
  expect(within(row).getByText("cancelled")).toBeVisible();
  expect(within(row).queryByRole("button")).not.toBeInTheDocument();
  expect(screen.getByText("Old plan")).toBeVisible();
});

test("empty reservations, a listing failure, and recovery", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(json({ reservations: [] }))
      .mockRejectedValueOnce(new TypeError("Offline"))
      .mockResolvedValueOnce(json({ reservations: [active] })),
  );
  render(<ReservationsPanel />);
  fireEvent.click(screen.getByRole("button", { name: en.show }));
  expect(await screen.findByText(en.noReservations)).toHaveAttribute(
    "role",
    "status",
  );
  fireEvent.click(screen.getByRole("button", { name: en.show }));
  expect(await screen.findByRole("alert")).toHaveTextContent(en.networkError);
  fireEvent.click(screen.getByRole("button", { name: en.show }));
  expect(await screen.findByText("Team plan")).toBeVisible();
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
});

test("failed cancellation leaves the active reservation available for retry", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(json({ reservations: [active] }))
      .mockRejectedValueOnce(new TypeError("Offline")),
  );
  render(<ReservationsPanel />);
  fireEvent.click(screen.getByRole("button", { name: en.show }));
  fireEvent.click(
    await screen.findByRole("button", { name: "Cancel Team plan" }),
  );
  expect(await screen.findByRole("alert")).toHaveTextContent(en.networkError);
  expect(screen.getByText("active")).toBeVisible();
  expect(
    screen.getByRole("button", { name: "Cancel Team plan" }),
  ).toBeEnabled();
});
