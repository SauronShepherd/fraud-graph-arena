import { expect, test } from "@playwright/test";

test("Academy walking skeleton preserves comic and board context across refresh", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: /click hercule to enter/i }).click();
  await page.getByRole("link", { name: /choose your trench coat/i }).click();

  await expect(page.getByRole("button", { name: /puppy/i })).toBeEnabled();
  await page.getByRole("button", { name: /detective academy/i }).click();
  await expect(page.getByRole("heading", { name: /academy qualification track/i })).toBeVisible();
  await expect(page.getByText(/12 mechanics · one complete loop/i)).toBeVisible();
  await page.getByRole("article").filter({ hasText: "ACADEMY_001" }).getByRole("button", { name: /open training case/i }).click();

  await expect(page.getByRole("heading", { name: "The Case of the Empty Evidence Board" })).toBeVisible();
  await page.getByRole("button", { name: /next page/i }).click();
  await expect(page.getByText(/the first room has no culprit/i).first()).toBeVisible();
  await expect(page).toHaveURL(/\/intro\?page=2$/);

  await page.reload();
  await expect(page.getByText(/the first room has no culprit/i).first()).toBeVisible();
  await expect(page.getByText(/page 2 of 4/i)).toBeVisible();

  await page.getByRole("button", { name: /next page/i }).click();
  await page.getByRole("button", { name: /next page/i }).click();

  await page.getByRole("button", { name: /enter the academy/i }).click();
  await expect(page).toHaveURL(/\/board$/);
  await expect(page.getByRole("heading", { name: "The Case of the Empty Evidence Board" })).toBeVisible();
  await expect(page.getByText("ACADEMY_001")).toBeVisible();

  await page.reload();
  await expect(page.getByRole("heading", { name: "The Case of the Empty Evidence Board" })).toBeVisible();
  await expect(page.getByText("ACADEMY_001")).toBeVisible();
  await expect(page.getByRole("heading", { name: /evidence graph/i })).toBeVisible();
});
