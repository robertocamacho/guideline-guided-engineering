import { expect, test } from "@playwright/test";
import { showReservations } from "./pages";

test("reschedules a reservation and shows the new times", async ({ page }) => {
  await page.goto("/");
  await showReservations(page, "2027-03-15");

  await page.getByRole("button", { name: "Reschedule Standup" }).click();
  await page.getByLabel("New start time").fill("15:00");
  await page.getByLabel("New end time").fill("15:30");
  await page.getByRole("button", { name: "Confirm reschedule" }).click();

  await expect(page.getByRole("status")).toContainText("Rescheduled");
  const row = page.getByRole("row", { name: /Standup/ });
  await expect(row).toContainText("15:00");
  await expect(row).toContainText("15:30");
  await expect(row).toContainText("active");
  await showReservations(page, "2027-03-15");
  await expect(page.getByRole("row", { name: /Standup/ })).toContainText(
    "15:00",
  );
});

test("a reschedule onto another reservation is rejected and the row is unchanged", async ({
  page,
}) => {
  await page.goto("/");
  await showReservations(page, "2027-03-15");

  await page.getByRole("button", { name: "Reschedule Weekly sync" }).click();
  await page.getByLabel("New start time").fill("10:00");
  await page.getByLabel("New end time").fill("11:00");
  await page.getByRole("button", { name: "Confirm reschedule" }).click();

  await expect(page.getByRole("alert")).toContainText("already booked");
  const row = page.getByRole("row", { name: /Weekly sync/ });
  await expect(row).toContainText("09:00");
  await expect(row).toContainText("10:00");
});

test("a reschedule outside the room's weekly opening is rejected", async ({
  page,
}) => {
  await page.goto("/");
  await showReservations(page, "2027-03-15");

  await page.getByRole("button", { name: "Reschedule Standup" }).click();
  await page.getByLabel("New date").fill("2027-03-20");
  await page.getByRole("button", { name: "Confirm reschedule" }).click();

  await expect(page.getByRole("alert")).toContainText("closed");
});

test("cancelled reservations offer no Reschedule button", async ({ page }) => {
  await page.goto("/");
  await showReservations(page, "2027-03-15");

  await expect(
    page.getByRole("button", { name: "Reschedule Retrospective" }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: "Reschedule Weekly sync" }),
  ).toBeVisible();
});

test("rescheduling works with the keyboard alone", async ({ page }) => {
  await page.goto("/");
  await showReservations(page, "2027-03-15");

  await page
    .getByRole("button", { name: "Reschedule Quarterly planning" })
    .focus();
  await page.keyboard.press("Enter");
  await expect(page.getByLabel("New date")).toBeFocused();
  await page.keyboard.press("Tab");
  await page.keyboard.type("16:00");
  await page.keyboard.press("Tab");
  await page.keyboard.type("17:30");
  await page.keyboard.press("Enter");

  await expect(page.getByRole("status")).toContainText("Rescheduled");
});
