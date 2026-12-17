import "@testing-library/jest-dom/vitest";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { SchedulePanel } from "./SchedulePanel";
import { en } from "./en";

const rooms = [
  { id: "andes", name: "Andes", capacity: 8 },
  { id: "atacama", name: "Atacama", capacity: 4 },
];
const schedule = {
  room_id: "andes",
  weekly: {
    monday: [
      { start: "06:00", end: "12:00" },
      { start: "12:00", end: "22:00" },
    ],
    tuesday: [],
    wednesday: [],
    thursday: [],
    friday: [],
    saturday: [],
    sunday: [],
  },
};
function json(value: object, status = 200) {
  return new Response(JSON.stringify(value), { status });
}
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("show schedule lists weekdays, touching intervals and closed days; room selection clears old results", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn<typeof fetch>().mockResolvedValue(json(schedule)),
  );
  render(<SchedulePanel rooms={rooms} />);
  fireEvent.click(screen.getByRole("button", { name: en.showSchedule }));
  expect(
    await screen.findByRole("row", { name: "Monday 06:00–12:00, 12:00–22:00" }),
  ).toBeVisible();
  expect(screen.getByRole("row", { name: "Sunday Closed" })).toBeVisible();
  fireEvent.change(screen.getByLabelText(en.scheduleRoom), {
    target: { value: "atacama" },
  });
  expect(screen.queryByRole("table")).not.toBeInTheDocument();
});

test("exception parser sends trimmed intervals and empty text as closure for the selected room", async () => {
  const fetchMock = vi
    .fn<typeof fetch>()
    .mockResolvedValue(json({ date: "2027-03-17", intervals: [] }));
  vi.stubGlobal("fetch", fetchMock);
  render(<SchedulePanel rooms={rooms} />);
  fireEvent.change(screen.getByLabelText(en.scheduleRoom), {
    target: { value: "atacama" },
  });
  fireEvent.change(screen.getByLabelText(en.exceptionOpening), {
    target: { value: "09:00 - 12:00, 14:00-18:00" },
  });
  fireEvent.click(screen.getByRole("button", { name: en.saveException }));
  expect(await screen.findByText(en.exceptionSaved)).toBeVisible();
  expect(fetchMock).toHaveBeenLastCalledWith(
    "/api/rooms/atacama/exceptions/2027-03-17",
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
  fireEvent.change(screen.getByLabelText(en.exceptionOpening), {
    target: { value: " " },
  });
  fireEvent.click(screen.getByRole("button", { name: en.saveException }));
  await waitFor(() => {
    expect(fetchMock).toHaveBeenLastCalledWith(
      "/api/rooms/atacama/exceptions/2027-03-17",
      {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: '{"intervals":[]}',
      },
    );
  });
});

test("server opening errors keep entered text and allow recovery", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn<typeof fetch>()
      .mockResolvedValueOnce(
        json(
          {
            error: {
              code: "invalid_request",
              message: "Please check intervals.",
              field: "intervals",
            },
          },
          422,
        ),
      )
      .mockResolvedValueOnce(json({ date: "2027-03-17", intervals: [] })),
  );
  render(<SchedulePanel rooms={rooms} />);
  fireEvent.change(screen.getByLabelText(en.exceptionOpening), {
    target: { value: "bad-extra-dash" },
  });
  fireEvent.click(screen.getByRole("button", { name: en.saveException }));
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Please check intervals.",
  );
  expect(screen.getByLabelText(en.exceptionOpening)).toHaveValue(
    "bad-extra-dash",
  );
  fireEvent.change(screen.getByLabelText(en.exceptionOpening), {
    target: { value: "" },
  });
  fireEvent.click(screen.getByRole("button", { name: en.saveException }));
  expect(await screen.findByText(en.exceptionSaved)).toBeVisible();
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
});

test("show failure leaves no stale schedule and an empty directory disables requests", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn<typeof fetch>().mockRejectedValue(new TypeError("Offline")),
  );
  const { rerender } = render(<SchedulePanel rooms={rooms} />);
  fireEvent.click(screen.getByRole("button", { name: en.showSchedule }));
  expect(await screen.findByRole("alert")).toHaveTextContent(en.networkError);
  expect(screen.queryByRole("table")).not.toBeInTheDocument();
  rerender(<SchedulePanel rooms={[]} />);
  expect(screen.getByRole("button", { name: en.showSchedule })).toBeDisabled();
  expect(screen.getByRole("button", { name: en.saveException })).toBeDisabled();
});
