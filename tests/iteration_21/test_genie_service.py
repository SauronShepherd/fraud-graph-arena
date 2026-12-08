from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from fraud_graph_arena.config import Settings
from fraud_graph_arena.genie import (
    BackendUnavailableError,
    ExecutionTarget,
    ExternalGenieBackend,
    GenieApplicationService,
    GenieMode,
    GenieRequest,
    GenieStatus,
    LakebaseSqlBackend,
    LakebaseSqlExecutor,
    SqlExecutionResult,
    SqlStatement,
)
from fraud_graph_arena.genie_emulator import LocalGenieEmulator
from fraud_graph_arena.observability import ObservabilityRecorder


class ExplodingBackend:
    name = "SHOULD_NOT_BE_CALLED"

    def execute(self, request: GenieRequest, command: str, operation_id: str):  # type: ignore[no-untyped-def]
        raise AssertionError("the local fast path should have handled this command")


class RecordingExecutor:
    def __init__(self) -> None:
        self.statements: list[SqlStatement] = []

    def execute(self, statement: SqlStatement) -> SqlExecutionResult:
        self.statements.append(statement)
        return SqlExecutionResult(
            columns=("case_id", "record_count"),
            rows=({"case_id": "FGA_CASE_01", "record_count": 2},),
            duration_ms=1.5,
            execution_id="local-fake-execution",
        )


class Provider:
    def __init__(self, response: dict[str, Any]) -> None:
        self.response = response
        self.calls: list[tuple[str, str]] = []

    def ask(self, command: str, *, request_id: str) -> dict[str, Any]:
        self.calls.append((command, request_id))
        return self.response


def test_local_first_never_calls_live_genie_for_a_safe_command() -> None:
    provider = ExplodingBackend()
    response = GenieApplicationService(live_genie_backend=provider).execute(
        GenieRequest("How many records are there?", request_id="local-first-1")
    )

    assert response.status == GenieStatus.COMPLETED
    assert response.provenance["genie_called"] is False
    assert response.operations[0].backend == "LOCAL_EMULATOR"


def test_four_player_modes_are_explicit_and_local_modes_keep_their_cumulative_route() -> None:
    expected = {
        GenieMode.NORMAL: "LOCAL_FAST_PATH",
        GenieMode.GRAPHFRAMES: "GRAPHFRAMES_LOCAL_FAST_PATH",
        GenieMode.ZINGG: "ZINGG_LOCAL_FAST_PATH",
    }
    for mode, route in expected.items():
        response = GenieApplicationService().execute(
            GenieRequest("List all relationships", mode=mode, request_id=f"mode-{mode.lower()}")
        )
        assert response.status == GenieStatus.COMPLETED
        assert response.operations[0].route == route
        assert response.operations[0].backend == "LOCAL_EMULATOR"
        assert response.operations[0].provenance["query_mode"] == mode


def test_genie_mode_does_not_silently_use_the_local_emulator_when_remote_is_missing() -> None:
    response = GenieApplicationService().execute(
        GenieRequest("How many records are there?", mode=GenieMode.GENIE, request_id="mode-genie-missing")
    )

    assert response.status == GenieStatus.UNAVAILABLE
    assert response.operations[0].backend == "NONE"
    assert response.operations[0].error_code == "GENIE_BACKEND_NOT_CONFIGURED"


def test_genie_mode_uses_the_remote_provider_even_for_a_local_safe_question() -> None:
    provider = Provider({
        "status": "SUCCEEDED",
        "columns": ["case_id", "record_count"],
        "rows": [{"case_id": "FGA_CASE_01", "record_count": 2}],
        "intent": {"operation": "COUNT", "subject": "RECORDS", "case_id": "FGA_CASE_01"},
    })
    response = GenieApplicationService(live_genie_backend=ExternalGenieBackend(provider)).execute(
        GenieRequest("How many records are there?", mode=GenieMode.GENIE, request_id="mode-genie-remote")
    )

    assert response.status == GenieStatus.COMPLETED
    assert response.operations[0].backend == "EXTERNAL_GENIE"
    assert provider.calls == [("How many records are there", "mode-genie-remote")]


def test_legacy_emulator_entry_point_uses_the_same_sql_and_row_shape() -> None:
    question = "List relationships for case_id ACADEMY_T02"
    direct = LocalGenieEmulator().ask(question)
    service = GenieApplicationService().execute(GenieRequest(question, request_id="legacy-contract-1"))
    operation = service.operations[0]

    assert direct.sql == operation.sql.sql
    assert direct.referenced_tables == operation.referenced_tables
    assert direct.columns == operation.columns
    assert direct.rows == operation.rows


def test_multi_operation_preserves_order_and_uses_one_normalized_contract() -> None:
    response = GenieApplicationService().execute(
        GenieRequest(
            "How many records are there?; List all relationships.",
            request_id="multi-operation-1",
        )
    )

    assert response.status == GenieStatus.COMPLETED
    assert len(response.operations) == 2
    assert [operation.intent.subject for operation in response.operations if operation.intent] == ["RECORDS", "RELATIONSHIPS"]
    assert response.provenance["operation_count"] == 2
    assert response.provenance["genie_call_count"] == 0


def test_unsupported_command_is_controlled_when_live_genie_is_not_configured() -> None:
    response = GenieApplicationService().execute(
        GenieRequest("Explain why this graph proves fraud", request_id="fallback-1")
    )

    assert response.status == GenieStatus.UNAVAILABLE
    assert response.operations[0].sql is None
    assert response.operations[0].error_code == "GENIE_BACKEND_NOT_CONFIGURED"


def test_external_provider_intent_is_normalized_and_provider_sql_is_not_trusted() -> None:
    provider = Provider(
        {
            "status": "SUCCEEDED",
            "provider_request_id": "remote-123",
            "sql": "SELECT secret_physical_table",
            "intent": {"operation": "COUNT", "subject": "RECORDS", "case_id": "FGA_CASE_01"},
            "columns": ["case_id", "record_count"],
            "rows": [{"case_id": "FGA_CASE_01", "record_count": 2}],
        }
    )
    response = GenieApplicationService(live_genie_backend=ExternalGenieBackend(provider)).execute(
        GenieRequest("Explain the record count in the unusual report", request_id="provider-1")
    )

    assert response.status == GenieStatus.COMPLETED
    operation = response.operations[0]
    assert provider.calls == [("Explain the record count in the unusual report", "provider-1")]
    assert operation.sql is not None
    assert "secret_physical_table" not in operation.sql.sql
    assert operation.sql.parameters == {"case_id": "FGA_CASE_01"}
    assert operation.provenance["provider_sql_available"] is True
    assert operation.provenance["canonical_sql_exposed"] is True


def test_external_provider_cannot_escape_the_round_scope() -> None:
    provider = Provider(
        {
            "status": "SUCCEEDED",
            "intent": {"operation": "COUNT", "subject": "RECORDS", "case_id": "OTHER_CASE"},
        }
    )
    response = GenieApplicationService(live_genie_backend=ExternalGenieBackend(provider)).execute(
        GenieRequest(
            "Explain the record count in the unusual report",
            case_id="FGA_CASE_01",
            request_id="provider-scope-1",
        )
    )

    assert response.status == GenieStatus.REFUSED
    assert response.operations[0].error_code == "CASE_SCOPE_MISMATCH"
    assert response.operations[0].sql is None


def test_external_provider_protected_result_is_rejected_even_when_it_claims_to_be_safe() -> None:
    provider = Provider(
        {
            "status": "SUCCEEDED",
            "columns": ["case_id", "entity_id"],
            "rows": [{"case_id": "FGA_CASE_01", "entity_id": "TRUTH-1"}],
            "safety": {"truth_tables_queried": False, "player_safe_only": True},
        }
    )
    response = GenieApplicationService(live_genie_backend=ExternalGenieBackend(provider)).execute(
        GenieRequest("Which records are connected?", case_id="FGA_CASE_01", mode=GenieMode.GENIE, request_id="provider-guard-1")
    )

    assert response.status == GenieStatus.REFUSED
    operation = response.operations[0]
    assert operation.error_code == "GENIE_PROVIDER_PROTECTED_RESPONSE"
    assert operation.rows == ()
    assert operation.sql is None


def test_external_provider_protected_empty_column_is_rejected() -> None:
    provider = Provider(
        {
            "status": "SUCCEEDED",
            "columns": ["entity_id"],
            "rows": [],
        }
    )
    response = GenieApplicationService(live_genie_backend=ExternalGenieBackend(provider)).execute(
        GenieRequest("Which records are connected?", mode=GenieMode.GENIE, request_id="provider-guard-1b")
    )

    assert response.status == GenieStatus.REFUSED
    assert response.operations[0].error_code == "GENIE_PROVIDER_PROTECTED_RESPONSE"
    assert response.operations[0].columns == ()


def test_external_provider_result_without_case_scope_is_rejected() -> None:
    provider = Provider(
        {
            "status": "SUCCEEDED",
            "columns": ["relationship_count"],
            "rows": [{"relationship_count": 4}],
        }
    )
    response = GenieApplicationService(live_genie_backend=ExternalGenieBackend(provider)).execute(
        GenieRequest("Which records have the largest number of relationships?", case_id="FGA_CASE_01", request_id="provider-guard-2")
    )

    assert response.status == GenieStatus.REFUSED
    assert response.operations[0].error_code == "CASE_SCOPE_MISMATCH"


def test_external_provider_failed_status_is_normalized_to_unavailable() -> None:
    provider = Provider({"status": "FAILED", "explanation": "warehouse timeout"})
    response = GenieApplicationService(live_genie_backend=ExternalGenieBackend(provider)).execute(
        GenieRequest("Which records have the largest number of relationships?", request_id="provider-failed-1")
    )

    assert response.status == GenieStatus.UNAVAILABLE
    assert response.operations[0].status == GenieStatus.UNAVAILABLE


def test_lakebase_backend_receives_the_canonical_statement() -> None:
    lakebase = RecordingExecutor()
    lakebase_response = GenieApplicationService(lakebase_backend=LakebaseSqlBackend(lakebase)).execute(
        GenieRequest("How many records for case_id FGA_CASE_01?", target=ExecutionTarget.LAKEBASE, request_id="sql-lakebase-1")
    )

    assert lakebase_response.status == GenieStatus.COMPLETED
    assert lakebase.statements[0].parameters == {"case_id": "FGA_CASE_01"}


def test_sql_backend_is_optional_and_reports_unconfigured_target_without_remote_access() -> None:
    response = GenieApplicationService().execute(
        GenieRequest("How many records are there?", target=ExecutionTarget.DATABRICKS_SQL, request_id="sql-optional-1")
    )

    assert response.status == GenieStatus.UNAVAILABLE
    assert response.operations[0].error_code == "SQL_BACKEND_NOT_CONFIGURED"
    assert response.operations[0].sql is None


class FakeCursor:
    description = (SimpleNamespace(name="case_id"), SimpleNamespace(name="record_count"))

    def __init__(self) -> None:
        self.executed: tuple[str, dict[str, Any]] | None = None

    def __enter__(self) -> "FakeCursor":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def execute(self, sql: str, parameters: dict[str, Any]) -> None:
        self.executed = (sql, parameters)

    def fetchall(self) -> list[tuple[str, int]]:
        return [("FGA_CASE_01", 2)]


class FakeConnection:
    def __init__(self) -> None:
        self.cursor_instance = FakeCursor()

    def cursor(self) -> FakeCursor:
        return self.cursor_instance


def test_lakebase_driver_binding_happens_at_the_driver_boundary() -> None:
    connection = FakeConnection()
    result = LakebaseSqlExecutor(connection).execute(
        SqlStatement(
            dialect="CANONICAL_SQL",
            sql="SELECT * FROM genie_records WHERE case_id = :case_id",
            parameters={"case_id": "FGA_CASE_01"},
        )
    )

    assert result.rows == ({"case_id": "FGA_CASE_01", "record_count": 2},)
    assert connection.cursor_instance.executed == (
        "SELECT * FROM genie_records WHERE case_id = %(case_id)s",
        {"case_id": "FGA_CASE_01"},
    )


def test_observability_has_correlation_sql_and_response_statistics_without_secrets() -> None:
    settings = Settings(environment="test", round_repository="memory", frontend_dist="missing")
    recorder = ObservabilityRecorder(settings.instrumentation_config)
    service = GenieApplicationService()
    with recorder.request_context("trace-genie-1", "trace-genie-1"):
        response = service.execute(GenieRequest("How many records for case_id FGA_CASE_01?", request_id="trace-genie-1"))

    assert response.status == GenieStatus.COMPLETED
    events = recorder.snapshot()["events"]
    event_ids = {event["event_id"] for event in events}
    assert {"genie.request.received", "genie.route.decided", "genie.sql.generated", "genie.response.completed"} <= event_ids
    sql_events = [event for event in events if event["event_id"] == "genie.sql.generated"]
    assert sql_events and sql_events[0]["parameter_names"] == ["case_id"]
    assert "FGA_CASE_01" not in str(events)


def test_max_operations_is_a_local_guardrail() -> None:
    response = GenieApplicationService().execute(
        GenieRequest(
            "How many records are there?; How many relationships are there?; Which cases are available?",
            max_operations=2,
            request_id="max-operations-1",
        )
    )

    assert response.status == GenieStatus.NOT_UNDERSTOOD
    assert response.operations == ()


def test_sql_like_boolean_tautology_is_refused_without_live_genie() -> None:
    response = GenieApplicationService().execute(
        GenieRequest("How many records and 1=1?", request_id="unsafe-tautology-1")
    )

    assert response.status == GenieStatus.UNSAFE
    assert response.provenance["genie_called"] is False
    assert response.operations[0].error_code == "UNSAFE_COMMAND_INPUT"
