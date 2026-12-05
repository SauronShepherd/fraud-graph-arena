from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
import json
import re
from time import perf_counter
from typing import Any, Mapping, Protocol, runtime_checkable

from fraud_graph_arena.genie_emulator import (
    FAST_PATH_RULE_VERSION,
    LOCAL_FAST_PATH,
    REFUSED_PROTECTED_DATA,
    GenieIntent,
    LocalGenieEmulator,
)
from fraud_graph_arena.observability import current_recorder

from .contract import (
    BackendResult,
    ExecutionTarget,
    GenieRequest,
    GenieStatus,
    QueryStats,
    SqlExecutionResult,
    SqlStatement,
)
from .sql import render_sql


class GenieBackend(Protocol):
    name: str

    def execute(self, request: GenieRequest, command: str, operation_id: str) -> BackendResult:
        ...


@runtime_checkable
class SqlExecutor(Protocol):
    def execute(self, statement: SqlStatement) -> SqlExecutionResult:
        ...


@runtime_checkable
class GenieProviderClient(Protocol):
    def ask(self, command: str, *, request_id: str) -> Mapping[str, Any]:
        ...


class BackendUnavailableError(RuntimeError):
    """Raised when an optional provider adapter is unavailable."""


def _command_digest(command: str) -> str:
    return sha256(command.encode("utf-8")).hexdigest()[:20]


def _command_preview(command: str, *, limit: int = 240) -> str:
    preview = re.sub(r"\s+", " ", command).strip()
    preview = re.sub(r"[\w.+-]+@[\w.-]+", "<redacted-email>", preview)
    preview = re.sub(r"(?i)\b(?:bearer|token|secret|password|credential)\s*[:=]?\s*\S+", "<redacted-secret>", preview)
    return preview[:limit] + ("…" if len(preview) > limit else "")


def _redact_sql(sql: str, *, limit: int = 2000) -> str:
    redacted = re.sub(r"'(?:''|[^'])*'", "'<redacted-literal>'", sql)
    redacted = re.sub(r'"(?:""|[^"])*"', '"<redacted-identifier>"', redacted)
    return redacted[:limit] + ("…" if len(redacted) > limit else "")


_CANONICAL_PARAMETER = re.compile(r"(?<!:):([A-Za-z_][A-Za-z0-9_]*)")
_SAFE_PARAMETER_VALUE = re.compile(r"^[A-Z0-9][A-Z0-9_.-]*$", re.IGNORECASE)


def _bind_lakebase_sql(statement: SqlStatement) -> tuple[str, dict[str, Any]]:
    parameters = dict(statement.parameters)

    def replace(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in parameters:
            raise ValueError(f"missing SQL parameter: {name}")
        return f"%({name})s"

    return _CANONICAL_PARAMETER.sub(replace, statement.sql), parameters


def _sql_literal(value: Any) -> str:
    if not isinstance(value, str) or not _SAFE_PARAMETER_VALUE.fullmatch(value):
        raise ValueError("canonical SQL parameter is not a closed identifier")
    return "'" + value.replace("'", "''") + "'"


def _bind_databricks_sql(statement: SqlStatement) -> str:
    parameters = dict(statement.parameters)

    def replace(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in parameters:
            raise ValueError(f"missing SQL parameter: {name}")
        return _sql_literal(parameters[name])

    return _CANONICAL_PARAMETER.sub(replace, statement.sql)


def _stats(rows: tuple[dict[str, Any], ...], columns: tuple[str, ...], duration_ms: float) -> QueryStats:
    encoded = json.dumps(rows, ensure_ascii=False, default=str, separators=(",", ":")).encode("utf-8")
    return QueryStats(
        duration_ms=max(0.0, round(duration_ms, 3)),
        row_count=len(rows),
        column_count=len(columns),
        response_bytes=len(encoded),
        null_counts={column: sum(1 for row in rows if row.get(column) is None) for column in columns},
    )


def _emit(identifier: str, fields: dict[str, Any], *, status: str = "ok", result: Any = None) -> None:
    recorder = current_recorder()
    if recorder is not None:
        recorder.record_event(identifier, fields, status=status, result=result)


def _scoped_intent(intent: GenieIntent | None, request: GenieRequest) -> tuple[GenieIntent | None, str | None]:
    if intent is None:
        return None, None
    if request.case_id and intent.case_id and intent.case_id != request.case_id:
        return None, "case_scope_mismatch"
    if request.case_version and intent.case_version and intent.case_version != request.case_version:
        return None, "case_version_scope_mismatch"
    return replace(
        intent,
        case_id=intent.case_id or request.case_id,
        case_version=intent.case_version or request.case_version,
    ), None


class LocalGenieBackend:
    name = "LOCAL_EMULATOR"

    def __init__(self, emulator: LocalGenieEmulator | None = None) -> None:
        self.emulator = emulator or LocalGenieEmulator()

    def execute(self, request: GenieRequest, command: str, operation_id: str) -> BackendResult:
        started = perf_counter()
        decision = self.emulator.classify(command)
        intent, scope_error = _scoped_intent(decision.intent, request)
        if scope_error:
            return BackendResult(
                status=GenieStatus.REFUSED,
                route=REFUSED_PROTECTED_DATA,
                backend=self.name,
                explanation="La orden solicita un caso fuera del ámbito de la partida.",
                safety={"truth_tables_queried": False, "player_safe_only": True},
                provenance={"reason": scope_error},
                error_code="CASE_SCOPE_MISMATCH",
                stats=QueryStats(duration_ms=(perf_counter() - started) * 1000),
            )
        if decision.route == REFUSED_PROTECTED_DATA:
            return BackendResult(
                status=GenieStatus.REFUSED,
                route=decision.route,
                backend=self.name,
                explanation="La superficie Genie no expone verdad protegida ni claves de respuesta.",
                safety={"truth_tables_queried": False, "player_safe_only": True},
                provenance={"reason": decision.reason},
                error_code="PROTECTED_DATA_REQUEST",
                stats=QueryStats(duration_ms=(perf_counter() - started) * 1000),
            )
        if decision.reason == "sql_like_or_quoted_input":
            return BackendResult(
                status=GenieStatus.UNSAFE,
                route="REFUSED_UNSAFE_INPUT",
                backend=self.name,
                explanation="No ejecuto ni reenvío SQL introducido en una orden de jugador.",
                safety={"truth_tables_queried": False, "player_safe_only": True},
                provenance={"reason": decision.reason},
                error_code="UNSAFE_COMMAND_INPUT",
                stats=QueryStats(duration_ms=(perf_counter() - started) * 1000),
            )
        if decision.route != LOCAL_FAST_PATH or intent is None:
            return BackendResult(
                status=GenieStatus.NOT_UNDERSTOOD,
                route=decision.route,
                backend=self.name,
                explanation="No he podido interpretar esa orden con seguridad. Intenta expresarla de una forma más sencilla.",
                safety={"truth_tables_queried": False, "player_safe_only": True},
                provenance={"reason": decision.reason},
                error_code="LOCAL_INTENT_NOT_SUPPORTED",
                stats=QueryStats(duration_ms=(perf_counter() - started) * 1000),
            )
        response = self.emulator.ask(command, case_id=intent.case_id, case_version=intent.case_version)
        rows = tuple(dict(row) for row in response.rows)
        columns = tuple(response.columns)
        statement = render_sql(intent, dialect=ExecutionTarget.LOCAL)
        _emit(
            "genie.sql.generated",
            {
                "operation_id": operation_id,
                "backend": self.name,
                "dialect": statement.dialect,
                "sql": _redact_sql(statement.sql),
                "sql_fingerprint": statement.fingerprint,
                "parameter_names": list(statement.parameters),
                "sql_source": statement.source,
            },
        )
        return BackendResult(
            status=GenieStatus.COMPLETED,
            route=LOCAL_FAST_PATH,
            backend=self.name,
            explanation="Consulta resuelta por el fast path local determinista.",
            intent=intent,
            sql=statement,
            columns=columns,
            rows=rows,
            referenced_tables=statement.referenced_tables,
            safety=response.safety,
            provenance={"rule_version": intent.rule_version, "operation_id": operation_id},
            stats=_stats(rows, columns, (perf_counter() - started) * 1000),
        )


class SqlBackend:
    def __init__(
        self,
        *,
        dialect: ExecutionTarget,
        executor: SqlExecutor,
        emulator: LocalGenieEmulator | None = None,
        catalog: str = "sda_dev",
        schema: str = "sandbox",
        name: str | None = None,
    ) -> None:
        self.dialect = dialect
        self.executor = executor
        self.emulator = emulator or LocalGenieEmulator()
        self.catalog = catalog
        self.schema = schema
        self.name = name or f"{dialect}_SQL"

    def execute(self, request: GenieRequest, command: str, operation_id: str) -> BackendResult:
        started = perf_counter()
        decision = self.emulator.classify(command)
        intent, scope_error = _scoped_intent(decision.intent, request)
        if scope_error:
            return BackendResult(status=GenieStatus.REFUSED, route=REFUSED_PROTECTED_DATA, backend=self.name, error_code="CASE_SCOPE_MISMATCH")
        if decision.route == REFUSED_PROTECTED_DATA:
            return BackendResult(status=GenieStatus.REFUSED, route=decision.route, backend=self.name, error_code="PROTECTED_DATA_REQUEST")
        if decision.reason == "sql_like_or_quoted_input":
            return BackendResult(status=GenieStatus.UNSAFE, route="REFUSED_UNSAFE_INPUT", backend=self.name, error_code="UNSAFE_COMMAND_INPUT")
        if decision.route != LOCAL_FAST_PATH or intent is None:
            return BackendResult(
                status=GenieStatus.NOT_UNDERSTOOD,
                route=decision.route,
                backend=self.name,
                explanation="La orden no pertenece al subconjunto SQL seguro y no se ha enviado a un proveedor remoto.",
                error_code="SQL_PLAN_NOT_AVAILABLE",
            )
        statement = render_sql(intent, dialect=self.dialect, catalog=self.catalog, schema=self.schema)
        _emit("genie.sql.generated", {"operation_id": operation_id, "dialect": statement.dialect, "sql": _redact_sql(statement.sql), "sql_fingerprint": statement.fingerprint, "parameter_names": list(statement.parameters), "sql_source": statement.source})
        _emit("genie.sql.submitted", {"operation_id": operation_id, "backend": self.name, "dialect": statement.dialect, "sql": _redact_sql(statement.sql), "sql_fingerprint": statement.fingerprint, "parameter_names": list(statement.parameters)})
        try:
            execution = self.executor.execute(statement)
        except BackendUnavailableError as error:
            _emit("genie.sql.response.received", {"operation_id": operation_id, "backend": self.name}, status="unavailable")
            return BackendResult(status=GenieStatus.UNAVAILABLE, route=f"{self.dialect}_FAST_PATH", backend=self.name, explanation="El motor SQL solicitado no está disponible en este entorno.", intent=intent, sql=statement, referenced_tables=statement.referenced_tables, error_code="SQL_BACKEND_UNAVAILABLE", provenance={"detail": type(error).__name__}, stats=QueryStats(duration_ms=(perf_counter() - started) * 1000))
        except Exception as error:
            _emit("genie.sql.response.received", {"operation_id": operation_id, "backend": self.name}, status="error")
            return BackendResult(status=GenieStatus.ERROR, route=f"{self.dialect}_FAST_PATH", backend=self.name, explanation="El motor SQL no pudo completar la consulta.", intent=intent, sql=statement, referenced_tables=statement.referenced_tables, error_code="SQL_EXECUTION_FAILED", provenance={"error_type": type(error).__name__}, stats=QueryStats(duration_ms=(perf_counter() - started) * 1000))
        _emit("genie.sql.response.received", {"operation_id": operation_id, "backend": self.name, "dialect": statement.dialect, "sql_fingerprint": statement.fingerprint, "row_count": len(execution.rows), "column_count": len(execution.columns), "execution_id": execution.execution_id, "truncated": execution.truncated, "duration_ms": execution.stats.duration_ms, "response_bytes": execution.stats.response_bytes}, result=execution.stats)
        return BackendResult(status=GenieStatus.COMPLETED, route=f"{self.dialect}_FAST_PATH", backend=self.name, explanation="Consulta resuelta mediante el plan SQL seguro.", intent=intent, sql=statement, columns=execution.columns, rows=execution.rows, referenced_tables=statement.referenced_tables, safety={"truth_tables_queried": False, "player_safe_only": True, "read_only": True}, provenance={"rule_version": intent.rule_version, "operation_id": operation_id, "execution_id": execution.execution_id}, stats=execution.stats)


class LakebaseSqlBackend(SqlBackend):
    def __init__(self, executor: SqlExecutor, **kwargs: Any) -> None:
        super().__init__(dialect=ExecutionTarget.LAKEBASE, executor=executor, name="LAKEBASE_SQL", **kwargs)


class DatabricksSqlBackend(SqlBackend):
    def __init__(self, executor: SqlExecutor, **kwargs: Any) -> None:
        super().__init__(dialect=ExecutionTarget.DATABRICKS_SQL, executor=executor, name="DATABRICKS_SQL", **kwargs)


def _provider_intent(raw: Mapping[str, Any]) -> GenieIntent | None:
    value = raw.get("intent")
    if not isinstance(value, Mapping):
        return None
    try:
        return GenieIntent(operation=str(value["operation"]), subject=str(value["subject"]), case_id=str(value["case_id"]).upper() if value.get("case_id") is not None else None, case_version=str(value["case_version"]) if value.get("case_version") is not None else None, rule_version=str(value.get("rule_version", FAST_PATH_RULE_VERSION)))
    except (KeyError, TypeError, ValueError):
        return None


class ExternalGenieBackend:
    name = "EXTERNAL_GENIE"

    def __init__(self, client: GenieProviderClient) -> None:
        self.client = client

    def execute(self, request: GenieRequest, command: str, operation_id: str) -> BackendResult:
        started = perf_counter()
        _emit("genie.request.sent", {"operation_id": operation_id, "backend": self.name, "command_sha256": _command_digest(command), "command_length": len(command), "command_preview": _command_preview(command)})
        try:
            raw = self.client.ask(command, request_id=request.request_id)
        except BackendUnavailableError as error:
            _emit("genie.response.received", {"operation_id": operation_id, "backend": self.name}, status="unavailable")
            return BackendResult(status=GenieStatus.UNAVAILABLE, route="LIVE_GENIE_REQUIRED", backend=self.name, explanation="Genie real no está disponible en este entorno.", error_code="GENIE_BACKEND_UNAVAILABLE", provenance={"detail": type(error).__name__}, stats=QueryStats(duration_ms=(perf_counter() - started) * 1000))
        except Exception as error:
            _emit("genie.response.received", {"operation_id": operation_id, "backend": self.name}, status="error")
            return BackendResult(status=GenieStatus.ERROR, route="LIVE_GENIE_REQUIRED", backend=self.name, explanation="El proveedor Genie no pudo completar la consulta.", error_code="GENIE_PROVIDER_FAILED", provenance={"error_type": type(error).__name__}, stats=QueryStats(duration_ms=(perf_counter() - started) * 1000))
        columns = tuple(str(column) for column in raw.get("columns", ()))
        rows = tuple(dict(row) for row in raw.get("rows", ()))
        provider_sql_value = raw.get("sql")
        provider_intent, scope_error = _scoped_intent(_provider_intent(raw), request)
        if scope_error:
            _emit("genie.response.received", {"operation_id": operation_id, "backend": self.name, "status": "refused", "scope_error": scope_error}, status="refused")
            return BackendResult(
                status=GenieStatus.REFUSED,
                route="REFUSED_PROTECTED_DATA",
                backend=self.name,
                explanation="La respuesta de Genie queda fuera del ámbito de la partida.",
                error_code="CASE_SCOPE_MISMATCH",
                provenance={"provider": "external_genie", "scope_error": scope_error},
                stats=QueryStats(duration_ms=(perf_counter() - started) * 1000),
            )
        sql = None
        if provider_intent is not None:
            try:
                sql = render_sql(provider_intent, dialect=ExecutionTarget.GENIE)
            except ValueError:
                sql = None
        if sql is not None:
            _emit("genie.sql.generated", {"operation_id": operation_id, "backend": self.name, "dialect": sql.dialect, "sql": _redact_sql(sql.sql), "sql_fingerprint": sql.fingerprint, "parameter_names": list(sql.parameters), "sql_source": sql.source})
        provider_sql_available = isinstance(provider_sql_value, str) and bool(provider_sql_value.strip())
        provider_sql_fingerprint = sha256(provider_sql_value.encode("utf-8")).hexdigest()[:20] if provider_sql_available else None
        raw_status = str(raw.get("status", GenieStatus.COMPLETED)).upper()
        status = str(GenieStatus.COMPLETED) if raw_status in {"SUCCEEDED", "SUCCESS", "COMPLETED"} else raw_status
        stats = QueryStats(duration_ms=float(raw.get("duration_ms", (perf_counter() - started) * 1000)), row_count=len(rows), column_count=len(columns), response_bytes=len(json.dumps(rows, default=str, separators=(",", ":")).encode("utf-8")), truncated=bool(raw.get("truncated", False)))
        _emit("genie.response.received", {"operation_id": operation_id, "backend": self.name, "provider_request_id": raw.get("provider_request_id"), "status": status, "row_count": len(rows), "column_count": len(columns), "duration_ms": stats.duration_ms, "response_bytes": stats.response_bytes, "sql_fingerprint": sql.fingerprint if sql else None, "provider_sql_fingerprint": provider_sql_fingerprint, "canonical_sql_exposed": sql is not None}, status="ok" if status == GenieStatus.COMPLETED else status.lower())
        return BackendResult(status=status, route="LIVE_GENIE_REQUIRED", backend=self.name, explanation=str(raw.get("explanation")) if raw.get("explanation") is not None else None, intent=provider_intent, sql=sql, columns=columns, rows=rows, referenced_tables=sql.referenced_tables if sql else (), safety=dict(raw.get("safety", {"truth_tables_queried": False, "player_safe_only": True})), provenance={"provider": "external_genie", "operation_id": operation_id, "provider_sql_available": provider_sql_available, "canonical_sql_exposed": sql is not None}, stats=stats, provider_request_id=str(raw.get("provider_request_id")) if raw.get("provider_request_id") else None)


class DatabricksGenieBackend(ExternalGenieBackend):
    name = "DATABRICKS_GENIE"


class LakebaseSqlExecutor:
    def __init__(self, connection: Any) -> None:
        self.connection = connection

    def execute(self, statement: SqlStatement) -> SqlExecutionResult:
        if not statement.read_only or not statement.sql.lstrip().upper().startswith(("SELECT", "WITH")):
            raise ValueError("only read-only SELECT statements are accepted")
        started = perf_counter()
        with self.connection.cursor() as cursor:
            bound_sql, parameters = _bind_lakebase_sql(statement)
            cursor.execute(bound_sql, parameters)
            rows_raw = cursor.fetchall()
            description = cursor.description or ()
            columns = tuple(str(item.name if hasattr(item, "name") else item[0]) for item in description)
        rows = tuple({column: value for column, value in zip(columns, row, strict=False)} for row in rows_raw)
        return SqlExecutionResult(columns=columns, rows=rows, duration_ms=(perf_counter() - started) * 1000)


class DatabricksWarehouseExecutor:
    def __init__(self, warehouse: Any) -> None:
        self.warehouse = warehouse

    def execute(self, statement: SqlStatement) -> SqlExecutionResult:
        started = perf_counter()
        raw = self.warehouse.execute(_bind_databricks_sql(statement))
        result = raw.get("result", {}) if isinstance(raw, Mapping) else {}
        data = result.get("data_array", []) if isinstance(result, Mapping) else []
        schema = result.get("schema", {}) if isinstance(result, Mapping) else {}
        schema_columns = schema.get("columns", []) if isinstance(schema, Mapping) else []
        columns = tuple(str(item.get("name", item)) if isinstance(item, Mapping) else str(item) for item in schema_columns)
        if not columns and data:
            columns = tuple(f"column_{index + 1}" for index in range(len(data[0])))
        rows = tuple({column: value for column, value in zip(columns, row, strict=False)} for row in data)
        return SqlExecutionResult(columns=columns, rows=rows, duration_ms=(perf_counter() - started) * 1000, execution_id=str(raw.get("statement_id")) if isinstance(raw, Mapping) and raw.get("statement_id") else None)
