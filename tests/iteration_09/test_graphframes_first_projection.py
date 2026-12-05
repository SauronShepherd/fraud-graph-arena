from __future__ import annotations

from fraud_graph_arena.case_packages import CasePackageRegistry


def test_t02_graphframes_projection_adds_exact_relationships_without_changing_workspace_graph() -> None:
    package = CasePackageRegistry().require("ACADEMY_T02")

    workspace_graph = package.graph()
    analysis_graph = package.analysis_graph()

    assert workspace_graph["edge_count"] == 21
    assert analysis_graph["edge_count"] == 26
    assert analysis_graph["projection_version"].endswith("+graphframes-exact-v1")
    exact_edges = [edge for edge in analysis_graph["edges"] if edge.relationship_id.startswith("T2-GF-")]
    assert len(exact_edges) == 5
    assert all(edge.relationship_family == "GRAPHFRAMES_EXACT" for edge in exact_edges)
    assert all(edge.directed is False for edge in exact_edges)
    assert all(edge.player_safe_summary for edge in exact_edges)
    assert all("expected_truth" not in edge.player_safe_summary.lower() for edge in exact_edges)
