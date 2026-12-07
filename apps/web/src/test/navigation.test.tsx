import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { App } from "../App";

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" }
  });
}

const paths = {
  sections: [
    {
      id: "DETECTIVE_ACADEMY",
      name: "Detective Academy",
      description: "The public training laboratory.",
      ranked: false,
      status: "OPEN",
      access_message: "Academy doors are open."
    },
    {
      id: "PUPPY",
      name: "Puppy",
      description: "The first ranked trail.",
      ranked: true,
      status: "COMING_SOON",
      access_message: "Ranked cases remain sealed."
    }
  ]
};

const section = {
  path: paths.sections[0],
  cases: [
    {
      id: "ACADEMY_001",
      version: "1.0.0-i01",
      path_id: "DETECTIVE_ACADEMY",
      name: "The Case of the Empty Evidence Board",
      description: "Spoiler-free training file.",
      status: "OPEN"
    }
  ],
  academy_curriculum: {
    curriculum_version: "1.0.0",
    path_id: "DETECTIVE_ACADEMY",
    scenario_count: 9,
    scenarios: [{
      scenario_id: "academy-node-selection",
      scenario_version: "1.0.0",
      title: "The node under the lamp",
      mechanic: "NODE_SELECTION",
      learning_objective: "Select a published node without mistaking a selection for a verdict.",
      path_id: "DETECTIVE_ACADEMY",
      case_id: "ACADEMY_T02",
      seed: "fga16-node-selection-001",
      visible_evidence: ["A bounded graph contains published records."],
      actions: [{ action_id: "SELECT_NODE", label: "Select a visible node", kind: "SELECT_NODE" }],
      tutorial_guidance: ["Selection changes what the inspector shows; it does not accuse anyone."],
      resource_profile: { starting_credits: 9, credits_spent: 0 }
    }]
  }
};

const pendingRound = {
  id: "round-1",
  player_id: "demo-hercule",
  path_id: "DETECTIVE_ACADEMY",
  case_id: "ACADEMY_001",
  case_version: "1.0.0-i01",
  status: "INTRO_PENDING",
  created_at: "2026-08-03T00:00:00Z",
  started_at: "2026-08-03T00:00:01Z",
  intro_completed_at: null
};

const activeRound = {
  ...pendingRound,
  status: "ACTIVE",
  intro_completed_at: "2026-08-03T00:00:02Z"
};

const opening = {
  round: pendingRound,
  case: section.cases[0],
  sequence: {
    id: "ACADEMY_001_OPENING",
    case_id: "ACADEMY_001",
    case_version: "1.0.0-i01",
    kind: "OPENING",
    skippable: true,
    pages: [
      {
        id: "INTRO_1",
        position: 1,
        title: "The Academy Door",
        narration: "Hercule reports for training.",
        image_url: "/assets/academy-intro-01.svg",
        alt_text: "Hercule at the Academy door."
      },
      {
        id: "INTRO_2",
        position: 2,
        title: "A Board with Nothing to Hide",
        narration: "The empty board waits.",
        image_url: "/assets/academy-intro-02.svg",
        alt_text: "Hercule facing an empty training board."
      }
    ]
  }
};

const workspace = {
  round: activeRound,
  case: section.cases[0],
  board_message: "The Academy workspace is intentionally empty.",
  evidence_count: 0,
  suspect_count: 0
  ,path_name: "Detective Academy",
  empty_state_code: "NO_EVIDENCE_REVEALED",
  submission_available: false,
  graph: { projection_version: "1", nodes: [], edges: [], node_count: 0, edge_count: 0 },
  actions: [
    { id: "COMPARE_IDENTITIES", state: "NOT_IMPLEMENTED", reason_code: "CAPABILITY_NOT_IMPLEMENTED", reason: "Identity comparison is not available in Academy yet." },
    { id: "FIND_SHARED_FIELDS", state: "NOT_IMPLEMENTED", reason_code: "CAPABILITY_NOT_IMPLEMENTED", reason: "Exact shared-field analysis is not available in Academy yet." },
    { id: "SEARCH_EVIDENCE", state: "NOT_IMPLEMENTED", reason_code: "CAPABILITY_NOT_IMPLEMENTED", reason: "Evidence search will unlock when the case publishes evidence." },
    { id: "OPEN_CASE_FILE", state: "NOT_IMPLEMENTED", reason_code: "CAPABILITY_NOT_IMPLEMENTED", reason: "Case-file construction is not available in the empty Academy round." }
  ]
};

describe("walking skeleton navigation", () => {
  it("carries Academy 001 through its opening comic to the board", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(jsonResponse(paths))
      .mockResolvedValueOnce(jsonResponse(section))
      .mockResolvedValueOnce(jsonResponse({ ...pendingRound, status: "CREATED" }, 201))
      .mockResolvedValueOnce(jsonResponse(pendingRound))
      .mockResolvedValueOnce(jsonResponse(opening))
      .mockResolvedValueOnce(jsonResponse(activeRound))
      .mockResolvedValueOnce(jsonResponse(workspace))
      .mockResolvedValueOnce(jsonResponse({ commands: [] }));

    render(<MemoryRouter initialEntries={["/"]}><App /></MemoryRouter>);

    fireEvent.click(screen.getByRole("button", { name: /click hercule to enter/i }));
    fireEvent.click(screen.getByRole("link", { name: /choose your trench coat/i }));
    expect(await screen.findByRole("button", { name: /puppy/i })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: /detective academy/i }));
    expect(await screen.findByRole("heading", { name: /academy qualification track/i })).toBeVisible();
    fireEvent.click(await screen.findByRole("button", { name: /open training case/i }));

    expect(await screen.findByRole("img", { name: "Hercule at the Academy door." })).toBeVisible();
    fireEvent.click(screen.getByRole("img", { name: "Hercule at the Academy door." }));
    fireEvent.keyDown(window, { key: " " });
    expect(await screen.findByRole("img", { name: "Hercule facing an empty training board." })).toBeVisible();
    fireEvent.click(screen.getByRole("img", { name: "Hercule facing an empty training board." }));
    fireEvent.keyDown(window, { key: " " });
    await waitFor(() => expect(globalThis.fetch).toHaveBeenCalledTimes(8));
    expect(await screen.findByRole("heading", { name: "The Case of the Empty Evidence Board" })).toBeVisible();
    expect(screen.getByText("ACADEMY_001")).toBeVisible();
    expect(screen.getAllByText(/no evidence has been revealed/i)).toHaveLength(1);
    expect(screen.getByRole("region", { name: "Investigation graph region" })).toBeVisible();
    expect(screen.getByRole("button", { name: /compare identities/i })).toHaveAttribute("aria-disabled", "true");
  });

  it("reconstructs an active Academy board directly from its round route", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(jsonResponse(workspace));

    render(
      <MemoryRouter initialEntries={["/rounds/round-1/board"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(() => expect(screen.getByText("ACADEMY_001")).toBeVisible());
    expect(window.localStorage.getItem("fga.lastRoundId")).toBe("round-1");
  });

  it("reconstructs a comic page from the URL instead of component-local memory", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(jsonResponse(opening));

    render(
      <MemoryRouter initialEntries={["/rounds/round-1/intro?page=2"]}>
        <App />
      </MemoryRouter>
    );

    expect(await screen.findByRole("img", { name: "Hercule facing an empty training board." })).toBeVisible();
    expect(screen.getByText(/panel 2 of 2/i)).toBeInTheDocument();
  });
});
