from pathlib import Path

from fraud_graph_arena.genie import ExternalGenieBackend, GenieApplicationService, GenieRequest, GenieStatus
from fraud_graph_arena.genie.contract import ExecutionTarget
from fraud_graph_arena.genie.sql import render_sql
from fraud_graph_arena.genie_emulator import GenieIntent
from fraud_graph_arena.web.api_models import GenieQueryRequest


ROOT = Path(__file__).parents[2]


def test_lakebase_fast_path_qualifies_the_dedicated_schema() -> None:
    statement = render_sql(
        GenieIntent(operation="COUNT", subject="RECORDS", case_id="CASE-1", case_version="v1"),
        dialect=ExecutionTarget.LAKEBASE,
        schema="fga_genie",
    )

    assert "FROM fga_genie.genie_records" in statement.sql
    assert "JOIN fga_genie.genie_publications" in statement.sql


def test_genie_request_accepts_a_client_idempotency_key() -> None:
    request = GenieQueryRequest(question="List records", idempotency_key="typewriter-1")

    assert request.idempotency_key == "typewriter-1"


def test_remote_sql_guard_rejects_non_read_only_provider_sql() -> None:
    class Provider:
        def ask(self, command: str, *, request_id: str) -> dict:
            return {
                "status": "COMPLETED",
                "sql": "DELETE FROM fga_genie.fraud_relationships",
                "columns": [],
                "rows": [],
            }

    response = GenieApplicationService(
        live_genie_backend=ExternalGenieBackend(Provider())
    ).execute(GenieRequest("Explain the relationship network", mode="GENIE"))

    assert response.status == GenieStatus.REFUSED
    assert response.operations[0].error_code == "GENIE_PROVIDER_SQL_REJECTED"


def test_lakebase_read_model_contains_only_explicit_genie_sources() -> None:
    ddl = (ROOT / "sql/lakebase/fga_genie_read_model_v1.sql").read_text(encoding="utf-8")

    assert "CREATE SCHEMA IF NOT EXISTS fga_genie" in ddl
    assert "CREATE OR REPLACE VIEW fga_genie.fraud_case_records" in ddl
    assert "CREATE OR REPLACE VIEW fga_genie.fraud_relationships" in ddl
    assert "GRANT SELECT ON fga_genie.fraud_case_records" in ddl
