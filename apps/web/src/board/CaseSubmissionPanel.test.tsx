import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { CaseSubmissionPanel } from "./CaseSubmissionPanel";
import type { Graph, Workspace } from "../api/contracts";

const api = vi.hoisted(() => ({ getWorkspace: vi.fn(), submitCase: vi.fn() }));
vi.mock("../api/client", () => api);

const workspace = {
  round: { id: "round-11", status: "ACTIVE", credits_remaining: 3 },
  submission_available: true,
  action_costs: { COMPARE_IDENTITIES: 3, RUN_GRAPH_ANALYSIS: 3 },
  claim_options: [
    { claim_id: "IDENTITY_MERGE", label: "The matching contact pair supports one identity.", claim_type: "IDENTITY", required: true },
  ],
} as unknown as Workspace;
const graph = { nodes: [{ record_id: "P1", label: "Cipher" }, { record_id: "P2", label: "Alias" }] } as unknown as Graph;

describe("CaseSubmissionPanel", () => {
  beforeEach(() => {
    api.getWorkspace.mockReset();
    api.getWorkspace.mockResolvedValue({ round: { version: 11 } });
    api.submitCase.mockReset();
  });

  it("shows the economy and submits graph/typewriter selections with one retry key", async () => {
    api.submitCase.mockResolvedValue({ submission_id: "s1" });
    render(<CaseSubmissionPanel workspace={workspace} graph={graph} selectedSuspectIds={["P1"]} selectedClaimIds={["IDENTITY_MERGE"]} />);
    expect(screen.getByText(/3 credits left/i)).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: /Review and file investigation/i }));
    fireEvent.click(screen.getByRole("button", { name: /Confirm and file investigation/i }));
    await waitFor(() => expect(api.submitCase).toHaveBeenCalledOnce());
    expect(api.submitCase.mock.calls[0][1].suspect_record_ids).toEqual(["P1"]);
    expect(api.submitCase.mock.calls[0][1].evidence_claim_ids).toEqual(["IDENTITY_MERGE"]);
    expect(api.submitCase.mock.calls[0][1].expected_round_version).toBe(11);
    expect(api.submitCase.mock.calls[0][1].idempotency_key).toBeTruthy();
  });

  it("renders the package-owned cost instead of a hard-coded Academy price", () => {
    const packageWorkspace = {
      ...workspace,
      round: { id: "round-12", status: "ACTIVE", credits_remaining: 80 },
      action_costs: { COMPARE_IDENTITIES: 6, RUN_GRAPH_ANALYSIS: 5 },
      claim_options: [{ claim_id: "CLAIM-CHEST", label: "Chester controls the reporting network.", claim_type: "ROLE", required: true }],
    } as unknown as Workspace;
    render(<CaseSubmissionPanel workspace={packageWorkspace} graph={graph} />);
    expect(screen.getByText(/identity comparison costs 6 credits; graph analysis costs 5 credits/i)).toBeVisible();
    expect(screen.getByText(/Chester controls the reporting network/i)).toBeVisible();
  });

  it("shows the live board balance when a paid engine has already run", () => {
    render(<CaseSubmissionPanel workspace={workspace} graph={graph} creditsRemaining={1} />);

    expect(screen.getByText(/1 credits left/i)).toBeVisible();
    expect(screen.queryByText(/3 credits left/i)).not.toBeInTheDocument();
  });

  it("explains an empty training board instead of offering an unsupported submission", () => {
    const trainingWorkspace = {
      ...workspace,
      submission_available: false,
      claim_options: [],
    } as unknown as Workspace;

    render(<CaseSubmissionPanel workspace={trainingWorkspace} graph={{ nodes: [] } as unknown as Graph} />);

    expect(screen.getByRole("heading", { name: /training board complete/i })).toBeVisible();
    expect(screen.getByText(/has no evidence or submission contract/i)).toBeVisible();
    expect(screen.queryByRole("button", { name: /submit investigation/i })).not.toBeInTheDocument();
    expect(api.submitCase).not.toHaveBeenCalled();
  });

  it("renders accessible claim checkboxes and blocks incomplete filing", () => {
    render(<CaseSubmissionPanel workspace={workspace} graph={graph} selectedSuspectIds={[]} selectedClaimIds={[]} />);
    expect(screen.getByRole("checkbox", { name: /IDENTITY_MERGE/i })).toBeVisible();
    expect(screen.getByText(/Add at least one fraud candidate/i)).toBeVisible();
    expect(screen.getByRole("button", { name: /Review and file/i })).toBeDisabled();
  });
});
