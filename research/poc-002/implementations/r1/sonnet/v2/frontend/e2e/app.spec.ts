import { expect, test } from "@playwright/test";

// The server starts from the seed once; tests use distinct dates/rooms so they stay independent.

test("lists the seeded rooms", async ({ page }) => {
  await page.goto("/");
  const table = page.getByRole("table", { name: "Registered rooms" });
  await expect(table.getByRole("row", { name: /andes Andes 8/ })).toBeVisible();
  await expect(table.getByRole("row")).toHaveCount(5);
});

test("registers a room using the keyboard", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Room ID").fill("misti-1");
  await page.getByLabel("Name", { exact: true }).fill("Misti");
  await page.getByLabel("Capacity").fill("6");
  await page.getByLabel("Capacity").press("Enter");
  await expect(
    page.getByRole("row", { name: /misti-1 Misti 6/ }),
  ).toBeVisible();

  await page.getByLabel("Room ID").fill("misti-1");
  await page.getByLabel("Name", { exact: true }).fill("Misti");
  await page.getByLabel("Capacity").fill("6");
  await page.getByRole("button", { name: "Register room" }).click();
  await expect(page.getByRole("alert")).toContainText("already registered");
});

test("finds, books and cancels", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Date", { exact: true }).fill("2027-04-01");
  await page.getByLabel("Start time").fill("09:00");
  await page.getByLabel("End time").fill("10:00");
  await page.getByLabel("Attendees").fill("5");
  await page.getByRole("button", { name: "Find rooms" }).click();
  await expect(page.getByRole("button", { name: "Book Andes" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Book Atacama" })).toHaveCount(
    0,
  );
  await page.getByRole("button", { name: "Book Andes" }).click();
  await expect(page.getByLabel("Title")).toBeFocused();
  await page.getByLabel("Title").fill("Roadmap chat");
  await page.getByRole("button", { name: "Confirm booking" }).click();
  await expect(page.getByRole("status")).toContainText("Booked");

  await page.getByLabel("Reservations date").fill("2027-04-01");
  await page.getByRole("button", { name: "Show reservations" }).click();
  const row = page.getByRole("row", { name: /Roadmap chat/ });
  await expect(row).toContainText("active");
  await page.getByRole("button", { name: "Cancel Roadmap chat" }).click();
  await expect(row).toContainText("cancelled");
});

test("shows empty states and API errors", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Reservations date").fill("2027-05-01");
  await page.getByRole("button", { name: "Show reservations" }).click();
  await expect(page.getByRole("status")).toContainText("No reservations");

  await page.getByLabel("Date", { exact: true }).fill("2027-03-15");
  await page.getByLabel("Start time").fill("08:00");
  await page.getByLabel("End time").fill("20:00");
  await page.getByLabel("Attendees").fill("1");
  await page.getByRole("button", { name: "Find rooms" }).click();
  await expect(page.getByRole("alert")).toContainText("4 hours");

  await page.getByLabel("End time").fill("12:00");
  await page.getByLabel("Attendees").fill("30");
  await page.getByRole("button", { name: "Find rooms" }).click();
  await expect(page.getByRole("status")).toContainText("No rooms");
  await expect(page.getByRole("alert")).toHaveCount(0);
});

test("seeded reservations can be cancelled", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Reservations date").fill("2027-03-15");
  await page.getByRole("button", { name: "Show reservations" }).click();
  await expect(page.getByRole("row", { name: /Retrospective/ })).toContainText(
    "cancelled",
  );
  await expect(
    page.getByRole("button", { name: "Cancel Retrospective" }),
  ).toHaveCount(0);
  await page.getByRole("button", { name: "Cancel Standup" }).click();
  await expect(page.getByRole("row", { name: /Standup/ })).toContainText(
    "cancelled",
  );
});

test("shows a room schedule and saves an exception", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Schedule room").selectOption("atacama");
  await page.getByRole("button", { name: "Show schedule" }).click();
  const table = page.getByRole("table", { name: /Weekly schedule/ });
  await expect(table.getByRole("row", { name: /monday/ })).toContainText(
    "08:00–18:00",
  );
  await expect(table.getByRole("row", { name: /saturday/ })).toContainText(
    "Closed",
  );
  await page.getByLabel("Exception date").fill("2027-06-02");
  await page.getByLabel("Exception opening").fill("09:00-12:00, 14:00-16:00");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(page.getByRole("status")).toContainText("Saved exception");
  await expect(
    page.getByRole("table", { name: /Calendar exceptions/ }),
  ).toContainText("09:00–12:00, 14:00–16:00");

  await page.getByLabel("Exception date").fill("2027-06-02");
  await page.getByLabel("Exception opening").fill("05:00-12:00");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(page.getByRole("alert")).toContainText("06:00");
});

test("reschedules a reservation", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Reservations date").fill("2027-03-15");
  await page.getByRole("button", { name: "Show reservations" }).click();
  await page.getByRole("button", { name: "Reschedule Design review" }).click();
  await page.getByLabel("New start time").fill("07:00");
  await page.getByLabel("New end time").fill("08:00");
  await page.getByRole("button", { name: "Confirm reschedule" }).click();
  await expect(page.getByRole("alert")).toContainText("not open");
  await page.getByLabel("New start time").fill("11:00");
  await page.getByLabel("New end time").fill("12:00");
  await page.getByRole("button", { name: "Confirm reschedule" }).click();
  await expect(page.getByRole("status")).toContainText("Rescheduled");
  await expect(page.getByRole("row", { name: /Design review/ })).toContainText(
    "11:00",
  );
});
