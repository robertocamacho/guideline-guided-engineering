import { expect, test } from "@playwright/test";
import { findRooms } from "./pages";

test("shows the weekly schedule of a room with Closed days", async ({
  page,
}) => {
  await page.goto("/");

  await page.getByLabel("Schedule room").selectOption({ label: "Titicaca" });
  await page.getByRole("button", { name: "Show schedule" }).click();

  const table = page.getByRole("table", { name: "Weekly opening hours" });
  await expect(table.getByRole("row", { name: /Monday/ })).toContainText(
    "07:00–12:00, 13:00–19:00",
  );
  await expect(table.getByRole("row", { name: /Saturday/ })).toContainText(
    "09:00–13:00",
  );
  await expect(table.getByRole("row", { name: /Sunday/ })).toContainText(
    "Closed",
  );
});

test("a room without a configured schedule shows the default opening", async ({
  page,
}) => {
  await page.goto("/");

  await page.getByLabel("Schedule room").selectOption({ label: "Andes" });
  await page.getByRole("button", { name: "Show schedule" }).click();

  const table = page.getByRole("table", { name: "Weekly opening hours" });
  await expect(table.getByRole("row", { name: /Sunday/ })).toContainText(
    "08:00–20:00",
  );
});

test("a saved exception closes a date for search and booking, and is reported in the status region", async ({
  page,
}) => {
  await page.goto("/");

  await page.getByLabel("Schedule room").selectOption({ label: "Andes" });
  await page.getByLabel("Exception date").fill("2027-07-06");
  await page.getByLabel("Exception opening").fill("");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(page.getByRole("status")).toContainText("Saved exception");

  await findRooms(page, {
    date: "2027-07-06",
    start: "09:00",
    end: "10:00",
    attendees: "2",
  });
  await expect(page.getByRole("button", { name: "Book Andes" })).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: "Book Atacama" }),
  ).toBeVisible();
});

test("an exception with two intervals limits what can be booked", async ({
  page,
}) => {
  await page.goto("/");

  await page.getByLabel("Schedule room").selectOption({ label: "Huascarán" });
  await page.getByLabel("Exception date").fill("2027-07-07");
  await page.getByLabel("Exception opening").fill("09:00-12:00, 14:00-18:00");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(page.getByRole("status")).toContainText("Saved exception");

  await findRooms(page, {
    date: "2027-07-07",
    start: "11:00",
    end: "15:00",
    attendees: "15",
  });
  await expect(page.getByRole("status")).toContainText("No rooms");
  await findRooms(page, {
    date: "2027-07-07",
    start: "14:00",
    end: "15:00",
    attendees: "15",
  });
  await expect(
    page.getByRole("button", { name: "Book Huascarán" }),
  ).toBeVisible();
});

test("an exception that would strand a reservation is rejected with the server message", async ({
  page,
}) => {
  await page.goto("/");

  await page.getByLabel("Schedule room").selectOption({ label: "Andes" });
  await page.getByLabel("Exception date").fill("2027-03-15");
  await page.getByLabel("Exception opening").fill("12:00-14:00");
  await page.getByRole("button", { name: "Save exception" }).click();

  await expect(page.getByRole("alert")).toContainText("opening hours");
});

test("an invalid exception shows an alert and the page stays usable", async ({
  page,
}) => {
  await page.goto("/");

  await page.getByLabel("Exception date").fill("2027-02-30");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(page.getByRole("alert")).toContainText("date");

  await page.getByLabel("Exception date").fill("2027-07-08");
  await page.getByLabel("Exception opening").fill("05:00-07:00");
  await page.getByRole("button", { name: "Save exception" }).click();
  await expect(page.getByRole("alert")).toContainText("06:00");
});
