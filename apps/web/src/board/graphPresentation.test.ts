import { describe, expect, it } from "vitest";
import { graphGridPositions, graphLayoutGap, graphRadialPositions, graphVerticalGap, graphWorldBounds } from "./graphPresentation";

function minPairDistance(points: Array<{ x: number; y: number }>): number {
  let minimum = Number.POSITIVE_INFINITY;
  for (let first = 0; first < points.length; first += 1) {
    for (let second = first + 1; second < points.length; second += 1) {
      minimum = Math.min(minimum, Math.hypot(points[first].x - points[second].x, points[first].y - points[second].y));
    }
  }
  return minimum;
}

describe("graph presentation layout", () => {
  it("gives medium graphs extra deterministic separation before dense mode", () => {
    const ids = Array.from({ length: 23 }, (_, index) => `N${index}`);
    const points = [...graphGridPositions(ids).values()];

    expect(graphLayoutGap(ids.length)).toBe(132);
    expect(minPairDistance(points)).toBeGreaterThanOrEqual(132);
  });

  it("keeps dense grid nodes separated in a virtual world", () => {
    const ids = Array.from({ length: 241 }, (_, index) => `N${index}`);
    const points = [...graphGridPositions(ids).values()];
    const bounds = graphWorldBounds(ids.length);

    expect(minPairDistance(points)).toBeGreaterThanOrEqual(118);
    expect(bounds.maxX).toBeGreaterThan(1120);
    expect(bounds.maxY).toBeGreaterThan(620);
  });

  it("gives very dense rows extra vertical room for selected node details", () => {
    const ids = Array.from({ length: 241 }, (_, index) => `N${index}`);
    const points = [...graphGridPositions(ids).values()];
    const rows = [...new Set(points.map((point) => point.y))].sort((a, b) => a - b);

    expect(graphVerticalGap(ids.length)).toBe(164);
    expect(graphVerticalGap(123)).toBe(132);
    expect(Math.min(...rows.slice(1).map((row, index) => row - rows[index]))).toBe(164);
  });

  it("uses multiple collision-safe rings instead of one compressed circle", () => {
    const ids = Array.from({ length: 241 }, (_, index) => `N${index}`);
    const points = [...graphRadialPositions(ids).values()];
    const uniqueY = new Set(points.map((point) => point.y.toFixed(3)));

    expect(uniqueY.size).toBeGreaterThan(20);
    expect(minPairDistance(points)).toBeGreaterThanOrEqual(100);
  });
});
