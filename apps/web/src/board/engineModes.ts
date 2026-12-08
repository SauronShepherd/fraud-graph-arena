import type { GenieQueryMode } from "../api/contracts";

export type BoardEngineId = "graphframes" | "zingg" | "genie";

export interface BoardEngineMode {
  id: BoardEngineId;
  api: GenieQueryMode;
  label: string;
  cost: number;
  minutes: number;
  includes: string;
}

/** Player-facing engine contract. Keep costs and labels in one place. */
export const BOARD_ENGINE_MODES: readonly BoardEngineMode[] = Object.freeze([
  { id: "graphframes", api: "GRAPHFRAMES", label: "GraphFrames", cost: 1, minutes: 1, includes: "equal relationships and simple prompts" },
  { id: "zingg", api: "ZINGG", label: "Zingg", cost: 2, minutes: 2, includes: "equal and similar relationships with simple prompts" },
  { id: "genie", api: "GENIE", label: "Databricks Genie", cost: 3, minutes: 3, includes: "equal and similar relationships with complex Genie prompts" },
]);

export function boardEngineMode(id: BoardEngineId): BoardEngineMode {
  return BOARD_ENGINE_MODES.find((mode) => mode.id === id) ?? BOARD_ENGINE_MODES[0];
}

export function resolveBoardEngineModes(actionCosts?: Record<string, number>): readonly BoardEngineMode[] {
  return BOARD_ENGINE_MODES.map((mode) => {
    const aliases = [mode.api, mode.id.toUpperCase(), `${mode.api}_COST`, `${mode.id.toUpperCase()}_COST`, `ENGINE_${mode.id.toUpperCase()}`];
    const cost = aliases.map((key) => actionCosts?.[key]).find((value) => typeof value === "number" && Number.isFinite(value));
    return cost === undefined ? mode : { ...mode, cost };
  });
}
