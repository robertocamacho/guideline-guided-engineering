import { test, expect } from "@playwright/test";

test("book the gap between Weekly sync and Design review", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Date", { exact: true }).fill("2027-03-15");
  await page.getByLabel("Start time", { exact: true }).fill("10:00");
  await page.getByLabel("End time", { exact: true }).fill("10:30");
  await page.getByLabel("Attendees", { exact: true }).fill("4");
  await page.getByRole("button", { name: "Find rooms" }).click();
  await page.getByRole("button", { name: "Book Andes", exact: true }).click();
  await page.getByLabel("Title", { exact: true }).fill("Client call");
  await page.getByRole("button", { name: "Confirm booking" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Booked" }),
  ).toBeVisible();
  await page.getByLabel("Reservations date").fill("2027-03-15");
  await page.getByRole("button", { name: "Show reservations" }).click();
  const row = page.getByRole("row").filter({ hasText: "Client call" });
  await expect(row).toContainText("10:00");
  await expect(row).toContainText("10:30");
  await expect(row).toContainText("active");
  const weeklySync = page.getByRole("row").filter({ hasText: "Weekly sync" });
  await expect(weeklySync.getByRole("cell", { name: "09:00" })).toBeVisible();
  await expect(weeklySync.getByRole("cell", { name: "10:00" })).toBeVisible();
  const designReview = page
    .getByRole("row")
    .filter({ hasText: "Design review" });
  await expect(designReview.getByRole("cell", { name: "10:30" })).toBeVisible();
  await expect(designReview.getByRole("cell", { name: "11:30" })).toBeVisible();
  await row.getByRole("button", { name: "Cancel Client call" }).click();
  await expect(row).toContainText("cancelled");
});

test("register a room with the keyboard and see the durable result", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByLabel("Room ID", { exact: true }).fill("pacific");
  await page.getByLabel("Name", { exact: true }).fill("Pacific");
  await page.getByLabel("Capacity", { exact: true }).fill("10");
  await page.getByLabel("Capacity", { exact: true }).press("Tab");
  await expect(
    page.getByRole("button", { name: "Register room" }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(
    page.getByRole("row", { name: "pacific Pacific 10" }),
  ).toBeVisible();
  await page.reload();
  await expect(
    page.getByRole("row", { name: "pacific Pacific 10" }),
  ).toBeVisible();
});

test("find, book literal text, and cancel a reservation", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Date", { exact: true }).fill("2027-03-18");
  await page.getByLabel("Start time", { exact: true }).fill("10:00");
  await page.getByLabel("End time", { exact: true }).fill("10:30");
  await page.getByLabel("Attendees", { exact: true }).fill("8");
  await page.getByRole("button", { name: "Find rooms" }).click();
  await page.getByRole("button", { name: "Book Andes", exact: true }).click();
  await expect(page.getByLabel("Title", { exact: true })).toBeFocused();
  await page
    .getByLabel("Title", { exact: true })
    .fill("<img src=x onerror=alert(1)> Team's plan");
  await page.getByRole("button", { name: "Confirm booking" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Booked" }),
  ).toBeVisible();
  await page.getByLabel("Reservations date").fill("2027-03-18");
  await page.getByRole("button", { name: "Show reservations" }).click();
  const row = page
    .getByRole("row")
    .filter({ hasText: "<img src=x onerror=alert(1)> Team's plan" });
  await expect(row).toContainText("active");
  await expect(row.locator("img")).toHaveCount(0);
  await row
    .getByRole("button", {
      name: "Cancel <img src=x onerror=alert(1)> Team's plan",
    })
    .click();
  await expect(row).toContainText("cancelled");
  await expect(row.getByRole("button")).toHaveCount(0);
});

test("empty results, a server rejection and recovery leave the page usable", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByLabel("Attendees", { exact: true }).fill("201");
  await page.getByRole("button", { name: "Find rooms" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "No rooms" }),
  ).toBeVisible();
  await page.getByLabel("Reservations date").fill("2000-01-01");
  await page.getByRole("button", { name: "Show reservations" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "No reservations" }),
  ).toBeVisible();
  await page.getByLabel("Room ID", { exact: true }).fill("andes");
  await page.getByLabel("Name", { exact: true }).fill("Duplicate");
  await page.getByLabel("Capacity", { exact: true }).fill("1");
  await page.getByRole("button", { name: "Register room" }).click();
  await expect(page.getByRole("alert")).toContainText(
    "This room ID is already registered.",
  );
  await page.getByLabel("Room ID", { exact: true }).fill("recovered");
  await page.getByRole("button", { name: "Register room" }).click();
  await expect(
    page.getByRole("row", { name: "recovered Duplicate 1" }),
  ).toBeVisible();
  await expect(page.getByRole("alert")).toHaveCount(0);
});

test("view weekly opening, save an exception, and use its opening in search", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByLabel("Schedule room").selectOption("atacama");
  await page.getByRole("button", { name: "Show schedule" }).click();
  await expect(
    page.getByRole("row", { name: "Monday 08:00–18:00" }),
  ).toBeVisible();
  await expect(page.getByRole("row", { name: "Sunday Closed" })).toBeVisible();
  await page.getByLabel("Schedule room").selectOption("andes");
  await page.getByLabel("Exception date").fill("2027-03-22");
  await page.getByLabel("Exception opening").fill("20:00-21:00, 21:00-22:00");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Exception saved" }),
  ).toBeVisible();
  await page.getByLabel("Date", { exact: true }).fill("2027-03-22");
  await page.getByLabel("Start time", { exact: true }).fill("20:30");
  await page.getByLabel("End time", { exact: true }).fill("21:30");
  await page.getByRole("button", { name: "Find rooms" }).click();
  await expect(
    page.getByRole("button", { name: "Book Andes", exact: true }),
  ).toBeVisible();
  await page.getByLabel("Exception opening").fill("");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Exception saved" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Find rooms" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "No rooms" }),
  ).toBeVisible();
  await page.reload();
  const response = await page.request.get(
    "/api/rooms/andes/free-intervals?date=2027-03-22",
  );
  expect(await response.json()).toEqual({
    room_id: "andes",
    date: "2027-03-22",
    intervals: [],
  });
});

test("an exception conflict displays the server error and allows correction", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByLabel("Schedule room").selectOption("andes");
  await page.getByLabel("Exception date").fill("2027-03-15");
  await page.getByLabel("Exception opening").fill("");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(page.getByRole("alert")).toContainText("active reservation");
  await page.getByLabel("Exception opening").fill("08:00-20:00");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Exception saved" }),
  ).toBeVisible();
  await expect(page.getByRole("alert")).toHaveCount(0);
});

test("reschedule an active reservation, recover from rejection, and retain the changed row", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Show reservations" }).click();
  await page
    .getByRole("button", { name: "Reschedule Weekly sync", exact: true })
    .click();
  await expect(page.getByLabel("New date")).toBeFocused();
  await page.getByLabel("New start time").fill("10:00");
  await page.getByLabel("New end time").fill("11:00");
  await page.getByRole("button", { name: "Confirm reschedule" }).click();
  await expect(page.getByRole("alert")).toContainText("already booked");
  await expect(
    page.getByRole("row").filter({ hasText: "Weekly sync" }),
  ).toContainText("09:00");
  await page.getByLabel("New date").fill("2027-03-18");
  await page.getByLabel("New start time").fill("15:00");
  await page.getByLabel("New end time").fill("16:00");
  await page.getByRole("button", { name: "Confirm reschedule" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Rescheduled" }),
  ).toBeVisible();
  const row = page.getByRole("row").filter({ hasText: "Weekly sync" });
  await expect(row).toContainText("2027-03-18");
  await expect(row).toContainText("15:00");
  await expect(row).toContainText("16:00");
  await page.reload();
  await page.getByLabel("Reservations date").fill("2027-03-18");
  await page.getByRole("button", { name: "Show reservations" }).click();
  await expect(
    page.getByRole("row").filter({ hasText: "Weekly sync" }),
  ).toContainText("15:00");
});
