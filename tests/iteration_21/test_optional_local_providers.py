from __future__ import annotations

from importlib.util import find_spec
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from fraud_graph_arena.application import create_app
from fraud_graph_arena.config import Settings
from fraud_graph_arena.entity_resolution.engine import EntityResolutionEngine
from fraud_graph_arena.entity_resolution.providers import LocalZinggProvider
from fraud_graph_arena.graph_analytics.providers import LocalGraphFramesProvider
from fraud_graph_arena.providers import ProviderMode, ProviderUnavailableError, select_provider


def test_default_configuration_keeps_optional_engines_out_of_the_game_path() -> None:
    settings = Settings()

    assert settings.graphframes_mode == ProviderMode.PRECOMPUTED
    assert settings.zingg_mode == ProviderMode.PRECOMPUTED


def test_auto_falls_back_only_for_a_typed_provider_boundary() -> None:
    class Unavailable:
        def analyze(self, **kwargs):
            raise ProviderUnavailableError("not installed")

    class Fallback:
        def analyze(self, **kwargs):
            return {"provider": "precomputed"}

    provider = select_provider(ProviderMode.AUTO, fallback=Fallback(), real=Unavailable())

    assert provider.analyze() == {"provider": "precomputed"}


def test_real_does_not_hide_provider_failure() -> None:
    class Unavailable:
        def analyze(self, **kwargs):
            raise ProviderUnavailableError("not installed")

    class Fallback:
        def analyze(self, **kwargs):
            return {"provider": "precomputed"}

    provider = select_provider(ProviderMode.REAL, fallback=Fallback(), real=Unavailable())

    with pytest.raises(ProviderUnavailableError, match="not installed"):
        provider.analyze()


def test_zingg_real_requires_an_explicit_local_runner(tmp_path: Path) -> None:
    provider = LocalZinggProvider(
        engine=EntityResolutionEngine(),
        runner_path=None,
        work_dir=tmp_path,
    )

    with pytest.raises(ProviderUnavailableError, match="FGA_ZINGG_RUNNER"):
        provider.analyze(
            [],
            [],
            analysis_id="a",
            round_id="r",
            idempotency_key="k",
            request_hash="h",
            focus_record_id=None,
            charged_credits=5,
            created_at="now",
        )


@pytest.mark.skipif(find_spec("graphframes") is not None, reason="GraphFrames is installed locally")
def test_graphframes_real_fails_explicitly_when_the_optional_package_is_missing() -> None:
    provider = LocalGraphFramesProvider(master="local[2]", app_name="fga-graphframes-missing")

    with pytest.raises(ProviderUnavailableError, match="requires local pyspark and graphframes"):
        provider.analyze({"nodes": (), "edges": ()}, {"algorithm": "CONNECTED_COMPONENTS"})


def test_real_zingg_failure_refunds_the_game_charge(tmp_path: Path) -> None:
    settings = Settings(
        environment="test",
        round_repository="memory",
        sqlite_path=tmp_path / "rounds.sqlite3",
        frontend_dist=tmp_path / "missing",
        zingg_mode=ProviderMode.REAL,
    )
    with TestClient(create_app(settings)) as client:
        created = client.post("/api/v1/rounds", json={"path_id": "DETECTIVE_ACADEMY", "case_id": "ACADEMY_T02"}).json()
        round_id = created["id"]
        assert client.post(f"/api/v1/rounds/{round_id}/start").status_code == 200
        assert client.post(f"/api/v1/rounds/{round_id}/opening/complete").status_code == 200
        response = client.post(
            f"/api/v1/rounds/{round_id}/investigations/entity-resolution",
            json={"idempotency_key": "real-zingg-unavailable"},
        )
        remaining_credits = client.get(f"/api/v1/rounds/{round_id}/workspace").json()["round"]["credits_remaining"]

    assert response.status_code == 409
    assert response.json()["code"] == "REAL_PROVIDER_UNAVAILABLE"
    assert remaining_credits == 9


@pytest.mark.skipif(find_spec("graphframes") is not None, reason="GraphFrames is installed locally")
def test_real_graphframes_failure_is_visible_and_refunded(tmp_path: Path) -> None:
    settings = Settings(
        environment="test",
        round_repository="memory",
        sqlite_path=tmp_path / "rounds.sqlite3",
        frontend_dist=tmp_path / "missing",
        graphframes_mode=ProviderMode.REAL,
    )
    with TestClient(create_app(settings)) as client:
        created = client.post("/api/v1/rounds", json={"path_id": "DETECTIVE_ACADEMY", "case_id": "ACADEMY_T02"}).json()
        round_id = created["id"]
        assert client.post(f"/api/v1/rounds/{round_id}/start").status_code == 200
        assert client.post(f"/api/v1/rounds/{round_id}/opening/complete").status_code == 200
        response = client.post(
            f"/api/v1/rounds/{round_id}/investigations/graph-analytics",
            json={"algorithm": "CENTRALITY", "centrality_metric": "degree", "result_limit": 5, "idempotency_key": "real-graphframes-unavailable"},
        )
        workspace = client.get(f"/api/v1/rounds/{round_id}/workspace").json()

    assert response.status_code == 200
    assert response.json()["status"] == "FAILED"
    assert response.json()["generation_mode"] == "RUNTIME_FAILURE_BOUNDARY"
    assert workspace["round"]["credits_remaining"] == 9


def test_zingg_runner_output_is_normalized_as_a_real_run(tmp_path: Path) -> None:
    def runner(*, records, work_dir, **kwargs):
        assert records == ({"record_id": "left"},)
        assert work_dir == tmp_path
        return [
            {
                "candidate_id": "Z-REAL-001",
                "left_record_id": "left",
                "right_record_id": "right",
                "entity_type": "PERSON",
                "confidence_band": "HIGH",
                "estimated_score": "0.91",
                "agreement_fields_json": '["email"]',
                "disagreement_fields_json": "[]",
                "missing_fields_json": "[]",
                "provenance_note": "local runner fixture",
            }
        ]

    provider = LocalZinggProvider(
        engine=EntityResolutionEngine(),
        runner_path=None,
        work_dir=tmp_path,
        runner=runner,
    )
    result = provider.analyze(
        [{"record_id": "left"}],
        [],
        analysis_id="a",
        round_id="r",
        idempotency_key="k",
        request_hash="h",
        focus_record_id=None,
        charged_credits=5,
        created_at="now",
    )

    assert result.actual_engine_run is True
    assert result.generation_mode == "REAL_ZINGG_LOCAL"
    assert result.framework_semantics == "ZINGG_NATIVE_ENTITY_RESOLUTION"
    assert result.candidates[0].candidate_id == "Z-REAL-001"


def test_local_spark_smoke_is_local_only() -> None:
    pytest.importorskip("pyspark")
    provider = LocalGraphFramesProvider(master="local[2]", app_name="fga-local-provider-test")
    spark = provider._spark_session()
    try:
        assert spark.sparkContext.master == "local[2]"
        assert spark.range(3).count() == 3
    finally:
        spark.stop()


@pytest.mark.skipif(find_spec("graphframes") is None, reason="optional GraphFrames package is not installed locally")
def test_graphframes_package_is_discoverable_when_the_optional_local_stack_is_installed() -> None:
    assert LocalGraphFramesProvider(master="local[2]", app_name="fga-graphframes-probe").status().available is True
