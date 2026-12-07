from __future__ import annotations

from dataclasses import dataclass, field, replace
from enum import StrEnum
from hashlib import sha256
import json
import re
from typing import Any, Mapping
from uuid import uuid4

from fraud_graph_arena.genie_emulator.emulator import GenieIntent


CONTRACT_VERSION = "fga-genie-contract-v1"


class ExecutionTarget(StrEnum):
    AUTO = "AUTO"
    LOCAL = "LOCAL"
    LAKEBASE = "LAKEBASE"
    DATABRICKS_SQL = "DATABRICKS_SQL"
    GENIE = "GENIE"


class GenieMode(StrEnum):
    """The four player-facing investigation engines."""

    NORMAL = "NORMAL"
    GRAPHFRAMES = "GRAPHFRAMES"
    ZINGG = "ZINGG"
    GENIE = "GENIE"


class GenieStatus(StrEnum):
    COMPLETED = "COMPLETED"
    PARTIAL = "PARTIAL"
    NOT_UNDERSTOOD = "NOT_UNDERSTOOD"
    REFUSED = "REFUSED_PROTECTED_DATA"
    UNSAFE = "REFUSED_UNSAFE_INPUT"
    UNAVAILABLE = "GENIE_UNAVAILABLE"
    ERROR = "ERROR"


@dataclass(frozen=True, slots=True)
class GenieRequest:
    command: str
    target: ExecutionTarget = ExecutionTarget.AUTO
    mode: GenieMode = GenieMode.NORMAL
    case_id: str | None = None
    case_version: str | None = None
    max_operations: int = 8
    request_id: str = field(default_factory=lambda: uuid4().hex)

    def __post_init__(self) -> None:
        command = self.command.strip()
        if not command:
            raise ValueError("command must not be empty")
        if len(command) > 4000:
            raise ValueError("command exceeds the 4000 character limit")
        if self.max_operations < 1 or self.max_operations > 16:
            raise ValueError("max_operations must be between 1 and 16")
        if not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", self.request_id):
            raise ValueError("request_id is not a safe correlation identifier")
        if not isinstance(self.target, ExecutionTarget):
            object.__setattr__(self, "target", ExecutionTarget(str(self.target).upper()))
        if not isinstance(self.mode, GenieMode):
            object.__setattr__(self, "mode", GenieMode(str(self.mode).upper()))
        if self.case_id is not None:
            object.__setattr__(self, "case_id", self.case_id.strip().upper())
        if self.case_version is not None:
            object.__setattr__(self, "case_version", self.case_version.strip())
        object.__setattr__(self, "command", command)


@dataclass(frozen=True, slots=True)
class SqlStatement:
    dialect: str
    sql: str
    parameters: Mapping[str, Any] = field(default_factory=dict)
    referenced_tables: tuple[str, ...] = ()
    read_only: bool = True
    source: str = "LOCAL_PLAN"

    @property
    def fingerprint(self) -> str:
        canonical = " ".join(self.sql.split())
        return sha256(f"{self.dialect}|{canonical}".encode("utf-8")).hexdigest()[:20]

    def to_dict(self, *, include_parameters: bool = False) -> dict[str, Any]:
        value: dict[str, Any] = {
            "dialect": self.dialect,
            "sql": self.sql,
            "parameter_names": sorted(self.parameters),
            "referenced_tables": list(self.referenced_tables),
            "read_only": self.read_only,
            "source": self.source,
            "fingerprint": self.fingerprint,
        }
        if include_parameters:
            value["parameters"] = dict(self.parameters)
        return value


@dataclass(frozen=True, slots=True)
class QueryStats:
    duration_ms: float = 0.0
    queue_ms: float | None = None
    execution_ms: float | None = None
    row_count: int = 0
    column_count: int = 0
    response_bytes: int = 0
    truncated: bool = False
    null_counts: Mapping[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "duration_ms": self.duration_ms,
            "queue_ms": self.queue_ms,
            "execution_ms": self.execution_ms,
            "row_count": self.row_count,
            "column_count": self.column_count,
            "response_bytes": self.response_bytes,
            "truncated": self.truncated,
            "null_counts": dict(self.null_counts),
        }


@dataclass(frozen=True, slots=True)
class SqlExecutionResult:
    columns: tuple[str, ...]
    rows: tuple[dict[str, Any], ...]
    duration_ms: float = 0.0
    queue_ms: float | None = None
    execution_ms: float | None = None
    truncated: bool = False
    execution_id: str | None = None

    @property
    def stats(self) -> QueryStats:
        encoded = json.dumps(self.rows, ensure_ascii=False, default=str, separators=(",", ":")).encode("utf-8")
        return QueryStats(
            duration_ms=self.duration_ms,
            queue_ms=self.queue_ms,
            execution_ms=self.execution_ms,
            row_count=len(self.rows),
            column_count=len(self.columns),
            response_bytes=len(encoded),
            truncated=self.truncated,
            null_counts={column: sum(1 for row in self.rows if row.get(column) is None) for column in self.columns},
        )


@dataclass(frozen=True, slots=True)
class BackendResult:
    status: str
    route: str
    backend: str
    explanation: str | None = None
    intent: GenieIntent | None = None
    sql: SqlStatement | None = None
    columns: tuple[str, ...] = ()
    rows: tuple[dict[str, Any], ...] = ()
    referenced_tables: tuple[str, ...] = ()
    safety: Mapping[str, Any] = field(default_factory=lambda: {"truth_tables_queried": False, "player_safe_only": True})
    provenance: Mapping[str, Any] = field(default_factory=dict)
    stats: QueryStats = field(default_factory=QueryStats)
    error_code: str | None = None
    provider_request_id: str | None = None

    def with_sql(self, sql: SqlStatement | None) -> "BackendResult":
        return replace(self, sql=sql, referenced_tables=sql.referenced_tables if sql else self.referenced_tables)


@dataclass(frozen=True, slots=True)
class GenieOperationResult:
    operation_id: str
    command: str
    status: str
    route: str
    backend: str
    explanation: str | None
    intent: GenieIntent | None
    sql: SqlStatement | None
    columns: tuple[str, ...]
    rows: tuple[dict[str, Any], ...]
    referenced_tables: tuple[str, ...]
    safety: Mapping[str, Any]
    provenance: Mapping[str, Any]
    stats: QueryStats
    error_code: str | None = None
    provider_request_id: str | None = None

    @classmethod
    def from_backend(cls, operation_id: str, command: str, result: BackendResult) -> "GenieOperationResult":
        return cls(
            operation_id=operation_id,
            command=command,
            status=result.status,
            route=result.route,
            backend=result.backend,
            explanation=result.explanation,
            intent=result.intent,
            sql=result.sql,
            columns=result.columns,
            rows=result.rows,
            referenced_tables=result.referenced_tables,
            safety=result.safety,
            provenance=result.provenance,
            stats=result.stats,
            error_code=result.error_code,
            provider_request_id=result.provider_request_id,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "operation_id": self.operation_id,
            "command": self.command,
            "status": self.status,
            "route": self.route,
            "backend": self.backend,
            "explanation": self.explanation,
            "intent": self.intent.to_dict() if self.intent else None,
            "sql": self.sql.to_dict() if self.sql else None,
            "columns": list(self.columns),
            "rows": [dict(row) for row in self.rows],
            "referenced_tables": list(self.referenced_tables),
            "safety": dict(self.safety),
            "provenance": dict(self.provenance),
            "stats": self.stats.to_dict(),
            "error_code": self.error_code,
            "provider_request_id": self.provider_request_id,
        }


@dataclass(frozen=True, slots=True)
class GenieResponse:
    request_id: str
    contract_version: str
    status: str
    route: str
    operations: tuple[GenieOperationResult, ...]
    explanation: str | None
    safety: Mapping[str, Any]
    provenance: Mapping[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "request_id": self.request_id,
            "contract_version": self.contract_version,
            "status": self.status,
            "route": self.route,
            "operations": [operation.to_dict() for operation in self.operations],
            "explanation": self.explanation,
            "safety": dict(self.safety),
            "provenance": dict(self.provenance),
        }
