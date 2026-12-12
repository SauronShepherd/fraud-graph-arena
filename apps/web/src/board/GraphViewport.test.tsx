import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { GraphViewport } from "./GraphViewport";
import { routeGraphEdge } from "./graphEdgeRouting";
import type { Graph } from "../api/contracts";

const graph = {
  projection_version: "1",
  nodes: [
    { record_id: "P1", record_type: "PERSON_RECORD", record_subtype: "", label: "Puppy One", source_system_id: "s1", provenance_ref: "r1", safe_summary: "A person." },
    { record_id: "O1", record_type: "ORGANIZATION_RECORD", record_subtype: "", label: "Office One", source_system_id: "s2", provenance_ref: "r2", safe_summary: "An organization." },
  ],
  edges: [{ relationship_id: "E1", source_record_id: "P1", target_record_id: "O1", relationship_family: "DIRECT_SOURCE", relationship_type: "WORKS_FOR", directed: true, provenance: "r3", event_time: "", player_safe_summary: "A published relationship." }],
  node_count: 2,
  edge_count: 1,
} satisfies Graph;

describe("GraphViewport", () => {
  it("renders a 100-node graph fixture with stable scoped counts", () => {
    const nodes = Array.from({ length: 100 }, (_, index) => ({ record_id: `N${index.toString().padStart(3, "0")}`, record_type: "PERSON_RECORD" as const, record_subtype: "", label: `Node ${index}`, source_system_id: "benchmark", provenance_ref: `r${index}`, safe_summary: "Published benchmark record." }));
    const edges = nodes.slice(1).map((node, index) => ({ relationship_id: `E${index.toString().padStart(3, "0")}`, source_record_id: nodes[index].record_id, target_record_id: node.record_id, relationship_family: "DIRECT_SOURCE", relationship_type: "LINKED", directed: true, provenance: `e${index}`, event_time: "", player_safe_summary: "Published benchmark relationship." }));
    render(<GraphViewport graph={{ projection_version: "1", nodes, edges, node_count: nodes.length, edge_count: edges.length }} />);
    expect(screen.getByText("100 nodes · 99 rels")).toBeVisible();
    expect(screen.getByRole("application", { name: "100 nodes in current graph view" })).toBeVisible();
  });

  it("uses a wider, label-on-focus layout for very dense graphs", () => {
    const nodes = Array.from({ length: 300 }, (_, index) => ({ record_id: `N${index.toString().padStart(3, "0")}`, record_type: "PERSON_RECORD" as const, record_subtype: "", label: `Node ${index}`, source_system_id: "benchmark", provenance_ref: `r${index}`, safe_summary: "Published benchmark record." }));
    const edges = nodes.slice(1).map((node, index) => ({ relationship_id: `E${index.toString().padStart(3, "0")}`, source_record_id: nodes[index].record_id, target_record_id: node.record_id, relationship_family: "DIRECT_SOURCE", relationship_type: "LINKED", directed: true, provenance: `e${index}`, event_time: "", player_safe_summary: "Published benchmark relationship." }));
    const { container } = render(<GraphViewport graph={{ projection_version: "1", nodes, edges, node_count: nodes.length, edge_count: edges.length }} />);
    expect(container.querySelector(".graph-canvas--very-dense")).not.toBeNull();
    expect(container.querySelectorAll(".graph-node")).toHaveLength(300);
    expect(container.querySelectorAll(".graph-node-label[opacity=\"0\"]")).toHaveLength(300);
    expect(screen.getByText("Virtual world · pan / zoom")).toBeVisible();
    expect(container.querySelector("[data-testid=\"graph-minimap-viewport\"]")).not.toBeNull();
    expect(container.querySelector(".graph-canvas")).toHaveAttribute("preserveAspectRatio", "xMidYMid meet");
    expect(screen.getByTestId("graph-transform")).toHaveAttribute(
      "transform",
      expect.stringContaining("scale(1.2)"),
    );
  });

  it("keeps labels visible for dense but navigable graph windows", () => {
    const nodes = Array.from({ length: 180 }, (_, index) => ({
      record_id: `N${index.toString().padStart(3, "0")}`,
      record_type: "PERSON_RECORD" as const,
      record_subtype: "",
      label: `Node ${index}`,
      source_system_id: "benchmark",
      provenance_ref: `r${index}`,
      safe_summary: "Published benchmark record.",
    }));
    const { container } = render(
      <GraphViewport
        graph={{ projection_version: "1", nodes, edges: [], node_count: nodes.length, edge_count: 0 }}
      />,
    );
    expect(container.querySelector(".graph-canvas--dense")).not.toBeNull();
    expect(container.querySelectorAll(".graph-node-label")).toHaveLength(180);
    expect(screen.getByTestId("graph-transform")).toHaveAttribute(
      "transform",
      expect.stringContaining("scale(1)"),
    );
  });

  it("keeps the last medium-graph label row above the inspector", () => {
    const nodes = Array.from({ length: 23 }, (_, index) => ({
      record_id: `N${index.toString().padStart(3, "0")}`,
      record_type: "PERSON_RECORD" as const,
      record_subtype: "",
      label: `Node ${index}`,
      source_system_id: "benchmark",
      provenance_ref: `r${index}`,
      safe_summary: "Published benchmark record.",
    }));
    render(<GraphViewport graph={{ projection_version: "1", nodes, edges: [], node_count: nodes.length, edge_count: 0 }} />);

    expect(screen.getByTestId("graph-transform")).toHaveAttribute(
      "transform",
      expect.stringContaining(" -164) scale(1)"),
    );
  });

  it("re-seeds existing nodes when expansion crosses into the dense layout", () => {
    const { container, rerender } = render(<GraphViewport graph={graph} />);
    const compactPosition = container.querySelector("[data-node-id='P1']")?.getAttribute("transform");
    const nodes = Array.from({ length: 25 }, (_, index) => ({
      record_id: index === 0 ? "P1" : `N${index.toString().padStart(2, "0")}`,
      record_type: "PERSON_RECORD" as const,
      record_subtype: "",
      label: index === 0 ? "Puppy One" : `Node ${index}`,
      source_system_id: "expansion",
      provenance_ref: `r${index}`,
      safe_summary: "Published expansion record.",
    }));
    rerender(<GraphViewport graph={{ projection_version: "2", nodes, edges: [], node_count: 25, edge_count: 0 }} />);
    const densePosition = container.querySelector("[data-node-id='P1']")?.getAttribute("transform");
    expect(densePosition).toBeTruthy();
    expect(densePosition).not.toBe(compactPosition);
    expect(screen.getByText("25 nodes · 0 rels")).toBeVisible();
  });

  it("announces omitted graph content when the projection is partial", () => {
    render(<GraphViewport graph={{ ...graph, partial: true, omitted_node_count: 4, omitted_edge_count: 7 }} />);
    expect(screen.getByRole("status")).toHaveTextContent("Partial · 4n · 7r omitted");
    expect(screen.getByRole("status")).toHaveAttribute("aria-label", "Partial projection: 4 nodes and 7 relationships omitted");
  });

  it("supports zoom, layout, family filtering, and semantic selection", () => {
    const onNodeSelect = vi.fn();
    render(<GraphViewport graph={graph} onNodeSelect={onNodeSelect} />);
    expect(screen.getByText("2 nodes · 1 rels")).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "Zoom in" }));
    fireEvent.click(screen.getByRole("button", { name: "Circle layout" }));
    fireEvent.click(screen.getByRole("button", { name: "DIRECT SOURCE" }));
    expect(screen.getByText("2 nodes · 1 rels")).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "DIRECT SOURCE" }));
    expect(screen.getByText("2 nodes · 0 rels")).toBeVisible();
    fireEvent.click(screen.getByText("Semantic evidence list"));
    fireEvent.click(screen.getByRole("button", { name: /Puppy One \(P1\)/ }));
    expect(onNodeSelect).toHaveBeenCalledWith("P1");
    fireEvent.click(screen.getByRole("button", { name: "Focus selection" }));
    expect(screen.getByRole("button", { name: "Show all nodes" })).toBeVisible();
    expect(screen.getByRole("application", { name: /nodes in current graph view/i })).toBeVisible();
  });

  it("keeps node and edge selection callbacks independent", () => {
    const onNodeSelect = vi.fn();
    const onEdgeSelect = vi.fn();
    render(<GraphViewport graph={graph} onNodeSelect={onNodeSelect} onEdgeSelect={onEdgeSelect} />);
    fireEvent.click(screen.getByRole("button", { name: "Puppy One, P1" }));
    expect(onNodeSelect).toHaveBeenLastCalledWith("P1");
    expect(onEdgeSelect).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "WORKS_FOR, E1" }));
    expect(onEdgeSelect).toHaveBeenLastCalledWith("E1");
    expect(onNodeSelect).toHaveBeenCalledTimes(1);
  });

  it("keeps the endpoints readable when a relationship is selected", () => {
    const { container } = render(<GraphViewport graph={graph} />);
    const transform = screen.getByTestId("graph-transform");
    const before = transform.getAttribute("transform");
    fireEvent.click(screen.getByRole("button", { name: "WORKS_FOR, E1" }));
    expect(container.querySelector("[data-node-id='P1']")).not.toHaveClass("dimmed");
    expect(container.querySelector("[data-node-id='O1']")).not.toHaveClass("dimmed");
    expect(transform.getAttribute("transform")).not.toBe(before);
  });

  it("reports controlled relationship filters so the workspace can preserve them", () => {
    const onRelationshipFamiliesChange = vi.fn();
    render(<GraphViewport graph={graph} relationshipFamilies={null} onRelationshipFamiliesChange={onRelationshipFamiliesChange} />);
    fireEvent.click(screen.getByRole("button", { name: "DIRECT SOURCE" }));
    expect(onRelationshipFamiliesChange).toHaveBeenCalledWith(["DIRECT_SOURCE"]);
    fireEvent.click(screen.getByRole("button", { name: "Reset view" }));
    expect(onRelationshipFamiliesChange).toHaveBeenLastCalledWith(null);
  });

  it("collapses and restores a node without changing the source graph", () => {
    const { container } = render(<GraphViewport graph={graph} />);
    fireEvent.click(screen.getByRole("button", { name: "Collapse Puppy One" }));
    expect(screen.getByText("1 nodes · 0 rels")).toBeVisible();
    expect(screen.queryByRole("button", { name: "Puppy One, P1" })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Restore Puppy One" })).toBeVisible();
    expect(container.querySelectorAll(".graph-minimap circle")).toHaveLength(1);
    expect(container.querySelector(".graph-minimap rect")).not.toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Restore Puppy One" }));
    expect(screen.getByRole("button", { name: "Puppy One, P1" })).toBeVisible();
  });

  it("clears selection when the selected node is collapsed", () => {
    const onNodeSelect = vi.fn();
    render(<GraphViewport graph={graph} onNodeSelect={onNodeSelect} />);
    fireEvent.click(screen.getByRole("button", { name: "Puppy One, P1" }));
    expect(screen.getByRole("button", { name: "Fit selection" })).toBeEnabled();
    fireEvent.click(screen.getByRole("button", { name: "Collapse Puppy One" }));
    expect(screen.getByRole("button", { name: "Fit selection" })).toBeDisabled();
    expect(onNodeSelect).toHaveBeenLastCalledWith(null);
  });

  it("renders directed relationships with an arrow marker", () => {
    const { container } = render(<GraphViewport graph={graph} />);
    expect(container.querySelector('path[marker-end="url(#graph-arrow)"]')).toBeTruthy();
    expect(container.querySelector(".graph-edge-hit-target")).toBeTruthy();
  });

  it("routes an edge around a third node without changing its deterministic endpoints", () => {
    const options = {
      edgeId: "E-COLLINEAR",
      source: { x: 0, y: 0 },
      target: { x: 300, y: 0 },
      sourceId: "SOURCE",
      targetId: "TARGET",
      sourceRadius: 22,
      targetRadius: 22,
      obstacles: [{ id: "MIDDLE", point: { x: 150, y: 0 }, radius: 22 }],
    } as const;
    const first = routeGraphEdge(options);
    const second = routeGraphEdge(options);
    expect(first.routed).toBe(true);
    expect(first.path).toContain(" Q ");
    expect(first.midpoint.y).not.toBe(0);
    expect(second).toEqual(first);
  });

  it("keeps unknown node and relationship types visible through default tokens", () => {
    const unknownGraph = {
      ...graph,
      nodes: [
        { ...graph.nodes[0], record_type: "NEW_RECORD_TYPE" },
        graph.nodes[1],
      ],
      edges: [{ ...graph.edges[0], relationship_family: "NEW_FAMILY" }],
    } satisfies Graph;
    const { container } = render(<GraphViewport graph={unknownGraph} />);
    expect(screen.getByRole("button", { name: "Puppy One, P1" })).toBeVisible();
    expect(container.querySelector('[data-edge-id="E1"]')).toBeTruthy();
    expect(container.querySelector('path[marker-end="url(#graph-arrow)"]')).toBeTruthy();
  });

  it("renders explicit statuses, local fraud candidates, and favorite relationships", () => {
    const statusGraph = {
      ...graph,
      nodes: [{ ...graph.nodes[0], status: "DISCARDED" }, graph.nodes[1]],
    } satisfies Graph;
    const { container } = render(
      <GraphViewport
        graph={statusGraph}
        fraudRecordIds={["O1"]}
        favoriteEdgeIds={["E1"]}
      />,
    );
    expect(screen.getByRole("button", { name: "Puppy One, P1" })).toHaveAttribute(
      "aria-description",
      "PERSON_RECORD, DISCARDED",
    );
    expect(screen.getByRole("button", { name: "Office One, O1" })).toHaveAttribute(
      "aria-description",
      "ORGANIZATION_RECORD, CANDIDATE",
    );
    expect(container.querySelector(".graph-edge--favorite")).not.toBeNull();
  });

  it("supports keyboard-operable pan and fit controls", () => {
    render(<GraphViewport graph={graph} />);
    const transform = screen.getByTestId("graph-transform");
    const before = transform.getAttribute("transform");
    fireEvent.click(screen.getByRole("button", { name: "Pan right" }));
    expect(transform.getAttribute("transform")).not.toBe(before);
    fireEvent.click(screen.getByRole("button", { name: "Puppy One, P1" }));
    expect(screen.getByRole("button", { name: "Fit selection" })).toBeEnabled();
    fireEvent.click(screen.getByRole("button", { name: "Fit selection" }));
    fireEvent.click(screen.getByRole("button", { name: "Fit graph" }));
  });

  it("fits the selected node with its visible one-hop context", () => {
    const contextGraph = {
      ...graph,
      nodes: [
        ...graph.nodes,
        { record_id: "A1", record_type: "ACCOUNT_RECORD" as const, record_subtype: "", label: "Account One", source_system_id: "s3", provenance_ref: "r4", safe_summary: "An account." },
      ],
      edges: [
        ...graph.edges,
        { relationship_id: "E2", source_record_id: "P1", target_record_id: "A1", relationship_family: "DIRECT_SOURCE", relationship_type: "USES", directed: true, provenance: "r5", event_time: "", player_safe_summary: "A second published relationship." },
      ],
      node_count: 3,
      edge_count: 2,
    } satisfies Graph;
    render(<GraphViewport graph={contextGraph} />);
    fireEvent.click(screen.getByRole("button", { name: "Puppy One, P1" }));
    const transform = screen.getByTestId("graph-transform");
    fireEvent.click(screen.getByRole("button", { name: "Fit selection" }));
    expect(transform.getAttribute("transform")).toMatch(/scale\((?!1\b)[^)]+\)/);
  });

  it("shows hover previews without replacing the selected record", () => {
    const { container } = render(<GraphViewport graph={graph} />);
    fireEvent.click(screen.getByRole("button", { name: "Puppy One, P1" }));
    const inspector = container.querySelector(".graph-inspector strong");
    expect(inspector?.textContent).toBe("Puppy One");
    const edge = container.querySelector('[data-edge-id="E1"]');
    expect(edge).not.toBeNull();
    fireEvent.mouseEnter(edge!);
    expect(inspector?.textContent).toBe("WORKS_FOR");
    fireEvent.mouseLeave(edge!);
    expect(inspector?.textContent).toBe("Puppy One");
  });
  it("relates two nodes, drags a node and marks status through the single viewport", () => {
    const onAdd = vi.fn();
    const { container, rerender } = render(<GraphViewport graph={graph} onAddRelationship={onAdd} userAddedEdgeIds={new Set(["E1"])} />);
    fireEvent.click(screen.getByRole("button", { name: "Relate nodes" }));
    fireEvent.click(container.querySelector("[data-node-id='P1']")!);
    fireEvent.click(container.querySelector("[data-node-id='O1']")!);
    expect(onAdd).toHaveBeenCalledWith("P1", "O1");
    expect(container.querySelector("[data-edge-id='E1'] path.graph-edge-visible")!.getAttribute("stroke-dasharray")).toBe("10 8");
    const node = container.querySelector("[data-node-id='P1']")!;
    const before = node.getAttribute("transform");
    const svg = screen.getByTestId("graph-canvas");
    const ptr = (type: string, x: number, y: number) => new MouseEvent(type, { bubbles: true, button: 0, clientX: x, clientY: y });
    fireEvent(node, ptr("pointerdown", 10, 10));
    fireEvent(svg, ptr("pointermove", 60, 40));
    fireEvent(svg, ptr("pointerup", 60, 40));
    expect(node.getAttribute("transform")).not.toBe(before);
    const moved = node.getAttribute("transform");
    rerender(<GraphViewport graph={graph} fraudRecordIds={["P1"]} onAddRelationship={onAdd} userAddedEdgeIds={new Set(["E1"])} />);
    expect(container.querySelector("[data-node-id='P1']")!.getAttribute("transform")).toBe(moved);
  });
});
