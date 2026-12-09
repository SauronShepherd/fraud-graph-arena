import { describe, expect, it } from "vitest";
import { closureVariantForEnding } from "./closureVariant";

describe("closureVariantForEnding", () => {
  it.each([
    ["CLEAN_COLLAR", "EXCELLENT"],
    ["CASE_CLOSED_KENNEL_WRECKED", "PARTIAL"],
    ["THE_SCENT_WENT_COLD", "PARTIAL"],
    ["BISCUIT_BUDGET_BLOWN", "FAILED"],
    ["CHASED_EVERY_SQUIRREL", "FAILED"],
    ["BARKING_UP_THE_WRONG_TREE", "FAILED"],
  ])("maps %s to %s", (endingCode, expected) => {
    expect(closureVariantForEnding(endingCode)).toBe(expected);
  });

  it("fails closed for an unknown backend code", () => {
    expect(closureVariantForEnding("UNRECOGNISED_ENDING")).toBe("FAILED");
  });
});
