import { expect, test } from "@playwright/test";

// Serial by design: this suite uses a single disposable seeded application.
test("seeded rooms and reservations are visible with labelled controls", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Ready");
  const rooms = page.getByRole("table", { name: "Registered rooms" });
  await expect(rooms.getByRole("row")).toHaveCount(5);
  await expect(
    rooms.getByRole("cell", { name: "Huascarán", exact: true }),
  ).toBeVisible();
  const reservations = page.getByRole("table", {
    name: "Schedule for Mar 15, 2027",
  });
  await expect(reservations.getByRole("row")).toHaveCount(9);
  await expect(
    reservations.getByRole("button", { name: "Cancel Weekly sync" }),
  ).toBeVisible();
  await expect(page.getByLabel("Date", { exact: true })).toHaveValue(
    "2027-03-15",
  );
  await expect(page.getByText("America/Lima · UTC−05:00")).toBeVisible();
  expect(errors).toEqual([]);
});

test("find, book, and cancel using the keyboard", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Ready");
  await page.getByLabel("Start time", { exact: true }).fill("10:00");
  await page.getByLabel("End time", { exact: true }).fill("10:30");
  await page.getByRole("button", { name: "Find rooms", exact: true }).focus();
  await page.keyboard.press("Enter");
  const available = page.getByRole("table", { name: "Available rooms" });
  await expect(available.getByRole("row")).toHaveCount(4);
  await available.getByRole("button", { name: "Book Andes" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByLabel("Title", { exact: true })).toBeFocused();
  await page.keyboard.type("Keyboard planning");
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("button", { name: "Confirm booking" }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("status")).toContainText("Booked");
  await expect(
    available.getByRole("button", { name: "Book Andes" }),
  ).toHaveCount(0);
  const row = page.getByRole("row").filter({
    has: page.getByRole("cell", { name: "Keyboard planning", exact: true }),
  });
  await expect(row).toContainText("active");
  await row.getByRole("button", { name: "Cancel Keyboard planning" }).focus();
  await page.keyboard.press("Enter");
  await expect(row).toContainText("cancelled");
  await expect(row.getByRole("button")).toHaveCount(0);
  await expect(
    available.getByRole("button", { name: "Book Andes" }),
  ).toBeVisible();
});

test("loading, empty results, and API errors leave the page usable", async ({
  page,
}) => {
  await page.route("**/api/availability?**", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 250));
    await route.continue();
  });
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Ready");
  await page.getByLabel("Attendees", { exact: true }).fill("201");
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await expect(page.getByRole("status")).toContainText("Loading");
  await expect(
    page.getByRole("button", { name: "Find rooms", exact: true }),
  ).toBeDisabled();
  await expect(page.getByRole("status")).toContainText("No rooms");
  await page.getByLabel("Attendees", { exact: true }).fill("4");
  await page.getByLabel("End time", { exact: true }).fill("14:00");
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await expect(page.getByRole("alert")).toContainText(
    "Bookings must be within 06:00–22:00 and last 15 minutes to 4 hours.",
  );
  await page.getByLabel("End time", { exact: true }).fill("10:00");
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await expect(
    page.getByRole("table", { name: "Available rooms" }),
  ).toBeVisible();
  await expect(page.getByRole("alert")).toHaveCount(0);
  await page
    .getByLabel("Reservations date", { exact: true })
    .fill("2028-01-01");
  await page.getByRole("button", { name: "Show reservations" }).click();
  await expect(page.getByRole("status")).toContainText("No reservations");
  await expect(
    page
      .getByRole("table", { name: "Schedule for Jan 1, 2028" })
      .getByRole("row"),
  ).toHaveCount(1);
});

test("register a room, recover from duplicate error, and find the new room", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Ready");
  await page.getByLabel("Room ID", { exact: true }).fill("andes");
  await page.getByLabel("Name", { exact: true }).fill("Another Andes");
  await page.getByRole("button", { name: "Register room" }).click();
  await expect(page.getByRole("alert")).toContainText(
    "This room ID is already registered.",
  );
  await page.getByLabel("Room ID", { exact: true }).fill("pacifico");
  await page.getByLabel("Name", { exact: true }).fill("  Pacífico  ");
  await page.getByLabel("Capacity", { exact: true }).fill("16");
  await page.getByRole("button", { name: "Register room" }).click();
  await expect(page.getByRole("status")).toContainText("Registered Pacífico");
  const rooms = page.getByRole("table", { name: "Registered rooms" });
  const row = rooms.getByRole("row").filter({ hasText: "pacifico" });
  await expect(row).toContainText("16 people");
  await expect(
    row.getByRole("cell", { name: "Pacífico", exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await expect(
    page.getByRole("button", { name: "Book Pacífico" }),
  ).toBeVisible();
  await page.reload();
  await expect(
    rooms.getByRole("cell", { name: "Pacífico", exact: true }),
  ).toBeVisible();
});

test("a conflicting booking shows the server error and can be retried", async ({
  page,
  request,
}) => {
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Ready");
  await page.getByLabel("Date", { exact: true }).fill("2027-05-01");
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await page.getByRole("button", { name: "Book Andes" }).click();
  const created = await request.post("/api/reservations", {
    data: {
      room_id: "andes",
      date: "2027-05-01",
      start: "09:00",
      end: "10:00",
      attendees: 1,
      title: "Concurrent meeting",
    },
  });
  expect(created.status()).toBe(201);
  await page.getByLabel("Title", { exact: true }).fill("My meeting");
  await page.getByRole("button", { name: "Confirm booking" }).click();
  await expect(page.getByRole("alert")).toContainText(
    "This room is already booked during the requested time.",
  );
  await request.post(`/api/reservations/${(await created.json()).id}/cancel`);
  await page.getByRole("button", { name: "Confirm booking" }).click();
  await expect(page.getByRole("status")).toContainText("Booked");
});

test("small screens keep forms and tables usable without page overflow", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Ready");
  await expect(
    page.getByRole("button", { name: "Find rooms", exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Register room" }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
  await page.screenshot({ path: "test-results/mobile.png", fullPage: true });
  await page.setViewportSize({ width: 1440, height: 1100 });
  await page.screenshot({ path: "test-results/desktop.png", fullPage: true });
});

test("weekly schedules and calendar exceptions control availability", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Ready");
  await page
    .getByLabel("Schedule room", { exact: true })
    .selectOption("atacama");
  await page
    .getByRole("button", { name: "Show schedule", exact: true })
    .click();
  const weekly = page.getByRole("table", {
    name: "Weekly opening hours",
    exact: true,
  });
  await expect(weekly.getByRole("row")).toHaveCount(8);
  await expect(
    weekly.getByRole("row").filter({ hasText: "monday" }),
  ).toContainText("08:00–18:00");
  await expect(
    weekly.getByRole("row").filter({ hasText: "saturday" }),
  ).toContainText("Closed");
  await page
    .getByLabel("Schedule room", { exact: true })
    .selectOption("titicaca");
  await expect(weekly).toHaveCount(0);
  await page
    .getByRole("button", { name: "Show schedule", exact: true })
    .click();
  await expect(
    weekly.getByRole("row").filter({ hasText: "monday" }),
  ).toContainText("07:00–12:00, 13:00–19:00");
  const calendar = page.getByRole("table", {
    name: "Calendar exceptions",
    exact: true,
  });
  await expect(calendar).toContainText("2027-03-19");
  await expect(calendar).toContainText("10:00–12:00, 12:00–15:00");

  await page.getByLabel("Exception date", { exact: true }).fill("2027-03-22");
  await page
    .getByLabel("Exception opening", { exact: true })
    .fill("07:00-08:00, 08:00-10:00");
  await page
    .getByRole("button", { name: "Save exception", exact: true })
    .focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("status")).toContainText("Saved exception");
  await expect(
    calendar.getByRole("row").filter({ hasText: "2027-03-22" }),
  ).toContainText("07:00–08:00, 08:00–10:00");
  await page.getByLabel("Date", { exact: true }).fill("2027-03-22");
  await page.getByLabel("Start time", { exact: true }).fill("07:30");
  await page.getByLabel("End time", { exact: true }).fill("08:30");
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await expect(
    page.getByRole("button", { name: "Book Titicaca", exact: true }),
  ).toBeVisible();
  await page.getByLabel("Exception opening", { exact: true }).fill("");
  await page
    .getByRole("button", { name: "Save exception", exact: true })
    .click();
  await expect(page.getByRole("status")).toContainText("Saved exception");
  await expect(
    calendar.getByRole("row").filter({ hasText: "2027-03-22" }),
  ).toContainText("Closed");
  await expect(
    page.getByRole("button", { name: "Book Titicaca", exact: true }),
  ).toHaveCount(0);
  await page.reload();
  await expect(page.getByRole("status")).toContainText("Ready");
  await page
    .getByLabel("Schedule room", { exact: true })
    .selectOption("titicaca");
  await page
    .getByRole("button", { name: "Show schedule", exact: true })
    .click();
  await expect(
    calendar.getByRole("row").filter({ hasText: "2027-03-22" }),
  ).toContainText("Closed");
});

test("exception validation and opening conflicts leave the form usable", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Ready");
  await page
    .getByRole("button", { name: "Show schedule", exact: true })
    .click();
  await page
    .getByLabel("Exception opening", { exact: true })
    .fill("09:00-11:00, 10:00-12:00");
  await page
    .getByRole("button", { name: "Save exception", exact: true })
    .click();
  await expect(page.getByRole("alert")).toContainText(
    "Opening intervals must be ordered",
  );
  await page.getByLabel("Exception opening", { exact: true }).fill("");
  await page
    .getByRole("button", { name: "Save exception", exact: true })
    .click();
  await expect(page.getByRole("alert")).toContainText(
    "active reservation outside opening hours",
  );
  await expect(
    page.getByRole("table", { name: "Calendar exceptions", exact: true }),
  ).not.toContainText("2027-03-15");
  await page
    .getByLabel("Exception opening", { exact: true })
    .fill("08:00-20:00");
  await page
    .getByRole("button", { name: "Save exception", exact: true })
    .click();
  await expect(page.getByRole("status")).toContainText("Saved exception");
  await expect(page.getByRole("alert")).toHaveCount(0);
});

test("reschedule with keyboard, recover from an error, and show the moved row", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Ready");
  await expect(
    page.getByRole("button", { name: "Reschedule Retrospective", exact: true }),
  ).toHaveCount(0);
  await page
    .getByRole("button", { name: "Reschedule Weekly sync", exact: true })
    .focus();
  await page.keyboard.press("Enter");
  await expect(page.getByLabel("New date", { exact: true })).toBeFocused();
  await page.getByLabel("New date", { exact: true }).fill("2027-03-17");
  await page
    .getByRole("button", { name: "Confirm reschedule", exact: true })
    .focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("alert")).toContainText(
    "opening hours on the selected date",
  );
  const row = page
    .getByRole("row")
    .filter({
      has: page.getByRole("cell", { name: "Weekly sync", exact: true }),
    });
  await expect(row).toContainText("2027-03-15");
  await expect(page.getByLabel("New date", { exact: true })).toBeVisible();
  await page.getByLabel("New date", { exact: true }).fill("2027-03-18");
  await page.getByLabel("New start time", { exact: true }).fill("10:00");
  await page.getByLabel("New end time", { exact: true }).fill("11:00");
  await page
    .getByRole("button", { name: "Confirm reschedule", exact: true })
    .focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("status")).toContainText(
    "Rescheduled Weekly sync",
  );
  await expect(
    page.getByLabel("Reservations date", { exact: true }),
  ).toHaveValue("2027-03-18");
  await expect(row).toContainText("2027-03-18");
  await expect(row).toContainText("10:00");
  await expect(row).toContainText("11:00");
  await expect(page.getByLabel("New date", { exact: true })).toHaveCount(0);
  await page
    .getByRole("button", { name: "Reschedule Weekly sync", exact: true })
    .click();
  await page.getByLabel("New start time", { exact: true }).fill("10:15");
  await page
    .getByRole("button", { name: "Confirm reschedule", exact: true })
    .click();
  await expect(page.getByRole("status")).toContainText(
    "Rescheduled Weekly sync",
  );
  await expect(row).toContainText("10:15");
  await page.reload();
  await expect(page.getByRole("status")).toContainText("Ready");
  await page
    .getByLabel("Reservations date", { exact: true })
    .fill("2027-03-18");
  await page
    .getByRole("button", { name: "Show reservations", exact: true })
    .click();
  await expect(row).toContainText("10:15");
});
