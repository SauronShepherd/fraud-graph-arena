import { describe, expect, it, vi } from "vitest";
import { actions } from "./actions";
import * as api from "../api/client";
vi.mock("../api/client", async () => ({ ...(await vi.importActual<typeof import("../api/client")>("../api/client")), createAndStartRound: vi.fn(), getWorkspace: vi.fn() }));
describe("semantic actions", () => {
  it("emits semantic events and preserves context", async () => {
    await expect(actions.BEGIN({ context: {} })).resolves.toMatchObject({ event: { type: "PATHS_REQUESTED" } });
    await expect(actions.SELECT_PATH({ context: {}, payload: { pathId: "DETECTIVE_ACADEMY" } })).resolves.toMatchObject({ event: { type: "PATH_SELECTED" } });
  });
  it("keeps the selected path when opening a resolution receipt", async () => {
    await expect(actions.OPEN_RESOLUTION({ context: { roundId: "round-1", pathId: "PUPPY" } })).resolves.toMatchObject({
      event: { type: "CASE_SUBMITTED", context: { roundId: "round-1", pathId: "PUPPY" } },
      context: { roundId: "round-1", pathId: "PUPPY" },
    });
  });
  it("recovers the path before returning from a persisted round route", async () => {
    vi.mocked(api.getWorkspace).mockResolvedValue({ round: { path_id: "PUPPY" } } as never);
    await expect(actions.RETURN_TO_CATALOGUE({ context: { roundId: "round-1" } })).resolves.toMatchObject({
      event: { type: "RETURNED_TO_CATALOGUE", context: { roundId: "round-1", pathId: "PUPPY" } },
      context: { roundId: "round-1", pathId: "PUPPY" },
    });
    expect(api.getWorkspace).toHaveBeenCalledWith("round-1");
  });
  it("deduplicates an accepted open-case request while pending", async () => {
    let resolveRound!: (value: Awaited<ReturnType<typeof api.createAndStartRound>>) => void;
    vi.mocked(api.createAndStartRound).mockImplementation(() => new Promise((resolve) => { resolveRound = resolve; }));
    const first = actions.OPEN_CASE({ context: { pathId: "DETECTIVE_ACADEMY" }, payload: { caseId: "ACADEMY_001" } });
    await expect(actions.OPEN_CASE({ context: { pathId: "DETECTIVE_ACADEMY" }, payload: { caseId: "ACADEMY_001" } })).rejects.toThrow("ACTION_PENDING");
    resolveRound({ id: "round-1" } as Awaited<ReturnType<typeof api.createAndStartRound>>);
    await first;
  });
});
