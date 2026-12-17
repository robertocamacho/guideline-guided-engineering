import { expect, test } from "@playwright/test";
import { findRooms, showReservations } from "./pages";

test("finds a free room, books it, sees it listed and cancels it", async ({
  page,
}) => {
  await page.goto("/");

  await findRooms(page, {
    date: "2027-06-01",
    start: "09:00",
    end: "10:30",
    attendees: "10",
  });
  await expect(page.getByRole("button", { name: "Book Atacama" })).toHaveCount(
    0,
  );
  await page.getByRole("button", { name: "Book Titicaca" }).click();
  await page.getByLabel("Title").fill("Budget review");
  await page.getByRole("button", { name: "Confirm booking" }).click();
  await expect(page.getByRole("status")).toContainText("Booked");

  await showReservations(page, "2027-06-01");
  const row = page.getByRole("row", { name: /Budget review/ });
  await expect(row).toContainText("Titicaca");
  await expect(row).toContainText("09:00");
  await expect(row).toContainText("10:30");
  await expect(row).toContainText("active");
  await page.getByRole("button", { name: "Cancel Budget review" }).click();
  await expect(row).toContainText("cancelled");
  await expect(
    page.getByRole("button", { name: "Cancel Budget review" }),
  ).toHaveCount(0);

  await findRooms(page, {
    date: "2027-06-01",
    start: "09:00",
    end: "10:30",
    attendees: "10",
  });
  await expect(
    page.getByRole("button", { name: "Book Titicaca" }),
  ).toBeVisible();
});

test("does not offer a booked room but offers one whose booking ends when the search starts", async ({
  page,
}) => {
  await page.goto("/");

  await findRooms(page, {
    date: "2027-03-15",
    start: "09:30",
    end: "10:00",
    attendees: "3",
  });

  await expect(
    page.getByRole("button", { name: "Book Titicaca" }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Book Atacama" }),
  ).toBeVisible();
  await expect(page.getByRole("button", { name: "Book Andes" })).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: "Book Huascarán" }),
  ).toHaveCount(0);
});

test("says No rooms when nothing fits", async ({ page }) => {
  await page.goto("/");

  await findRooms(page, {
    date: "2027-03-15",
    start: "08:00",
    end: "09:00",
    attendees: "25",
  });

  await expect(page.getByRole("status")).toContainText("No rooms");
});

test("reports the server message when the time is outside opening hours", async ({
  page,
}) => {
  await page.goto("/");

  await findRooms(page, {
    date: "2027-06-02",
    start: "05:30",
    end: "06:30",
    attendees: "2",
  });

  await expect(page.getByRole("alert")).toContainText("06:00");
  await findRooms(page, {
    date: "2027-06-02",
    start: "08:00",
    end: "08:30",
    attendees: "2",
  });
  await expect(page.getByRole("alert")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Book Andes" })).toBeVisible();
});

test("shows a booking conflict raised after the results were displayed", async ({
  page,
  request,
}) => {
  await page.goto("/");
  await findRooms(page, {
    date: "2027-06-03",
    start: "09:00",
    end: "10:00",
    attendees: "2",
  });
  await expect(page.getByRole("button", { name: "Book Andes" })).toBeVisible();
  const taken = await request.post("/api/reservations", {
    data: {
      room_id: "andes",
      date: "2027-06-03",
      start: "09:30",
      end: "10:30",
      title: "Taken",
      attendees: 2,
    },
  });
  expect(taken.status()).toBe(201);

  await page.getByRole("button", { name: "Book Andes" }).click();
  await page.getByLabel("Title").fill("Too late");
  await page.getByRole("button", { name: "Confirm booking" }).click();

  await expect(page.getByRole("alert")).toContainText("already booked");
  await expect(page.getByLabel("Title")).toHaveValue("Too late");
});

test("lists the seeded reservations of a day with status and cancel buttons", async ({
  page,
}) => {
  await page.goto("/");

  await showReservations(page, "2027-03-15");

  await expect(page.getByRole("row", { name: /Weekly sync/ })).toContainText(
    "active",
  );
  await expect(page.getByRole("row", { name: /Retrospective/ })).toContainText(
    "cancelled",
  );
  await expect(
    page.getByRole("button", { name: "Cancel Weekly sync" }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Cancel Retrospective" }),
  ).toHaveCount(0);
});

test("says No reservations for a day without any", async ({ page }) => {
  await page.goto("/");

  await showReservations(page, "2027-12-31");

  await expect(page.getByRole("status")).toContainText("No reservations");
});

test("a booking can be made with the keyboard alone", async ({ page }) => {
  await page.goto("/");

  await page.getByLabel("Date", { exact: true }).focus();
  await page.keyboard.type("2027-06-04");
  await page.keyboard.press("Tab");
  await page.keyboard.type("14:00");
  await page.keyboard.press("Tab");
  await page.keyboard.type("15:00");
  await page.keyboard.press("Tab");
  await page.keyboard.type("2");
  await page.keyboard.press("Enter");
  const book = page.getByRole("button", { name: "Book Andes" });
  await expect(book).toBeVisible();
  await book.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByLabel("Title")).toBeFocused();
  await page.keyboard.type("Keyboard only");
  await page.keyboard.press("Enter");

  await expect(page.getByRole("status")).toContainText("Booked Andes");
});

test("renders markup typed into a title as text", async ({ page }) => {
  await page.goto("/");
  await findRooms(page, {
    date: "2027-06-05",
    start: "09:00",
    end: "10:00",
    attendees: "2",
  });
  await page.getByRole("button", { name: "Book Andes" }).click();

  await page
    .getByLabel("Title")
    .fill("<b>bold</b> & <script>alert(1)</script>");
  await page.getByRole("button", { name: "Confirm booking" }).click();
  await showReservations(page, "2027-06-05");

  await expect(
    page.getByRole("cell", {
      name: "<b>bold</b> & <script>alert(1)</script>",
      exact: true,
    }),
  ).toBeVisible();
  await expect(page.locator("main b")).toHaveCount(0);
});
