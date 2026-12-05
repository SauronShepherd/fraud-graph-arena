from __future__ import annotations

from fastapi.testclient import TestClient

from fraud_graph_arena.application import create_app
from fraud_graph_arena.config import Settings


def test_http_genie_endpoint_uses_the_same_local_contract() -> None:
    settings = Settings(environment="test", round_repository="memory", frontend_dist="missing")
    with TestClient(create_app(settings)) as client:
        created = client.post(
            "/api/v1/rounds",
            json={"path_id": "DETECTIVE_ACADEMY", "case_id": "ACADEMY_T02"},
        )
        assert created.status_code == 201, created.text
        round_id = created.json()["id"]
        expected_case_version = created.json()["case_version"]

        response = client.post(
            f"/api/v1/rounds/{round_id}/investigations/genie",
            json={"question": "How many records are there?", "target": "AUTO", "max_operations": 8},
            headers={"X-Correlation-ID": "http-genie-1"},
        )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["contract_version"] == "fga-genie-contract-v1"
    assert body["status"] == "COMPLETED"
    assert body["provenance"]["genie_called"] is False
    assert body["operations"][0]["route"] == "LOCAL_FAST_PATH"
    assert body["operations"][0]["intent"]["case_id"] == "ACADEMY_T02"
    assert body["operations"][0]["intent"]["case_version"] == expected_case_version
    assert body["operations"][0]["sql"]["dialect"] == "CANONICAL_SQL"
    assert body["operations"][0]["sql"]["parameter_names"] == ["case_id", "case_version"]


def test_http_genie_endpoint_returns_a_controlled_local_fallback() -> None:
    settings = Settings(environment="test", round_repository="memory", frontend_dist="missing")
    with TestClient(create_app(settings)) as client:
        round_id = client.post(
            "/api/v1/rounds",
            json={"path_id": "DETECTIVE_ACADEMY", "case_id": "ACADEMY_T02"},
        ).json()["id"]
        response = client.post(
            f"/api/v1/rounds/{round_id}/investigations/genie",
            json={"question": "Explain why this graph proves fraud", "target": "AUTO"},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "GENIE_UNAVAILABLE"
    assert body["operations"][0]["sql"] is None
    assert body["operations"][0]["error_code"] == "GENIE_BACKEND_NOT_CONFIGURED"
