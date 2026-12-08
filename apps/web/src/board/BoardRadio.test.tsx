import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { BoardRadio } from "./BoardRadio";

vi.mock("../narrative/adaptiveRadio", () => ({
  pressureFromCase: (input: { coinsLeft: number; coinsStart: number; timeLeftSeconds: number; timeStartSeconds: number }) => ({ ...input, pressure: 0.25 }),
  AdaptiveRadioModel: class {},
  AdaptiveRadioPlayer: class {},
  loadRadioPolicy: vi.fn(),
  loadSongCatalog: vi.fn(),
  loadSongGraph: vi.fn(),
}));

function manager() {
  return { subscribe: vi.fn(() => () => {}), stopAll: vi.fn() } as never;
}

const pressure = { coinsLeft: 8, coinsStart: 10, timeLeftSeconds: 600, timeStartSeconds: 1200 };

describe("BoardRadio", () => {
  it("renders the period receiver with an explicit off state and physical controls", () => {
    render(<BoardRadio manager={manager()} pressure={pressure} />);

    expect(screen.getByRole("region", { name: "Desk radio" })).toHaveAttribute("data-radio-state", "off");
    expect(screen.getByText("FIELD RECEIVER")).toBeVisible();
    expect(screen.getByText("RADIO OFF")).toBeVisible();
    expect(document.querySelector(".board-radio__dial")).toBeTruthy();
    expect(document.querySelector(".board-radio__knob")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Turn radio on" })).toBeVisible();
    expect(screen.getByRole("button", { name: "Change radio station" })).toBeDisabled();
  });

  it("distinguishes an unavailable catalogue from an audio failure", async () => {
    render(<BoardRadio manager={manager()} pressure={pressure} />);

    fireEvent.click(screen.getByRole("button", { name: "Turn radio on" }));

    await waitFor(() => expect(screen.getByRole("region", { name: "Desk radio" })).toHaveAttribute("data-radio-state", "catalog-unavailable"));
    expect(document.querySelector(".board-radio__topline small")).toHaveTextContent("CATALOGUE OFFLINE");
    expect(screen.getByText("Radio catalogue unavailable")).toBeVisible();
  });
});
