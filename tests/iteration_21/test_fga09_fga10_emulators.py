from __future__ import annotations

from fraud_graph_arena.case_data.academy_graph import t02_expandable_graph
from fraud_graph_arena.entity_resolution import BLOCKING_VERSION, EntityResolutionEngine, ZinggEmulator
from fraud_graph_arena.graph_analytics import GraphAnalyticsEngine, GraphFramesEmulator


def test_graphframes_emulator_keeps_legacy_engine_contract() -> None:
    emulator = GraphFramesEmulator()

    assert isinstance(emulator, GraphAnalyticsEngine)
    result = emulator.analyze(
        t02_expandable_graph(),
        {"algorithm": "CONNECTED_COMPONENTS", "directed": False, "result_limit": 20},
    )

    assert result["actual_engine_run"] is False
    assert emulator.provider_id == "GRAPHFRAMES_EMULATOR"


def test_graphframes_emulator_derives_structural_edges_from_safe_attributes() -> None:
    graph = t02_expandable_graph()
    derived = GraphFramesEmulator.derive_exact_relationships(graph)
    pairs = {
        (edge["source_record_id"], edge["target_record_id"], edge["relationship_type"])
        for edge in derived
    }

    assert ("T2-LOGIN-A", "T2-LOGIN-B", "SHARED_DEVICE_ID") in pairs
    assert ("T2-LOGIN-A", "T2-LOGIN-C", "SHARED_IP") in pairs
    assert ("T2-O-BAKERY", "T2-O-GAMMA", "SHARED_ADDRESS") in pairs
    assert all(edge["relationship_family"] == "GRAPHFRAMES_EXACT" for edge in derived)

    result = GraphFramesEmulator().analyze(
        graph,
        {"algorithm": "NEIGHBOURHOOD", "seed_record_id": "T2-LOGIN-A", "max_hops": 1, "result_limit": 20},
    )
    assert result["input_edge_count"] > len(graph["edges"])
    assert result["graphframes_lite_version"] == "fga10-graphframes-lite-v1"


def test_graphframes_emulator_ignores_oversized_shared_infrastructure_groups() -> None:
    nodes = tuple(
        {
            "record_id": f"N-{index:02d}",
            "safe_attributes_json": '{"device":"public-kiosk"}',
        }
        for index in range(33)
    )

    assert GraphFramesEmulator.derive_exact_relationships({"nodes": nodes, "edges": ()}) == ()


def test_zingg_emulator_keeps_legacy_engine_contract() -> None:
    emulator = ZinggEmulator()

    assert isinstance(emulator, EntityResolutionEngine)
    assert emulator.provider_id == "ZINGG_EMULATOR"
    assert BLOCKING_VERSION == "fga09-lite-blocking-v1"


def test_zingg_emulator_blocks_before_comparing_unrelated_records() -> None:
    run = ZinggEmulator().analyze(
        [
            {
                "record_id": "P-A",
                "record_type": "PERSON_RECORD",
                "display_label": "Ada Corgi",
                "safe_attributes_json": '{"given_name":"Ada","surname":"Corgi","email":"ada@example.test"}',
            },
            {
                "record_id": "P-B",
                "record_type": "PERSON_RECORD",
                "display_label": "A. Corgi",
                "safe_attributes_json": '{"given_name":"A.","surname":"Corgi","email":"other@example.test"}',
            },
            {
                "record_id": "P-C",
                "record_type": "PERSON_RECORD",
                "display_label": "Bert Hound",
                "safe_attributes_json": '{"given_name":"Bert","surname":"Hound","email":"bert@example.test"}',
            },
        ],
        analysis_id="blocking-analysis",
        round_id="round-1",
        idempotency_key="blocking-key",
        request_hash="blocking-hash",
        focus_record_id=None,
        charged_credits=0,
        created_at="2026-12-05T00:00:00+00:00",
    )

    assert {(item.left_record_id, item.right_record_id) for item in run.candidates} == {("P-A", "P-B")}
