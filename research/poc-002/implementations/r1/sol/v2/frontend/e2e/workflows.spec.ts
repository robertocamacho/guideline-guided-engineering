import { expect, test } from "@playwright/test";

test("register, find, book and cancel using the built application", async ({
  page,
}) => {
  const browserErrors: string[] = [];
  page.on("pageerror", (error) => browserErrors.push(error.message));
  await page.goto("/");
  await expect(
    page
      .getByRole("table", { name: "Registered rooms" })
      .getByText("Andes", { exact: true }),
  ).toBeVisible();
  await page.screenshot({ path: "test-results/desktop.png", fullPage: true });
  await page.getByLabel("Room ID", { exact: true }).fill("lima-2");
  await page.getByLabel("Name", { exact: true }).fill("  Lima  ");
  await page.getByLabel("Capacity", { exact: true }).fill("10");
  await page
    .getByRole("button", { name: "Register room", exact: true })
    .click();
  await expect(
    page.getByRole("status").filter({ hasText: "Lima registered." }),
  ).toBeVisible();
  await expect(
    page
      .getByRole("table", { name: "Registered rooms" })
      .getByRole("row")
      .filter({ hasText: "lima-2" }),
  ).toContainText("Lima");
  await page.getByLabel("Date", { exact: true }).fill("2027-03-15");
  await page.getByLabel("Start time", { exact: true }).fill("09:00");
  await page.getByLabel("End time", { exact: true }).fill("10:00");
  await page.getByLabel("Attendees", { exact: true }).fill("4");
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await page.getByRole("button", { name: "Book Lima", exact: true }).click();
  await expect(page.getByLabel("Title", { exact: true })).toBeFocused();
  await page.keyboard.type("Project kickoff");
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("button", { name: "Confirm booking", exact: true }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(
    page.getByRole("status").filter({ hasText: "Booked Lima" }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Show reservations", exact: true })
    .click();
  const row = page.getByRole("row").filter({ hasText: "Project kickoff" });
  await expect(row).toContainText("active");
  await row
    .getByRole("button", { name: "Cancel Project kickoff", exact: true })
    .click();
  await expect(row).toContainText("cancelled");
  await page.reload();
  await page
    .getByRole("button", { name: "Show reservations", exact: true })
    .click();
  await expect(
    page.getByRole("row").filter({ hasText: "Project kickoff" }),
  ).toContainText("cancelled");
  await expect(
    page.getByRole("row").filter({ hasText: "lima-2" }),
  ).toContainText("Lima");
  expect(browserErrors).toEqual([]);
});

test("empty results and server errors leave the forms usable", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByLabel("Attendees", { exact: true }).fill("201");
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "No rooms" }),
  ).toBeVisible();
  await page
    .getByLabel("Reservations date", { exact: true })
    .fill("2000-01-01");
  await page
    .getByRole("button", { name: "Show reservations", exact: true })
    .click();
  await expect(
    page.getByRole("status").filter({ hasText: "No reservations" }),
  ).toBeVisible();
  await page.getByLabel("Room ID", { exact: true }).fill("andes");
  await page.getByLabel("Name", { exact: true }).fill("Duplicate");
  await page.getByLabel("Capacity", { exact: true }).fill("8");
  await page
    .getByRole("button", { name: "Register room", exact: true })
    .click();
  await expect(page.getByRole("alert")).toHaveText(
    "That room ID is already registered.",
  );
  await expect(
    page.getByRole("button", { name: "Register room", exact: true }),
  ).toBeEnabled();
  await page.getByLabel("Attendees", { exact: true }).fill("4");
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await expect(
    page.getByRole("button", { name: "Book Titicaca", exact: true }),
  ).toBeVisible();
});

test("keyboard navigation and mobile layout", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("link", { name: "Skip to content" }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Date", { exact: true })).toBeFocused();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await expect(
    page.getByRole("button", { name: "Book Titicaca", exact: true }),
  ).toBeVisible();
  await page.screenshot({ path: "test-results/mobile.png", fullPage: true });
});

test("simultaneous HTTP bookings serialize and free intervals remain correct", async ({
  request,
}) => {
  const payload = {
    room_id: "andes",
    date: "2099-12-31",
    start: "08:00",
    end: "12:00",
    title: "Concurrent request",
    attendees: 8,
  };
  const responses = await Promise.all([
    request.post("/api/reservations", { data: payload }),
    request.post("/api/reservations", { data: payload }),
  ]);
  expect(responses.map((response) => response.status()).sort()).toEqual([
    201, 409,
  ]);
  const intervals = await request.get(
    "/api/rooms/andes/free-intervals?date=2099-12-31",
  );
  const result: unknown = await intervals.json();
  expect(result).toEqual({
    room_id: "andes",
    date: "2099-12-31",
    intervals: [{ start: "12:00", end: "20:00" }],
  });
});

test("weekly hours, exception overrides and rescheduling work together", async ({
  page,
  request,
}) => {
  const roomId = "calendar-room";
  expect(
    (
      await request.post("/api/rooms", {
        data: { id: roomId, name: "Calendar room", capacity: 8 },
      })
    ).status(),
  ).toBe(201);
  const weekly = Object.fromEntries(
    [
      "monday",
      "tuesday",
      "wednesday",
      "thursday",
      "friday",
      "saturday",
      "sunday",
    ].map((day) => [
      day,
      day === "sunday" ? [] : [{ start: "06:00", end: "22:00" }],
    ]),
  );
  expect(
    (
      await request.put(`/api/rooms/${roomId}/schedule`, { data: { weekly } })
    ).status(),
  ).toBe(200);
  await page.goto("/");
  await page.getByLabel("Schedule room", { exact: true }).selectOption(roomId);
  await page
    .getByRole("button", { name: "Show schedule", exact: true })
    .click();
  const schedule = page.getByRole("table", { name: "Weekly opening hours" });
  await expect(schedule.getByRole("row")).toHaveCount(8);
  await expect(
    schedule.getByRole("row").filter({ hasText: "sunday" }),
  ).toContainText("Closed");
  await page.getByLabel("Exception date", { exact: true }).fill("2027-04-01");
  await page
    .getByRole("button", { name: "Save exception", exact: true })
    .click();
  const exceptionRow = page
    .getByRole("table", { name: "Calendar exceptions" })
    .getByRole("row")
    .filter({ hasText: "2027-04-01" });
  await expect(exceptionRow).toContainText("Closed");
  await page
    .getByLabel("Exception opening", { exact: true })
    .fill("07:00-10:00, 10:00-12:00");
  await page
    .getByRole("button", { name: "Save exception", exact: true })
    .click();
  await expect(exceptionRow).toContainText("07:00–10:00, 10:00–12:00");
  await page.getByLabel("Date", { exact: true }).fill("2027-04-01");
  await page.getByLabel("Start time", { exact: true }).fill("07:00");
  await page.getByLabel("End time", { exact: true }).fill("09:00");
  await page.getByRole("button", { name: "Find rooms", exact: true }).click();
  await page
    .getByRole("button", { name: "Book Calendar room", exact: true })
    .click();
  await page.getByLabel("Title", { exact: true }).fill("Calendar planning");
  await page
    .getByRole("button", { name: "Confirm booking", exact: true })
    .click();
  await expect(
    page.getByRole("status").filter({ hasText: "Booked Calendar room" }),
  ).toBeVisible();
  await page
    .getByLabel("Reservations date", { exact: true })
    .fill("2027-04-01");
  await page
    .getByRole("button", { name: "Show reservations", exact: true })
    .click();
  const row = page.getByRole("row").filter({ hasText: "Calendar planning" });
  await row
    .getByRole("button", { name: "Reschedule Calendar planning", exact: true })
    .click();
  await expect(
    page.getByLabel("New start time", { exact: true }),
  ).toBeFocused();
  await page.getByLabel("New start time", { exact: true }).fill("09:00");
  await page.getByLabel("New end time", { exact: true }).fill("11:00");
  await page
    .getByRole("button", { name: "Confirm reschedule", exact: true })
    .click();
  await expect(row).toContainText("09:00");
  await expect(row).toContainText("11:00");
  await expect(
    page
      .getByRole("status")
      .filter({ hasText: "Rescheduled Calendar planning" }),
  ).toBeVisible();
  await row
    .getByRole("button", { name: "Reschedule Calendar planning", exact: true })
    .click();
  await page.getByLabel("New date", { exact: true }).fill("2027-04-02");
  await page
    .getByRole("button", { name: "Confirm reschedule", exact: true })
    .click();
  await expect(row).toContainText("2027-04-02");
  await page.getByLabel("Exception date", { exact: true }).fill("2027-04-02");
  await page.getByLabel("Exception opening", { exact: true }).fill("");
  await page
    .getByRole("button", { name: "Save exception", exact: true })
    .click();
  await expect(page.getByRole("alert")).toContainText(
    "exclude an active reservation",
  );
  await row
    .getByRole("button", { name: "Cancel Calendar planning", exact: true })
    .click();
  await expect(row).toContainText("cancelled");
  await page
    .getByRole("button", { name: "Save exception", exact: true })
    .click();
  await expect(
    page
      .getByRole("table", { name: "Calendar exceptions" })
      .getByRole("row")
      .filter({ hasText: "2027-04-02" }),
  ).toContainText("Closed");
  await page
    .getByRole("button", { name: "Remove exception 2027-04-02", exact: true })
    .click();
  await expect(
    page
      .getByRole("status")
      .filter({ hasText: "Exception removed for 2027-04-02" }),
  ).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({
    path: "test-results/evolution-mobile.png",
    fullPage: true,
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
  await page.reload();
  await page
    .getByLabel("Reservations date", { exact: true })
    .fill("2027-04-02");
  await page
    .getByRole("button", { name: "Show reservations", exact: true })
    .click();
  await expect(
    page.getByRole("row").filter({ hasText: "Calendar planning" }),
  ).toContainText("cancelled");
});
