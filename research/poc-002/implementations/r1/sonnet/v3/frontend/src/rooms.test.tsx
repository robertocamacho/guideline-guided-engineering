import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import {
  apiError,
  json,
  mockApi,
  mockNetworkDown,
} from "./test-support/mockApi";
import { ANDES, ROOMS, TITICACA } from "./test-support/fixtures";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("rooms", () => {
  it("lists the registered rooms with id, name and capacity", async () => {
    mockApi({ "GET /api/rooms": ROOMS });

    render(<App />);

    const row = await screen.findByRole("row", { name: /titicaca/i });
    expect(
      within(row)
        .getAllByRole("cell")
        .map((cell) => cell.textContent),
    ).toEqual(["titicaca", "Titicaca", "12"]);
  });

  it("shows Loading while the first request is pending", async () => {
    let release: () => void = () => undefined;
    mockApi({
      "GET /api/rooms": () =>
        new Promise((resolve) => {
          release = () => resolve(ROOMS);
        }),
    });

    render(<App />);

    expect(screen.getByRole("status")).toHaveTextContent("Loading");
    release();
    expect(
      await screen.findByRole("cell", { name: "Andes" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("status")).not.toHaveTextContent("Loading");
  });

  it("registers a room, shows it in the table and clears the form", async () => {
    const created = { id: "andes-2", name: "Andes 2", capacity: 6 };
    mockApi({ "GET /api/rooms": ROOMS });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });
    const calls = mockApi({
      "GET /api/rooms": json(200, { rooms: [ANDES, created, TITICACA] }),
      "POST /api/rooms": json(201, created),
    });

    await user.type(screen.getByLabelText("Room ID"), "andes-2");
    await user.type(screen.getByLabelText("Name"), "Andes 2");
    await user.type(screen.getByLabelText("Capacity"), "6");
    await user.click(screen.getByRole("button", { name: "Register room" }));

    expect(
      await screen.findByRole("cell", { name: "Andes 2" }),
    ).toBeInTheDocument();
    expect(screen.getByLabelText("Room ID")).toHaveValue("");
    expect(screen.getByRole("status")).toHaveTextContent(
      "Registered room Andes 2",
    );
    expect(calls[0]).toEqual({
      method: "POST",
      path: "/api/rooms",
      body: { id: "andes-2", name: "Andes 2", capacity: 6 },
    });
  });

  it("sends a non-numeric capacity as typed so the server can reject it", async () => {
    const calls = mockApi({
      "GET /api/rooms": ROOMS,
      "POST /api/rooms": apiError(
        422,
        "invalid_request",
        "'capacity' must be a whole number.",
        "capacity",
      ),
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });

    await user.type(screen.getByLabelText("Room ID"), "ab");
    await user.type(screen.getByLabelText("Name"), "N");
    await user.type(screen.getByLabelText("Capacity"), "many");
    await user.click(screen.getByRole("button", { name: "Register room" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "'capacity' must be a whole number.",
    );
    expect(calls[1]?.body).toEqual({ id: "ab", name: "N", capacity: "many" });
    expect(screen.getByLabelText("Capacity")).toHaveValue("many");
  });

  it("shows the server message in an alert and stays usable after a failure", async () => {
    mockApi({
      "GET /api/rooms": ROOMS,
      "POST /api/rooms": apiError(
        409,
        "room_exists",
        "A room with id 'andes' is already registered.",
        "id",
      ),
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });

    await user.type(screen.getByLabelText("Room ID"), "andes");
    await user.click(screen.getByRole("button", { name: "Register room" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "A room with id 'andes' is already registered.",
    );
    expect(screen.getByRole("button", { name: "Register room" })).toBeEnabled();
    expect(screen.getByLabelText("Room ID")).toHaveValue("andes");
  });

  it("reports an unreachable server in an alert", async () => {
    mockNetworkDown();

    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "could not be reached",
    );
    expect(screen.getByRole("button", { name: "Find rooms" })).toBeEnabled();
  });

  it("reports an unexpected failure in the page without losing the form", async () => {
    const logged = vi
      .spyOn(console, "error")
      .mockImplementation(() => undefined);
    mockApi({ "GET /api/rooms": json(200, null) });

    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Something went wrong",
    );
    expect(screen.getByRole("button", { name: "Register room" })).toBeEnabled();
    expect(logged).toHaveBeenCalledOnce();
    logged.mockRestore();
  });

  it("clears the previous alert when the next request starts", async () => {
    mockApi({
      "GET /api/rooms": ROOMS,
      "GET /api/reservations?date=2027-03-15": apiError(
        422,
        "invalid_request",
        "Bad date.",
        "date",
      ),
    });
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("cell", { name: "Andes" });
    await user.type(screen.getByLabelText("Reservations date"), "2027-03-15");
    await user.click(screen.getByRole("button", { name: "Show reservations" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Bad date.");
    mockApi({
      "GET /api/reservations?date=2027-03-15": json(200, { reservations: [] }),
    });

    await user.click(screen.getByRole("button", { name: "Show reservations" }));

    expect(
      await screen.findByText("No reservations on 2027-03-15."),
    ).toBeInTheDocument();
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});
