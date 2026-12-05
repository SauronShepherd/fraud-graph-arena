from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from fraud_graph_arena.application import create_app
from fraud_graph_arena.config import Settings


def test_round_routes_are_isolated_by_effective_player_identity(tmp_path: Path) -> None:
    settings = Settings(
        environment="test",
        round_repository="memory",
        require_player_identity=True,
        frontend_dist=tmp_path / "missing",
    )
    with TestClient(create_app(settings)) as client:
        created = client.post(
            "/api/v1/rounds",
            headers={"X-Player-ID": "alice"},
            json={"player_id": "alice", "path_id": "DETECTIVE_ACADEMY", "case_id": "ACADEMY_T02"},
        )
        assert created.status_code == 201, created.text
        round_id = created.json()["id"]

        assert client.get(f"/api/v1/rounds/{round_id}/workspace").status_code == 401
        assert client.get(f"/api/v1/rounds/{round_id}/workspace", headers={"X-Player-ID": "bob"}).status_code == 403
        assert client.post(f"/api/v1/rounds/{round_id}/start", headers={"X-Player-ID": "alice"}).status_code == 200

