"""Run the FGA-18 click-to-analytics trace smoke test locally."""

from __future__ import annotations

import gc
import json
from pathlib import Path
import sys

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fraud_graph_arena.application import create_app  # noqa: E402
from fraud_graph_arena.config import Settings  # noqa: E402


def _expect(response, status: int) -> dict:
    assert response.status_code == status, response.text
    return response.json() if response.content else {}


def main() -> int:
    settings = Settings(environment="test", round_repository="memory", frontend_dist=Path(".fga18-missing"), allowed_origins=[])
    with TestClient(create_app(settings)) as client:
        trace_id = "fga18-local-smoke"
        headers = {"X-Trace-ID": trace_id, "X-Correlation-ID": "fga18-local-request"}
        created = _expect(client.post("/api/v1/rounds", headers=headers, json={"player_id": "smoke-player", "path_id": "DETECTIVE_ACADEMY", "case_id": "ACADEMY_T02"}), 201)
        round_id = created["id"]
        _expect(client.post(f"/api/v1/rounds/{round_id}/start", headers=headers), 200)
        _expect(client.post(f"/api/v1/rounds/{round_id}/opening/complete", headers=headers), 200)
        _expect(client.post(f"/api/v1/rounds/{round_id}/investigations/graph-analytics", headers=headers, json={"algorithm": "CENTRALITY", "centrality_metric": "degree", "result_limit": 5}), 200)
        trace = client.app.state.observability.trace(trace_id)
        event_ids = sorted({event["event_id"] for event in trace["events"]})
        assert {"http.request", "domain.graph-analytics.analyze", "repository.economy.reserve"} <= set(event_ids)
        serialized = json.dumps(trace, sort_keys=True).lower()
        assert round_id not in serialized and "smoke-player" not in serialized and "expected_truth" not in serialized
        print(json.dumps({"status": "pass", "trace_id": trace_id, "event_count": trace["event_count"], "event_ids": event_ids, "metrics": trace["metrics"]}, indent=2, sort_keys=True))
    gc.collect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
