import { expect, test } from "@playwright/test";

test("lists the seeded rooms", async ({ page }) => {
  await page.goto("/");

  const row = page.getByRole("row", { name: /huascaran/ });
  await expect(row).toContainText("Huascarán");
  await expect(row).toContainText("20");
});

test("registers a room, shows it in the table and keeps it after a reload", async ({
  page,
}) => {
  await page.goto("/");

  await page.getByLabel("Room ID").fill("e2e-lab");
  await page.getByLabel("Name").fill("  E2E Lab ");
  await page.getByLabel("Capacity").fill("6");
  await page.getByRole("button", { name: "Register room" }).click();

  await expect(page.getByRole("row", { name: /e2e-lab/ })).toContainText(
    "E2E Lab",
  );
  await expect(page.getByRole("status")).toContainText(
    "Registered room E2E Lab",
  );
  await page.reload();
  await expect(page.getByRole("row", { name: /e2e-lab/ })).toBeVisible();
});

test("shows the server message for a duplicate room and stays usable", async ({
  page,
}) => {
  await page.goto("/");

  await page.getByLabel("Room ID").fill("andes");
  await page.getByLabel("Name").fill("Another Andes");
  await page.getByLabel("Capacity").fill("3");
  await page.getByRole("button", { name: "Register room" }).click();

  await expect(page.getByRole("alert")).toContainText("already registered");
  await page.getByLabel("Room ID").fill("andes-annex");
  await page.getByRole("button", { name: "Register room" }).click();
  await expect(page.getByRole("row", { name: /andes-annex/ })).toBeVisible();
  await expect(page.getByRole("alert")).toHaveCount(0);
});

test("shows the server message for an invalid capacity", async ({ page }) => {
  await page.goto("/");

  await page.getByLabel("Room ID").fill("bad-cap");
  await page.getByLabel("Name").fill("Bad");
  await page.getByLabel("Capacity").fill("many");
  await page.getByRole("button", { name: "Register room" }).click();

  await expect(page.getByRole("alert")).toContainText("capacity");
  await expect(page.getByRole("row", { name: /bad-cap/ })).toHaveCount(0);
});
