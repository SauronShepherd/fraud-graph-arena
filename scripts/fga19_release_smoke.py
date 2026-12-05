"""Exercise local release validation and the SQLite-backed public journey."""

from __future__ import annotations

import copy
from dataclasses import asdict
import json
from pathlib import Path
import sys

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fraud_graph_arena.application import create_app  # noqa: E402
from fraud_graph_arena.config import Settings  # noqa: E402
from fraud_graph_arena.release_engineering import ReleasePromotion, build_release_manifest, validate_release_manifest  # noqa: E402


def _expect(response, status: int) -> dict:
    assert response.status_code == status, response.text
    return response.json() if response.content else {}


def main() -> int:
    stable = build_release_manifest(ROOT, release_id="fga19-stable")
    assert not validate_release_manifest(stable, ROOT)
    promotion = ReleasePromotion(ROOT)
    stable_receipt = promotion.promote(stable, gates={"tests": True, "smoke": True})
    broken = copy.deepcopy(stable)
    broken["release_id"] = "fga19-broken"
    broken["units"][0]["digest"] = "sha256:" + ("0" * 64)
    broken_receipt = promotion.promote(broken, gates={"tests": True, "smoke": True})
    assert broken_receipt.status == "REJECTED"
    candidate = build_release_manifest(ROOT, release_id="fga19-candidate")
    candidate_receipt = promotion.promote(candidate, gates={"tests": True, "smoke": True})
    rollback_receipt = promotion.rollback("fga19-stable")
    assert candidate_receipt.status == "PROMOTED"
    assert rollback_receipt.status == "ROLLED_BACK"

    settings = Settings(environment="test", round_repository="memory", frontend_dist=ROOT / "apps/web/dist", allowed_origins=[])
    with TestClient(create_app(settings)) as client:
        created = _expect(client.post("/api/v1/rounds", json={"player_id": "hercule", "path_id": "DETECTIVE_ACADEMY", "case_id": "ACADEMY_T03"}), 201)
        _expect(client.post(f"/api/v1/rounds/{created['id']}/start"), 200)
        _expect(client.post(f"/api/v1/rounds/{created['id']}/opening/complete"), 200)
        workspace = _expect(client.get(f"/api/v1/rounds/{created['id']}/workspace"), 200)
        assert workspace["round"]["package_version"] == created["package_version"]

    print(json.dumps({"status": "pass", "backend": "local-sqlite-ready", "promotion": {"stable": asdict(stable_receipt), "broken": asdict(broken_receipt), "candidate": asdict(candidate_receipt), "rollback": asdict(rollback_receipt)}}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
