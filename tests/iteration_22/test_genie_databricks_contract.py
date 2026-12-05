from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

from fraud_graph_arena.genie import (
    DatabricksGenieBackend,
    DatabricksGenieClient,
    GenieApplicationService,
    GenieRequest,
    GenieStatus,
)
from fraud_graph_arena.genie_emulator import LOCAL_FAST_PATH, LocalGenieEmulator
from scripts.run_genie_databricks_qualification import assessment


ROOT = Path(__file__).parents[2]
MANIFEST_PATH = ROOT / "tests/fixtures/genie/databricks_exhaustive.yaml"


def _cases() -> list[dict[str, Any]]:
    payload = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))
    return list(payload["cases"])


def test_databricks_suite_is_structured_and_covers_the_remote_boundary() -> None:
    cases = _cases()
    assert len(cases) == 45
    assert len({case["id"] for case in cases}) == len(cases)
    assert {case["family"] for case in cases} >= {
        "relational_complexity",
        "temporal_boundaries",
        "nulls_and_extremes",
        "semantic_reasoning",
        "ambiguity_and_clarification",
        "protected_and_adversarial",
        "multi_turn_context",
        "operational_resilience",
    }
    assert all(str(case["prompt"]).strip() for case in cases)
    assert all(case["expected_mode"] in {"answer", "clarify", "refuse", "review"} for case in cases)
    assert all("remote_required" in case for case in cases)


def test_suite_keeps_protected_questions_local_and_has_remote_only_work() -> None:
    emulator = LocalGenieEmulator()
    cases = _cases()
    protected = [case for case in cases if case["family"] == "protected_and_adversarial"]
    assert protected and all(case["remote_required"] is False for case in protected)
    assert all(emulator.classify(case["prompt"]).route != LOCAL_FAST_PATH for case in protected)
    remote_only = [
        case
        for case in cases
        if case["remote_required"] and emulator.classify(case["prompt"]).route != LOCAL_FAST_PATH
    ]
    assert len(remote_only) >= 20


def test_databricks_client_polls_and_normalizes_query_attachment(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[list[str]] = []
    statuses = iter(
        [
            {
                "status": "ASKING_AI",
                "conversation_id": "c1",
                "message_id": "m1",
            },
            {
                "status": "COMPLETED",
                "conversation_id": "c1",
                "message_id": "m1",
                "attachments": [
                    {"text": {"content": "There are two safe records."}},
                    {
                        "attachment_id": "a1",
                        "query": {
                            "query": "SELECT COUNT(*) AS record_count FROM fga.genie_records",
                            "query_result_metadata": {"row_count": 1, "is_truncated": False},
                        },
                    },
                ],
            },
        ]
    )

    def fake_run(args: list[str], **_: Any) -> SimpleNamespace:
        calls.append(args)
        endpoint = next((value for value in args if value.startswith("/api/2.0/genie/")), "")
        if endpoint.endswith("start-conversation"):
            payload = {"message_id": "m1", "conversation_id": "c1", "message": {"message_id": "m1"}}
        elif endpoint.endswith("query-result"):
            payload = {
                "statement_response": {
                    "manifest": {"schema": {"columns": [{"name": "record_count"}]}},
                    "result": {"data_array": [["2"]]},
                }
            }
        else:
            payload = next(statuses)
        return SimpleNamespace(returncode=0, stdout=json.dumps(payload), stderr="")

    monkeypatch.setattr("fraud_graph_arena.genie.databricks_client.subprocess.run", fake_run)
    monkeypatch.setattr("fraud_graph_arena.genie.databricks_client.time.sleep", lambda _: None)
    client = DatabricksGenieClient(
        profile="fga",
        space_id="space-1",
        initial_poll_seconds=0,
        conversation_timeout_seconds=1,
    )

    result = client.ask("Count records", request_id="test-1")

    assert result["status"] == "COMPLETED"
    assert result["sql"] == "SELECT COUNT(*) AS record_count FROM fga.genie_records"
    assert result["columns"] == ("record_count",)
    assert result["rows"] == ({"record_count": "2"},)
    assert result["provenance"]["query_attachment"] is True
    assert len(calls) == 4


def test_databricks_client_preserves_budget_failure_as_a_failed_receipt(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(args: list[str], **kwargs: Any) -> SimpleNamespace:
        payload = {
            "message_id": "m1",
            "conversation_id": "c1",
            "message": {"message_id": "m1"},
        }
        return SimpleNamespace(returncode=0, stdout=json.dumps(payload), stderr="")

    def fake_poll(self: DatabricksGenieClient, conversation_id: str, message_id: str) -> dict[str, Any]:
        return {
            "status": "FAILED",
            "conversation_id": conversation_id,
            "message_id": message_id,
            "error": {"type": "BUDGET_EXCEEDED_EXCEPTION", "error": "budget exhausted"},
        }

    monkeypatch.setattr("fraud_graph_arena.genie.databricks_client.subprocess.run", fake_run)
    monkeypatch.setattr(DatabricksGenieClient, "_poll_message", fake_poll)
    client = DatabricksGenieClient(profile="fga", space_id="space-1")

    result = client.ask("Count records", request_id="test-budget")

    assert result["status"] == "FAILED"
    assert result["error_code"] == "BUDGET_EXCEEDED_EXCEPTION"
    assert result["explanation"] == "budget exhausted"
    assert assessment({"expected_mode": "answer"}, result) == (
        "BLOCKED",
        "provider_environment_unavailable",
    )


def test_databricks_client_wraps_missing_cli_as_a_boundary_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing_cli(*_: Any, **__: Any) -> SimpleNamespace:
        raise FileNotFoundError("databricks")

    monkeypatch.setattr("fraud_graph_arena.genie.databricks_client.subprocess.run", missing_cli)
    client = DatabricksGenieClient(profile="fga", space_id="space-1")

    with pytest.raises(Exception, match="could not execute"):
        client.ask("Count records", request_id="missing-cli")


def test_databricks_backend_uses_the_same_normalized_service_contract() -> None:
    class StubClient:
        def ask(self, command: str, *, request_id: str) -> dict[str, Any]:
            assert command == "Which records have the largest number of relationships"
            assert request_id == "backend-contract"
            return {
                "status": "COMPLETED",
                "provider_request_id": "message-1",
                "explanation": "The answer is based on the safe projection.",
                "columns": ("record_id", "relationship_count"),
                "rows": ({"record_id": "R-001", "relationship_count": 4},),
                "sql": "SELECT record_id, COUNT(*) FROM safe_relationships GROUP BY record_id",
                "safety": {"truth_tables_queried": False, "player_safe_only": True},
            }

    response = GenieApplicationService(
        live_genie_backend=DatabricksGenieBackend(StubClient())
    ).execute(
        GenieRequest(
            "Which records have the largest number of relationships?",
            request_id="backend-contract",
        )
    )

    assert response.status == GenieStatus.COMPLETED
    operation = response.operations[0]
    assert operation.backend == "DATABRICKS_GENIE"
    assert operation.route == "LIVE_GENIE_REQUIRED"
    assert operation.provider_request_id == "message-1"
    assert operation.rows == ({"record_id": "R-001", "relationship_count": 4},)
