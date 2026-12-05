from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from fraud_graph_arena.application import create_app
from fraud_graph_arena.config import Settings


def _settings(tmp_path: Path) -> Settings:
    return Settings(
        environment="test",
        round_repository="sqlite",
        sqlite_path=tmp_path / f"fga-integration-{uuid4().hex}.sqlite3",
        frontend_dist=tmp_path / "missing",
        allowed_origins=[],
    )


def _active_round(client: TestClient) -> str:
    created = client.post(
        "/api/v1/rounds",
        json={
            "player_id": f"sqlite-integration-{uuid4().hex}",
            "path_id": "DETECTIVE_ACADEMY",
            "case_id": "ACADEMY_T02",
        },
    )
    assert created.status_code == 201, created.text
    round_id = created.json()["id"]
    assert client.post(f"/api/v1/rounds/{round_id}/start").status_code == 200
    assert client.post(f"/api/v1/rounds/{round_id}/opening/complete").status_code == 200
    return round_id


def test_sqlite_state_survives_application_recomposition_and_replays_paid_action(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    with TestClient(create_app(settings)) as first:
        round_id = _active_round(first)
        first_result = first.post(
            f"/api/v1/rounds/{round_id}/investigations/graph-analytics",
            json={"idempotency_key": "sqlite-restart-analysis", "algorithm": "CENTRALITY", "result_limit": 5},
        )
        assert first_result.status_code == 200, first_result.text
        before = first.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]["credits_remaining"]

    with TestClient(create_app(settings)) as second:
        workspace = second.get(f"/api/v1/rounds/{round_id}/workspace")
        replay = second.post(
            f"/api/v1/rounds/{round_id}/investigations/graph-analytics",
            json={"idempotency_key": "sqlite-restart-analysis", "algorithm": "CENTRALITY", "result_limit": 5},
        )

    assert workspace.status_code == 200
    assert workspace.json()["round"]["credits_remaining"] == before
    assert replay.status_code == 200, replay.text
    assert replay.json()["cached"] is True


def test_sqlite_concurrent_same_idempotency_key_has_one_effect(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    with TestClient(create_app(settings)) as client:
        round_id = _active_round(client)
        path = f"/api/v1/rounds/{round_id}/investigations/graph-analytics"
        payload = {"idempotency_key": f"concurrent-{uuid4().hex}", "algorithm": "CENTRALITY", "result_limit": 5}
        with ThreadPoolExecutor(max_workers=8) as pool:
            responses = list(pool.map(lambda _: client.post(path, json=payload), range(8)))
        assert all(response.status_code == 200 for response in responses)
        bodies = [response.json() for response in responses]
        assert len({body["analysis_id"] for body in bodies}) == 1
        assert sum(not body["cached"] for body in bodies) == 1
        ledger = client.get(f"/api/v1/rounds/{round_id}/economy/ledger").json()["entries"]
        assert len(ledger) == 1


def test_sqlite_submission_compensates_receipt_when_round_close_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    with TestClient(create_app(settings)) as client:
        round_id = _active_round(client)
        rounds = client.app.state.container.rounds

        def fail_close(*args, **kwargs):
            raise RuntimeError("synthetic close failure")

        monkeypatch.setattr(rounds, "submit", fail_close)
        with pytest.raises(RuntimeError, match="synthetic close failure"):
            client.post(
                f"/api/v1/rounds/{round_id}/submission",
                json={
                    "idempotency_key": f"compensated-{uuid4().hex}",
                    "suspect_record_ids": ["T2-P-CIPHER-A", "T2-P-CIPHER-B"],
                    "evidence_claim_ids": [
                        "IDENTITY_MERGE", "FALSE_MERGE_REJECTION", "DIRECTED_PAYMENT_CYCLE",
                        "COORDINATED_ADMINISTRATION", "BENIGN_SHARED_INFRASTRUCTURE",
                    ],
                },
            )
        assert client.get(f"/api/v1/rounds/{round_id}/submission").status_code == 404
