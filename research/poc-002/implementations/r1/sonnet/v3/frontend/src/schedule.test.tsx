import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { apiError, json, mockApi } from "./test-support/mockApi";
import { ROOMS, WEEK } from "./test-support/fixtures";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

async function openPage(script: Parameters<typeof mockApi>[0]) {
  const calls = mockApi({ "GET /api/rooms": ROOMS, ...script });
  const user = userEvent.setup();
  render(<App />);
  await screen.findByRole("cell", { name: "Andes" });
  return { user, calls };
}

describe("room schedule", () => {
  it("shows each weekday with its opening intervals or Closed", async () => {
    const { user } = await openPage({
      "GET /api/rooms/titicaca/schedule": json(200, {
        room_id: "titicaca",
        weekly: WEEK,
      }),
    });

    await user.selectOptions(
      screen.getByLabelText("Schedule room"),
      "Titicaca",
    );
    await user.click(screen.getByRole("button", { name: "Show schedule" }));

    const monday = await screen.findByRole("row", { name: /Monday/ });
    expect(within(monday).getAllByRole("cell")[0]).toHaveTextContent(
      "07:00–12:00, 13:00–19:00",
    );
    const saturday = screen.getByRole("row", { name: /Saturday/ });
    expect(within(saturday).getByRole("cell")).toHaveTextContent("Closed");
    const table = screen.getByRole("table", { name: "Weekly opening hours" });
    expect(within(table).getAllByRole("row")).toHaveLength(8);
  });

  it("shows the first room's schedule when no other room was chosen", async () => {
    const { user, calls } = await openPage({
      "GET /api/rooms/andes/schedule": json(200, {
        room_id: "andes",
        weekly: WEEK,
      }),
    });

    await user.click(screen.getByRole("button", { name: "Show schedule" }));

    await screen.findByRole("row", { name: /Monday/ });
    expect(calls.at(-1)?.path).toBe("/api/rooms/andes/schedule");
  });

  it("reports an unknown room in the alert region and stays usable", async () => {
    const { user } = await openPage({
      "GET /api/rooms/andes/schedule": apiError(
        404,
        "room_not_found",
        "There is no room with id 'andes'.",
        null,
      ),
    });

    await user.click(screen.getByRole("button", { name: "Show schedule" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "There is no room with id 'andes'.",
    );
    expect(screen.getByRole("button", { name: "Show schedule" })).toBeEnabled();
  });
});

describe("calendar exceptions", () => {
  it("saves opening intervals typed as comma separated ranges", async () => {
    const { user, calls } = await openPage({
      "PUT /api/rooms/andes/exceptions/2027-05-01": json(200, {
        date: "2027-05-01",
        intervals: [],
      }),
    });

    await user.type(screen.getByLabelText("Exception date"), "2027-05-01");
    await user.type(
      screen.getByLabelText("Exception opening"),
      "09:00-12:00, 14:00 - 18:00",
    );
    await user.click(screen.getByRole("button", { name: "Save exception" }));

    expect(await screen.findByText(/Saved exception/)).toBe(
      screen.getByRole("status"),
    );
    expect(calls.at(-1)).toEqual({
      method: "PUT",
      path: "/api/rooms/andes/exceptions/2027-05-01",
      body: {
        intervals: [
          { start: "09:00", end: "12:00" },
          { start: "14:00", end: "18:00" },
        ],
      },
    });
  });

  it("closes the date when the opening is left empty", async () => {
    const { user, calls } = await openPage({
      "PUT /api/rooms/andes/exceptions/2027-05-01": json(200, {
        date: "2027-05-01",
        intervals: [],
      }),
    });

    await user.type(screen.getByLabelText("Exception date"), "2027-05-01");
    await user.click(screen.getByRole("button", { name: "Save exception" }));

    expect(await screen.findByRole("status")).toHaveTextContent(
      "Saved exception: closed on 2027-05-01.",
    );
    expect(calls.at(-1)?.body).toEqual({ intervals: [] });
  });

  it("shows the server message when the exception is rejected", async () => {
    const { user } = await openPage({
      "PUT /api/rooms/andes/exceptions/2027-03-15": apiError(
        409,
        "opening_conflict",
        "The change would leave an active reservation outside its opening hours.",
        null,
      ),
    });

    await user.type(screen.getByLabelText("Exception date"), "2027-03-15");
    await user.click(screen.getByRole("button", { name: "Save exception" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "outside its opening hours",
    );
  });

  it("passes a malformed range on so that the API reports it", async () => {
    const { user, calls } = await openPage({
      "PUT /api/rooms/andes/exceptions/2027-05-01": apiError(
        422,
        "invalid_request",
        "Interval times of 'intervals' must be HH:MM.",
        "intervals",
      ),
    });

    await user.type(screen.getByLabelText("Exception date"), "2027-05-01");
    await user.type(screen.getByLabelText("Exception opening"), "nine");
    await user.click(screen.getByRole("button", { name: "Save exception" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("HH:MM");
    expect(calls.at(-1)?.body).toEqual({
      intervals: [{ start: "nine", end: "" }],
    });
  });
});
