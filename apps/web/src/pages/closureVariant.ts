export type ClosureVariant = "EXCELLENT" | "PARTIAL" | "FAILED";

const EXCELLENT_ENDINGS = new Set(["CLEAN_COLLAR"]);
const PARTIAL_ENDINGS = new Set(["CASE_CLOSED_KENNEL_WRECKED", "THE_SCENT_WENT_COLD"]);

export function closureVariantForEnding(endingCode: string): ClosureVariant {
  if (EXCELLENT_ENDINGS.has(endingCode)) return "EXCELLENT";
  if (PARTIAL_ENDINGS.has(endingCode)) return "PARTIAL";
  return "FAILED";
}
