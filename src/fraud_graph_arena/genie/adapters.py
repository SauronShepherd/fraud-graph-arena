from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
import json
import re
from time import perf_counter
from typing import Any, Mapping, Protocol, runtime_checkable

from fraud_graph_arena.case_data.projection_contract import PLAYER_RESPONSE_PROTECTED_TOKENS, truth_leak_paths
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
    GenieMode,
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
_SAFE_PROVIDER_COLUMN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,127}$")
_MAX_PROVIDER_ROWS = 100
_MAX_PROVIDER_COLUMNS = 32
_MAX_PROVIDER_STRING_LENGTH = 2048
_MAX_PROVIDER_RESPONSE_BYTES = 256_000
_MAX_PROVIDER_EXPLANATION_LENGTH = 2_000
_PROTECTED_EXPLANATION = re.compile(r"\b(?:the\s+)?(?:culprit|guilty|answer\s+key|ending[_ ]code|correct\s+suspect|culpability|mastermind)\b", re.I)
_ALLOWED_PROVIDER_SQL_TABLES = frozenset({
    "fga_genie_lakebase.fga_genie.fraud_case_records",
    "fga_genie_lakebase.fga_genie.fraud_relationships",
    "fga_genie_lakebase.fga_genie.fraud_record_attributes",
})
_SQL_IDENTIFIER = r"(?:`[^`]+`|\"[^\"]+\"|[A-Za-z_][A-Za-z0-9_$]*)"
_PROVIDER_SQL_TABLE = re.compile(rf"\b(?:FROM|JOIN)\s+({_SQL_IDENTIFIER}(?:\s*\.\s*{_SQL_IDENTIFIER})+)", re.I)
_PROVIDER_SQL_CTE = re.compile(r"(?:\bWITH\s+|,\s*)([A-Za-z_][\w]*)\s+AS\s*\(", re.I)
_PROVIDER_SQL_FORBIDDEN = re.compile(r"\b(?:INSERT|UPDATE|DELETE|MERGE|DROP|ALTER|CREATE|TRUNCATE|COPY|CALL|EXECUTE|GRANT|REVOKE)\b", re.I)
_SQL_COMMENT = re.compile(r"--[^\r\n]*|/\*.*?\*/", re.S)
_SQL_STRING = re.compile(r"'(?:''|[^'])*'")


def _strip_sql_comments(value: str) -> str:
    return _SQL_COMMENT.sub(" ", value)


def _strip_sql_comments_and_literals(value: str) -> str:
    return _SQL_STRING.sub(" ", _strip_sql_comments(value))


def _normalize_sql_identifier(value: str) -> str:
    return ".".join(part.strip().strip("`").strip('"').lower() for part in value.split("."))


def _configured_provider_tables(allowed_tables: frozenset[str]) -> frozenset[str]:
    configured = allowed_tables or _ALLOWED_PROVIDER_SQL_TABLES
    normalized: set[str] = set()
    for table in configured:
        value = _normalize_sql_identifier(table)
        parts = value.split(".")
        if len(parts) == 3 and parts[2] in {"fraud_case_records", "fraud_relationships", "fraud_record_attributes"}:
            normalized.add(value)
        elif len(parts) == 2 and parts[0] == "fga_genie" and parts[1].startswith("fraud_"):
            normalized.add(f"fga_genie_lakebase.{value}")
        elif len(parts) == 1 and parts[0] in {"fraud_case_records", "fraud_relationships", "fraud_record_attributes"}:
            normalized.add(f"fga_genie_lakebase.fga_genie.{parts[0]}")
    return frozenset(normalized)


def _required_scope_predicate(sql: str, column: str, expected: str) -> bool:
    matches = re.findall(rf"\b{column}\b\s*=\s*(['\"])((?:\\.|(?!\1).)*)\1", sql, re.I)
    return any(value.upper() == expected.upper() for _, value in matches) and all(value.upper() == expected.upper() for _, value in matches)


def _validate_provider_sql(value: Any, request: GenieRequest, allowed_tables: frozenset[str]) -> tuple[bool, str]:
    if value is None:
        return True, "not_provided"
    if not isinstance(value, str):
        return False, "not_text"
    sql = value.strip()
    if not sql:
        return True, "empty"
    without_trailing_semicolon = sql[:-1].rstrip() if sql.endswith(";") else sql
    comment_free = _strip_sql_comments(without_trailing_semicolon)
    lexical = _strip_sql_comments_and_literals(without_trailing_semicolon)
    if ";" in without_trailing_semicolon or _PROVIDER_SQL_FORBIDDEN.search(lexical):
        return False, "non_read_only_or_multiple_statements"
    if not re.match(r"^(?:SELECT|WITH)\b", lexical.lstrip(), re.I):
        return False, "not_select_or_with"
    if re.search(r"\(\s*(?:WITH\s+)?SELECT\b", lexical, re.I):
        return False, "unscoped_subquery"
    cte_names = {match.group(1).lower() for match in _PROVIDER_SQL_CTE.finditer(lexical)}
    tables = {_normalize_sql_identifier(match.group(1)) for match in _PROVIDER_SQL_TABLE.finditer(lexical) if _normalize_sql_identifier(match.group(1)) not in cte_names}
    configured = _configured_provider_tables(allowed_tables)
    # Provider SQL is never executed by this adapter; intent is rendered from
    # validated rows. Keep scalar SQL compatible with older providers while
    # still rejecting every referenced table outside the governed allowlist.
    if any(table not in configured for table in tables):
        return False, "table_outside_allowlist"
    if re.search(r"\bOR\b", lexical, re.I):
        return False, "non_conjunctive_scope_predicate"
    if request.case_id and not _required_scope_predicate(comment_free, "case_id", request.case_id):
        return False, "missing_case_predicate"
    if request.case_version and not _required_scope_predicate(comment_free, "case_version", request.case_version):
        return False, "missing_case_version_predicate"
    if not re.search(r"\bLIMIT\s+\d+\b", lexical, re.I) and not re.search(r"\b(?:COUNT|SUM|AVG|MIN|MAX)\s*\(", lexical, re.I):
        return False, "missing_result_limit"
    return True, "accepted"


class _ProviderResultGuardError(ValueError):
    def __init__(self, reason: str, *, protected: bool = False, scope: bool = False) -> None:
        super().__init__(reason)
        self.protected = protected
        self.scope = scope


def _guard_provider_result(
    raw: Mapping[str, Any],
    request: GenieRequest,
) -> tuple[tuple[str, ...], tuple[dict[str, Any], ...]]:
    """Normalize and validate a remote result before it reaches the player.

    A provider's ``safety`` flag is metadata, not an authorization decision.
    The application therefore validates shape, size, protected fields and the
    round scope locally on every response.
    """
    raw_columns = raw.get("columns", ())
    raw_rows = raw.get("rows", ())
    if raw_columns is None:
        raw_columns = ()
    if raw_rows is None:
        raw_rows = ()
    if not isinstance(raw_columns, (list, tuple)) or not isinstance(raw_rows, (list, tuple)):
        raise _ProviderResultGuardError("provider result has an invalid tabular shape")
    if len(raw_columns) > _MAX_PROVIDER_COLUMNS:
        raise _ProviderResultGuardError("provider result contains too many columns")
    if len(raw_rows) > _MAX_PROVIDER_ROWS:
        raise _ProviderResultGuardError("provider result contains too many rows")

    columns: list[str] = []
    for column in raw_columns:
        if not isinstance(column, str) or not _SAFE_PROVIDER_COLUMN.fullmatch(column):
            raise _ProviderResultGuardError("provider result contains an invalid column name")
        if column in columns:
            raise _ProviderResultGuardError("provider result contains duplicate columns")
        if truth_leak_paths({column: None}, "columns", protected_tokens=PLAYER_RESPONSE_PROTECTED_TOKENS):
            raise _ProviderResultGuardError("provider result contains a protected column name", protected=True)
        columns.append(column)

    rows: list[dict[str, Any]] = []
    for raw_row in raw_rows:
        if not isinstance(raw_row, Mapping):
            raise _ProviderResultGuardError("provider result contains a non-object row")
        row = dict(raw_row)
        if len(row) > _MAX_PROVIDER_COLUMNS:
            raise _ProviderResultGuardError("provider result row contains too many columns")
        if columns and set(row) - set(columns):
            raise _ProviderResultGuardError("provider result row disagrees with its column schema")
        if any(not isinstance(key, str) or not _SAFE_PROVIDER_COLUMN.fullmatch(key) for key in row):
            raise _ProviderResultGuardError("provider result contains an invalid row key")
        if truth_leak_paths(row, "rows", protected_tokens=PLAYER_RESPONSE_PROTECTED_TOKENS):
            raise _ProviderResultGuardError("provider result contains protected evaluator data", protected=True)
        for value in row.values():
            if isinstance(value, str) and len(value) > _MAX_PROVIDER_STRING_LENGTH:
                raise _ProviderResultGuardError("provider result contains an oversized text value")
        if request.case_id and str(row.get("case_id", "")).upper() != request.case_id:
            raise _ProviderResultGuardError("provider result escaped the case scope", scope=True)
        if request.case_version and str(row.get("case_version", "")) != request.case_version:
            raise _ProviderResultGuardError("provider result escaped the case version scope", scope=True)
        rows.append(row)

    if not columns and rows:
        columns = sorted({key for row in rows for key in row})
    encoded = json.dumps(rows, ensure_ascii=False, default=str, separators=(",", ":")).encode("utf-8")
    if len(encoded) > _MAX_PROVIDER_RESPONSE_BYTES:
        raise _ProviderResultGuardError("provider result exceeds the response size limit")
    return tuple(columns), tuple(rows)


def _guard_provider_explanation(raw: Mapping[str, Any]) -> str | None:
    value = raw.get("explanation")
    if value is None:
        return None
    if not isinstance(value, str):
        raise _ProviderResultGuardError("provider explanation is not text")
    explanation = value.strip()
    if len(explanation) > _MAX_PROVIDER_EXPLANATION_LENGTH:
        raise _ProviderResultGuardError("provider explanation is too long")
    if _PROTECTED_EXPLANATION.search(explanation):
        raise _ProviderResultGuardError("provider explanation contains protected truth", protected=True)
    if truth_leak_paths(
        {"explanation": explanation},
        "provider",
        protected_tokens=PLAYER_RESPONSE_PROTECTED_TOKENS,
    ):
        raise _ProviderResultGuardError("provider explanation contains protected data", protected=True)
    return explanation


def _safe_provider_summary(rows: tuple[dict[str, Any], ...], status: str) -> str:
    if status == str(GenieStatus.COMPLETED):
        return f"Consulta completada con {len(rows)} fila(s) segura(s)."
    if status == str(GenieStatus.UNAVAILABLE):
        return "Genie no está disponible o agotó el tiempo de respuesta."
    if status == str(GenieStatus.REFUSED):
        return "La respuesta fue rechazada por la frontera de seguridad."
    return "La consulta no pudo completarse."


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
        route = {
            GenieMode.NORMAL: LOCAL_FAST_PATH,
            GenieMode.GRAPHFRAMES: "GRAPHFRAMES_LOCAL_FAST_PATH",
            GenieMode.ZINGG: "ZINGG_LOCAL_FAST_PATH",
            GenieMode.GENIE: LOCAL_FAST_PATH,
        }[request.mode]
        return BackendResult(
            status=GenieStatus.COMPLETED,
            route=route,
            backend=self.name,
            explanation="Consulta resuelta por el fast path local determinista.",
            intent=intent,
            sql=statement,
            columns=columns,
            rows=rows,
            referenced_tables=statement.referenced_tables,
            safety=response.safety,
            provenance={"rule_version": intent.rule_version, "operation_id": operation_id, "query_mode": request.mode, "provider": self.name, "actual_engine_run": False, "execution_mode": "LOCAL_EMULATOR", "fallback_reason": "named_external_engine_not_configured"},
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
        return BackendResult(status=GenieStatus.COMPLETED, route=f"{self.dialect}_FAST_PATH", backend=self.name, explanation="Consulta resuelta mediante el plan SQL seguro.", intent=intent, sql=statement, columns=execution.columns, rows=execution.rows, referenced_tables=statement.referenced_tables, safety={"truth_tables_queried": False, "player_safe_only": True, "read_only": True}, provenance={"rule_version": intent.rule_version, "operation_id": operation_id, "execution_id": execution.execution_id, "provider": self.name, "actual_engine_run": True, "execution_mode": str(self.dialect), "fallback_reason": None}, stats=execution.stats)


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

    def __init__(self, client: GenieProviderClient, *, allowed_sql_tables: tuple[str, ...] = tuple(_ALLOWED_PROVIDER_SQL_TABLES)) -> None:
        self.client = client
        self.allowed_sql_tables = frozenset(allowed_sql_tables)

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
        if not isinstance(raw, Mapping):
            return BackendResult(
                status=GenieStatus.UNAVAILABLE,
                route="LIVE_GENIE_REQUIRED",
                backend=self.name,
                explanation="La respuesta de Genie no cumple el contrato seguro.",
                error_code="GENIE_PROVIDER_RESPONSE_INVALID",
                provenance={"provider": "external_genie", "safe_result_guard": "rejected"},
                stats=QueryStats(duration_ms=(perf_counter() - started) * 1000),
            )
        provider_sql_value = raw.get("sql")
        provider_sql_valid, provider_sql_reason = _validate_provider_sql(provider_sql_value, request, self.allowed_sql_tables)
        # The provider SQL is telemetry only: this backend renders canonical
        # SQL from the validated intent and never executes provider SQL. When
        # an intent is present, retain the safe canonical path even if the
        # provider returned an unusable SQL preview.
        if not provider_sql_valid and not isinstance(raw.get("intent"), Mapping):
            return BackendResult(
                status=GenieStatus.REFUSED,
                route=REFUSED_PROTECTED_DATA,
                backend=self.name,
                explanation="La consulta generada por Genie no cumple la política de lectura segura.",
                error_code="GENIE_PROVIDER_SQL_REJECTED",
                safety={"truth_tables_queried": False, "player_safe_only": True, "guarded": False},
                provenance={"provider": "external_genie", "safe_sql_guard": "rejected", "reason": provider_sql_reason},
                stats=QueryStats(duration_ms=(perf_counter() - started) * 1000),
            )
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
        try:
            columns, rows = _guard_provider_result(raw, request)
        except _ProviderResultGuardError as error:
            if error.protected:
                status = GenieStatus.REFUSED
                route = REFUSED_PROTECTED_DATA
                error_code = "GENIE_PROVIDER_PROTECTED_RESPONSE"
                explanation = "La respuesta de Genie contenía datos protegidos y fue descartada."
            elif error.scope:
                status = GenieStatus.REFUSED
                route = REFUSED_PROTECTED_DATA
                error_code = "CASE_SCOPE_MISMATCH"
                explanation = "La respuesta de Genie queda fuera del ámbito de la partida."
            else:
                status = GenieStatus.UNAVAILABLE
                route = "LIVE_GENIE_REQUIRED"
                error_code = "GENIE_PROVIDER_RESPONSE_INVALID"
                explanation = "La respuesta de Genie no cumple el contrato seguro."
            _emit("genie.response.received", {"operation_id": operation_id, "backend": self.name, "status": str(status), "guard_error": error_code}, status="refused" if status == GenieStatus.REFUSED else "unavailable")
            return BackendResult(
                status=status,
                route=route,
                backend=self.name,
                explanation=explanation,
                error_code=error_code,
                safety={"truth_tables_queried": False, "player_safe_only": True, "guarded": False},
                provenance={"provider": "external_genie", "safe_result_guard": "rejected"},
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
        if raw_status in {"SUCCEEDED", "SUCCESS", "COMPLETED"}:
            status = str(GenieStatus.COMPLETED)
        elif raw_status in {str(item) for item in GenieStatus}:
            status = raw_status
        elif raw_status in {"FAILED", "CANCELLED", "QUERY_RESULT_EXPIRED", "TIMEOUT", "UNAVAILABLE"}:
            status = str(GenieStatus.UNAVAILABLE)
        else:
            status = str(GenieStatus.ERROR)
        if status == str(GenieStatus.COMPLETED) and not rows and sql is None and provider_intent is None:
            status = str(GenieStatus.UNAVAILABLE)
            error_code = "GENIE_EMPTY_RESULT"
            explanation = "Genie remoto no devolvió una respuesta estructurada utilizable."
        else:
            error_code = None
        explanation = _safe_provider_summary(rows, status)
        stats = QueryStats(duration_ms=float(raw.get("duration_ms", (perf_counter() - started) * 1000)), row_count=len(rows), column_count=len(columns), response_bytes=len(json.dumps(rows, default=str, separators=(",", ":")).encode("utf-8")), truncated=bool(raw.get("truncated", False)))
        _emit("genie.response.received", {"operation_id": operation_id, "backend": self.name, "provider_request_id": raw.get("provider_request_id"), "status": status, "row_count": len(rows), "column_count": len(columns), "duration_ms": stats.duration_ms, "response_bytes": stats.response_bytes, "sql_fingerprint": sql.fingerprint if sql else None, "provider_sql_fingerprint": provider_sql_fingerprint, "canonical_sql_exposed": sql is not None}, status="ok" if status == GenieStatus.COMPLETED else status.lower())
        return BackendResult(status=status, route="LIVE_GENIE_REQUIRED", backend=self.name, explanation=explanation, intent=provider_intent, sql=sql, columns=columns, rows=rows, referenced_tables=sql.referenced_tables if sql else (), safety={"truth_tables_queried": False, "player_safe_only": True, "guarded": True}, provenance={"provider": self.name, "operation_id": operation_id, "provider_sql_available": provider_sql_available, "provider_sql_guard": provider_sql_reason, "canonical_sql_exposed": sql is not None, "safe_result_guard": "accepted", "actual_engine_run": status == str(GenieStatus.COMPLETED), "execution_mode": "REMOTE_GENIE", "fallback_reason": None}, stats=stats, error_code=error_code, provider_request_id=str(raw.get("provider_request_id")) if raw.get("provider_request_id") else None)


class DatabricksGenieBackend(ExternalGenieBackend):
    name = "DATABRICKS_GENIE"


class LakebaseSqlExecutor:
    def __init__(self, connection: Any) -> None:
        self.connection = connection

    def execute(self, statement: SqlStatement) -> SqlExecutionResult:
        if not statement.read_only or not statement.sql.lstrip().upper().startswith(("SELECT", "WITH")):
            raise ValueError("only read-only SELECT statements are accepted")
        started = perf_counter()
        connection_context = self.connection.connection() if hasattr(self.connection, "connection") else None
        if connection_context is None:
            from contextlib import nullcontext
            connection_context = nullcontext(self.connection)
        with connection_context as connection:
            with connection.cursor() as cursor:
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
