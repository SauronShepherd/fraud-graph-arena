from __future__ import annotations

from fastapi.testclient import TestClient

from fraud_graph_arena.application import create_app
from fraud_graph_arena.config import Settings
from fraud_graph_arena.genie import ExternalGenieBackend, GenieApplicationService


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


def _active_round(client: TestClient) -> str:
    created = client.post("/api/v1/rounds", json={"path_id": "DETECTIVE_ACADEMY", "case_id": "ACADEMY_T02"}).json()
    round_id = created["id"]
    assert client.post(f"/api/v1/rounds/{round_id}/start").status_code == 200
    assert client.post(f"/api/v1/rounds/{round_id}/opening/complete").status_code == 200
    return round_id


def test_http_local_modes_use_their_fixed_costs_and_time_deductions() -> None:
    expected = {
        "GRAPHFRAMES": (1, 1),
        "ZINGG": (2, 2),
    }
    settings = Settings(environment="test", round_repository="memory", frontend_dist="missing")
    with TestClient(create_app(settings)) as client:
        for mode, (credits, minutes) in expected.items():
            round_id = _active_round(client)
            before = client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]
            response = client.post(
                f"/api/v1/rounds/{round_id}/investigations/genie",
                json={"question": "List all relationships", "mode": mode, "target": "LOCAL"},
            )
            assert response.status_code == 200, response.text
            assert response.json()["status"] == "COMPLETED"
            after = client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]
            assert before["credits_remaining"] - after["credits_remaining"] == credits
            assert before["time_remaining_seconds"] - after["time_remaining_seconds"] == minutes * 60


def test_http_genie_mode_without_remote_access_is_free() -> None:
    settings = Settings(environment="test", round_repository="memory", frontend_dist="missing")
    with TestClient(create_app(settings)) as client:
        round_id = _active_round(client)
        before = client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]
        response = client.post(
            f"/api/v1/rounds/{round_id}/investigations/genie",
            json={"question": "Explain the case in natural language", "mode": "GENIE", "target": "GENIE"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "GENIE_UNAVAILABLE"
        after = client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]
        assert after["credits_remaining"] == before["credits_remaining"]
        assert after["time_remaining_seconds"] == before["time_remaining_seconds"]


class _RemoteProvider:
    name = "TEST_REMOTE_GENIE"

    def ask(self, command: str, *, request_id: str) -> dict:
        return {
            "status": "SUCCEEDED",
            "columns": [],
            "rows": [],
            "intent": {"operation": "COUNT", "subject": "RECORDS", "case_id": "ACADEMY_T02"},
            "provider_request_id": request_id,
        }


def test_http_genie_mode_with_remote_access_charges_three_credits_and_minutes() -> None:
    settings = Settings(environment="test", round_repository="memory", frontend_dist="missing")
    app = create_app(settings)
    app.state.container.genie = GenieApplicationService(live_genie_backend=ExternalGenieBackend(_RemoteProvider()))
    with TestClient(app) as client:
        round_id = _active_round(client)
        before = client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]
        response = client.post(
            f"/api/v1/rounds/{round_id}/investigations/genie",
            json={"question": "Explain the case in natural language", "mode": "GENIE", "target": "GENIE"},
        )
        assert response.status_code == 200, response.text
        assert response.json()["status"] == "COMPLETED"
        after = client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]
        assert before["credits_remaining"] - after["credits_remaining"] == 3
        assert before["time_remaining_seconds"] - after["time_remaining_seconds"] == 3 * 60


def test_http_genie_replay_with_same_idempotency_key_does_not_charge_twice() -> None:
    settings = Settings(environment="test", round_repository="memory", frontend_dist="missing")
    app = create_app(settings)
    app.state.container.genie = GenieApplicationService(live_genie_backend=ExternalGenieBackend(_RemoteProvider()))
    with TestClient(app) as client:
        round_id = _active_round(client)
        before = client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]
        payload = {"question": "Explain the case in natural language", "mode": "GENIE", "target": "GENIE", "idempotency_key": "typewriter-replay-1"}
        first = client.post(f"/api/v1/rounds/{round_id}/investigations/genie", json=payload)
        second = client.post(f"/api/v1/rounds/{round_id}/investigations/genie", json=payload)
        after = client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["request_id"] == second.json()["request_id"]
    assert after["credits_remaining"] == before["credits_remaining"] - 3
    assert after["time_remaining_seconds"] == before["time_remaining_seconds"] - 3 * 60
