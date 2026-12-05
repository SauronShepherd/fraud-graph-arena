from __future__ import annotations

import json

import pytest

from fraud_graph_arena.case_packages import CasePackageRegistry


@pytest.mark.parametrize(
    ("path_id", "case_id", "credits"),
    (
        ("DETECTIVE_ACADEMY", "ACADEMY_T02", 9),
        ("PUPPY", "MADDOG", 100),
        ("ADULT_DOG", "BONE_LEDGER", 80),
        ("SENIOR_DOG", "LOVE_LEASHES_OFFSHORE", 55),
    ),
)
def test_one_shared_round_engine_serves_each_path(client, path_id: str, case_id: str, credits: int) -> None:
    created = client.post("/api/v1/rounds", json={"player_id": "hercule", "path_id": path_id, "case_id": case_id})
    assert created.status_code == 201, created.text
    round_id = created.json()["id"]
    assert client.post(f"/api/v1/rounds/{round_id}/start").status_code == 200
    opening = client.get(f"/api/v1/rounds/{round_id}/opening")
    assert opening.status_code == 200, opening.text
    assert opening.json()["case"]["id"] == case_id
    assert client.post(f"/api/v1/rounds/{round_id}/opening/complete").status_code == 200
    workspace = client.get(f"/api/v1/rounds/{round_id}/workspace")
    assert workspace.status_code == 200, workspace.text
    payload = workspace.json()
    assert payload["round"]["path_id"] == path_id
    assert payload["round"]["credits_remaining"] == credits
    assert payload["evidence_count"] > 0
    assert payload["graph"]["node_count"] == payload["evidence_count"]
    assert "expected_truth" not in json.dumps(payload).lower()


@pytest.mark.parametrize(
    ("path_id", "case_id"),
    (
        ("DETECTIVE_ACADEMY", "ACADEMY_T02"),
        ("PUPPY", "MADDOG"),
        ("ADULT_DOG", "BONE_LEDGER"),
        ("SENIOR_DOG", "LOVE_LEASHES_OFFSHORE"),
    ),
)
def test_each_difficulty_path_completes_the_shared_api_game_loop(client, path_id: str, case_id: str) -> None:
    created = client.post("/api/v1/rounds", json={"player_id": "hercule", "path_id": path_id, "case_id": case_id})
    assert created.status_code == 201, created.text
    round_id = created.json()["id"]
    assert client.post(f"/api/v1/rounds/{round_id}/start").status_code == 200
    assert client.post(f"/api/v1/rounds/{round_id}/opening/complete").status_code == 200
    workspace = client.get(f"/api/v1/rounds/{round_id}/workspace").json()
    nodes = workspace["graph"]["nodes"]
    node_ids = [node["record_id"] for node in nodes]
    identity_ids = [node["record_id"] for node in nodes if node["record_type"] == "PERSON_RECORD"]
    actions = {item["id"] for item in workspace["actions"] if item["state"] == "AVAILABLE"}
    if "COMPARE_IDENTITIES" in actions:
        payload = {"idempotency_key": f"{case_id}-identity"}
        if identity_ids:
            payload["focus_record_id"] = identity_ids[0]
        response = client.post(f"/api/v1/rounds/{round_id}/investigations/entity-resolution", json=payload)
        assert response.status_code == 200, response.text
    if "CREATE_HYPOTHESIS" in actions and len(node_ids) >= 2:
        response = client.post(f"/api/v1/rounds/{round_id}/investigations/hypotheses", json={"idempotency_key": f"{case_id}-hypothesis", "source_record_id": node_ids[0], "target_record_id": node_ids[1], "relationship_type": "POSSIBLE_CONTROL"})
        assert response.status_code == 200, response.text
    if "RUN_GRAPH_ANALYSIS" in actions:
        response = client.post(f"/api/v1/rounds/{round_id}/investigations/graph-analytics", json={"idempotency_key": f"{case_id}-graph", "algorithm": "CENTRALITY", "centrality_metric": "degree", "result_limit": 5})
        assert response.status_code == 200, response.text
    claims = [item["claim_id"] for item in workspace["claim_options"]]
    submission = client.post(f"/api/v1/rounds/{round_id}/submission", json={"idempotency_key": f"{case_id}-submit", "suspect_record_ids": [], "evidence_claim_ids": claims})
    assert submission.status_code == 200, submission.text
    assert submission.json()["required_claims_complete"] is True
    assert client.get(f"/api/v1/rounds/{round_id}/closing").status_code == 200
    assert client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]["status"] == "SUBMITTED"


def test_every_published_canonical_package_completes_the_shared_api_game_loop(client) -> None:
    packages = tuple(item for item in CasePackageRegistry().published() if item.kind == "canonical")
    assert len(packages) == 13

    for package in packages:
        created = client.post(
            "/api/v1/rounds",
            json={"player_id": "catalogue-auditor", "path_id": package.path_id.value, "case_id": package.case_id},
        )
        assert created.status_code == 201, f"{package.case_id}: {created.text}"
        round_id = created.json()["id"]
        assert client.post(f"/api/v1/rounds/{round_id}/start").status_code == 200
        assert client.post(f"/api/v1/rounds/{round_id}/opening/complete").status_code == 200

        workspace_response = client.get(f"/api/v1/rounds/{round_id}/workspace")
        assert workspace_response.status_code == 200, f"{package.case_id}: {workspace_response.text}"
        workspace = workspace_response.json()
        nodes = workspace["graph"]["nodes"]
        node_ids = [node["record_id"] for node in nodes]
        identity_ids = [node["record_id"] for node in nodes if node["record_type"] == "PERSON_RECORD"]
        actions = {item["id"] for item in workspace["actions"] if item["state"] == "AVAILABLE"}

        if "COMPARE_IDENTITIES" in actions:
            identity_payload = {"idempotency_key": f"{package.case_id}-identity"}
            if identity_ids:
                identity_payload["focus_record_id"] = identity_ids[0]
            response = client.post(
                f"/api/v1/rounds/{round_id}/investigations/entity-resolution",
                json=identity_payload,
            )
            assert response.status_code == 200, f"{package.case_id}: {response.text}"
        if "CREATE_HYPOTHESIS" in actions and len(node_ids) >= 2:
            response = client.post(
                f"/api/v1/rounds/{round_id}/investigations/hypotheses",
                json={
                    "idempotency_key": f"{package.case_id}-hypothesis",
                    "source_record_id": node_ids[0],
                    "target_record_id": node_ids[1],
                    "relationship_type": "POSSIBLE_CONTROL",
                },
            )
            assert response.status_code == 200, f"{package.case_id}: {response.text}"
        if "RUN_GRAPH_ANALYSIS" in actions:
            response = client.post(
                f"/api/v1/rounds/{round_id}/investigations/graph-analytics",
                json={
                    "idempotency_key": f"{package.case_id}-graph",
                    "algorithm": "CENTRALITY",
                    "centrality_metric": "degree",
                    "result_limit": 5,
                },
            )
            assert response.status_code == 200, f"{package.case_id}: {response.text}"

        claims = [item["claim_id"] for item in workspace["claim_options"]]
        submission = client.post(
            f"/api/v1/rounds/{round_id}/submission",
            json={
                "idempotency_key": f"{package.case_id}-submit",
                "suspect_record_ids": [],
                "evidence_claim_ids": claims,
            },
        )
        assert submission.status_code == 200, f"{package.case_id}: {submission.text}"
        assert submission.json()["required_claims_complete"] is True
        assert client.get(f"/api/v1/rounds/{round_id}/closing").status_code == 200
        assert client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]["status"] == "SUBMITTED"

