import type { Page } from "@playwright/test";

export async function findRooms(
  page: Page,
  query: { date: string; start: string; end: string; attendees: string },
): Promise<void> {
  await page.getByLabel("Date", { exact: true }).fill(query.date);
  await page.getByLabel("Start time").fill(query.start);
  await page.getByLabel("End time").fill(query.end);
  await page.getByLabel("Attendees").fill(query.attendees);
  await page.getByRole("button", { name: "Find rooms" }).click();
}

export async function showReservations(
  page: Page,
  date: string,
): Promise<void> {
  await page.getByLabel("Reservations date").fill(date);
  await page.getByRole("button", { name: "Show reservations" }).click();
}
