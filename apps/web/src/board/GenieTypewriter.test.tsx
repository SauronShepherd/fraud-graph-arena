import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { GenieTypewriter } from "./GenieTypewriter";
import type { Workspace } from "../api/contracts";

const api = vi.hoisted(() => ({ runGenieQuery: vi.fn() }));
vi.mock("../api/client", () => api);

const workspace = {
  round: { id: "round-mode-test", status: "ACTIVE", credits_remaining: 20 },
  claim_options: [],
} as unknown as Workspace;

const completed = {
  request_id: "mode-test",
  contract_version: "fga-genie-contract-v1",
  status: "COMPLETED",
  route: "LOCAL_FAST_PATH",
  operations: [{ operation_id: "op-1", command: "List all records", status: "COMPLETED", route: "LOCAL_FAST_PATH", backend: "LOCAL_EMULATOR", explanation: "Done", columns: [], rows: [], error_code: null }],
  explanation: "Done",
};

describe("GenieTypewriter query modes", () => {
  it("offers four visible cumulative modes with their fixed costs", () => {
    render(<GenieTypewriter workspace={workspace} />);

    expect(screen.getByRole("button", { name: /Normal.*1 coin.*1m/i })).toBeVisible();
    expect(screen.getByRole("button", { name: /GraphFrames.*2 coins.*2m/i })).toBeVisible();
    expect(screen.getByRole("button", { name: /Zingg.*3 coins.*3m/i })).toBeVisible();
    expect(screen.getByRole("button", { name: /Genie.*4 coins.*4m/i })).toBeVisible();
  });

  it("sends the selected remote Genie mode and charges only completed responses", async () => {
    api.runGenieQuery.mockResolvedValue(completed);
    const onCommandCost = vi.fn();
    render(<GenieTypewriter workspace={workspace} onCommandCost={onCommandCost} />);

    fireEvent.click(screen.getByRole("button", { name: /Genie.*4 coins.*4m/i }));
    fireEvent.change(screen.getByRole("textbox", { name: "Genie command" }), { target: { value: "Explain this case" } });
    fireEvent.click(screen.getByRole("button", { name: "Run Genie command" }));

    await waitFor(() => expect(api.runGenieQuery).toHaveBeenCalledWith("round-mode-test", { question: "Explain this case", target: "GENIE", mode: "GENIE" }));
    expect(onCommandCost).toHaveBeenCalledWith("genie", 4, 4);
  });

  it("does not charge an inaccessible remote response", async () => {
    api.runGenieQuery.mockResolvedValue({ ...completed, status: "GENIE_UNAVAILABLE", operations: [] });
    const onCommandCost = vi.fn();
    render(<GenieTypewriter workspace={workspace} onCommandCost={onCommandCost} />);

    fireEvent.click(screen.getByRole("button", { name: /Genie.*4 coins.*4m/i }));
    fireEvent.change(screen.getByRole("textbox", { name: "Genie command" }), { target: { value: "Explain this case" } });
    fireEvent.click(screen.getByRole("button", { name: "Run Genie command" }));

    await waitFor(() => expect(screen.getByText(/No he podido entender esa orden/i)).toBeVisible());
    expect(onCommandCost).not.toHaveBeenCalled();
  });
});
