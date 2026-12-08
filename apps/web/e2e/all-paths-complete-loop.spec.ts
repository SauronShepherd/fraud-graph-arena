import { expect, test } from "./fixtures/guarded-page";

import { PATHS, assertNoScroll, openCase, submitFirstEvidence } from "./current-game";

for (let pathIndex = 0; pathIndex < PATHS.length; pathIndex += 1) {
  for (let caseIndex = 0; caseIndex < PATHS[pathIndex].cases.length; caseIndex += 1) {
    const caseId = PATHS[pathIndex].cases[caseIndex];
    test(`${caseId} completes its current browser game loop`, async ({ page }) => {
      test.setTimeout(90_000);
      await openCase(page, pathIndex, caseIndex + 1);
      await assertNoScroll(page);
      await expect(page.locator(".graph-canvas")).toBeVisible();

      const submit = page.getByRole("button", { name: "Submit investigation" });
      if (await submit.count()) {
        await submitFirstEvidence(page);
        await expect(page.locator("#resolution-title")).not.toHaveText("");
      }
    });
  }
}
