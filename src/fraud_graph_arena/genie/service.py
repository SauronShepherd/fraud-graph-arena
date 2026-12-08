from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
import re
from time import perf_counter
from typing import Any

from fraud_graph_arena.observability import current_recorder

from .adapters import GenieBackend, LocalGenieBackend
from fraud_graph_arena.genie_emulator import LocalGenieEmulator, REFUSED_PROTECTED_DATA
from .contract import CONTRACT_VERSION, BackendResult, ExecutionTarget, GenieMode, GenieOperationResult, GenieRequest, GenieResponse, GenieStatus


_OPERATION_SEPARATOR = re.compile(r"\s*(?:;|\n+|\b(?:and then|then|despues|después)\b|\?\s+|\b(?:and|y)\s+(?=(?:how many|count|list|show|listar|muestra|mostrar|cuant[oa]s?)\b))\s*", re.IGNORECASE)
# A semicolon is an explicit, supported multi-operation separator.  Quotes,
# comments and SQL verbs remain fail-closed before either the local parser or
# a remote provider sees the command.
_UNSAFE_INPUT_PATTERN = re.compile(r"(?:['\"]|--|/\*|\*/|\bunion\b|\bselect\b|\bdrop\b|\binsert\b|\bupdate\b|\bdelete\b|\b(?:or|and)\s+\d+\s*=\s*\d+)", re.IGNORECASE)


def split_commands(command: str, *, max_operations: int = 8) -> tuple[str, ...]:
    values = tuple(part.strip().rstrip("?").strip() for part in _OPERATION_SEPARATOR.split(command) if part.strip())
    if not values:
        raise ValueError("command does not contain an operation")
    if len(values) > max_operations:
        raise ValueError(f"command contains more than {max_operations} operations")
    return values


def _digest(command: str) -> str:
    return sha256(command.encode("utf-8")).hexdigest()[:20]


def _emit(identifier: str, fields: dict[str, Any], *, status: str = "ok", result: Any = None) -> None:
    recorder = current_recorder()
    if recorder is not None:
        recorder.record_event(identifier, fields, status=status, result=result)


class GenieApplicationService:
    def __init__(
        self,
        *,
        local_backend: GenieBackend | None = None,
        lakebase_backend: GenieBackend | None = None,
        databricks_sql_backend: GenieBackend | None = None,
        live_genie_backend: GenieBackend | None = None,
    ) -> None:
        self.local_backend = local_backend or LocalGenieBackend()
        self.backends: dict[ExecutionTarget, GenieBackend | None] = {
            ExecutionTarget.LAKEBASE: lakebase_backend,
            ExecutionTarget.DATABRICKS_SQL: databricks_sql_backend,
        }
        self.live_genie_backend = live_genie_backend

    def execute(self, request: GenieRequest) -> GenieResponse:
        started = perf_counter()
        _emit("genie.request.received", {"request_id": request.request_id, "command_sha256": _digest(request.command), "command_length": len(request.command), "target": str(request.target), "max_operations": request.max_operations})
        try:
            commands = (request.command,) if _UNSAFE_INPUT_PATTERN.search(request.command) else split_commands(request.command, max_operations=request.max_operations)
        except ValueError as error:
            _emit("genie.request.failed", {"request_id": request.request_id, "error_code": "COMMAND_SPLIT_FAILED"}, status="error")
            return GenieResponse(request.request_id, CONTRACT_VERSION, GenieStatus.NOT_UNDERSTOOD, "NOT_UNDERSTOOD", (), "No he podido separar esa orden con seguridad. Intenta usar órdenes más sencillas.", {"truth_tables_queried": False, "player_safe_only": True}, {"error_code": "COMMAND_SPLIT_FAILED", "detail": str(error)})
        operations: list[GenieOperationResult] = []
        genie_calls = 0
        for index, command in enumerate(commands, start=1):
            operation_id = f"{request.request_id}:{index}"
            if request.mode == GenieMode.GENIE:
                local = None
                chosen = self._run_remote(request, command, operation_id)
            else:
                local = self._run_backend(self.local_backend, request, command, operation_id)
                _emit("genie.route.decided", {"request_id": request.request_id, "operation_id": operation_id, "route": local.route, "backend": local.backend, "reason": local.provenance.get("reason") if local.provenance else None, "local_status": local.status, "query_mode": request.mode}, status="ok" if local.status in {GenieStatus.COMPLETED, GenieStatus.REFUSED, GenieStatus.UNSAFE} else "deferred")
                # The three local modes are explicit player choices. They can
                # use all capabilities below them, but never silently jump to
                # the paid remote Genie mode.
                chosen = local if request.mode != GenieMode.NORMAL else self._select_backend(request, command, operation_id, local)
            if self.live_genie_backend is not None and chosen.backend == self.live_genie_backend.name:
                genie_calls += 1
            operations.append(GenieOperationResult.from_backend(operation_id, command, chosen))
        response = self._aggregate(request, tuple(operations), genie_calls=genie_calls)
        _emit("genie.response.completed", {"request_id": request.request_id, "status": response.status, "operation_count": len(response.operations), "completed_operation_count": sum(item.status == GenieStatus.COMPLETED for item in response.operations), "genie_call_count": genie_calls, "row_count": sum(item.stats.row_count for item in response.operations), "duration_ms": round((perf_counter() - started) * 1000, 3)}, status="ok" if response.status == GenieStatus.COMPLETED else str(response.status).lower())
        return response

    def _run_remote(self, request: GenieRequest, command: str, operation_id: str) -> BackendResult:
        # Classify hard refusals locally, without executing the local backend.
        # Remote Genie mode must not pay the latency of a second full query.
        decision = LocalGenieEmulator().classify(command)
        if decision.route == REFUSED_PROTECTED_DATA:
            return BackendResult(
                status=GenieStatus.REFUSED,
                route=REFUSED_PROTECTED_DATA,
                backend="LOCAL_GUARD",
                explanation="La superficie Genie no expone verdad protegida ni claves de respuesta.",
                error_code="PROTECTED_DATA_REQUEST",
                provenance={"reason": decision.reason, "execution_mode": "LOCAL_GUARD_ONLY"},
            )
        if decision.reason == "sql_like_or_quoted_input":
            return BackendResult(
                status=GenieStatus.UNSAFE,
                route="REFUSED_UNSAFE_INPUT",
                backend="LOCAL_GUARD",
                explanation="No ejecuto ni reenvío SQL introducido en una orden de jugador.",
                error_code="UNSAFE_COMMAND_INPUT",
                provenance={"reason": decision.reason, "execution_mode": "LOCAL_GUARD_ONLY"},
            )
        if self.live_genie_backend is None:
            return BackendResult(
                status=GenieStatus.UNAVAILABLE,
                route="LIVE_GENIE_REQUIRED",
                backend="NONE",
                explanation="Genie remoto no está disponible en este entorno.",
                error_code="GENIE_BACKEND_NOT_CONFIGURED",
                provenance={"reason": "live_genie_not_configured", "query_mode": request.mode},
            )
        return self._run_backend(self.live_genie_backend, request, command, operation_id)

    def _run_backend(self, backend: GenieBackend, request: GenieRequest, command: str, operation_id: str) -> BackendResult:
        try:
            return backend.execute(request, command, operation_id)
        except Exception as error:
            _emit("genie.request.failed", {"request_id": request.request_id, "operation_id": operation_id, "backend": backend.name, "error_type": type(error).__name__}, status="error")
            return BackendResult(status=GenieStatus.ERROR, route="ERROR", backend=backend.name, explanation="La consulta no pudo completarse.", error_code="GENIE_BACKEND_FAILED", provenance={"error_type": type(error).__name__})

    def _select_backend(self, request: GenieRequest, command: str, operation_id: str, local: BackendResult) -> BackendResult:
        if local.status in {GenieStatus.REFUSED, GenieStatus.UNSAFE}:
            return local
        if local.status == GenieStatus.COMPLETED:
            if request.target in {ExecutionTarget.AUTO, ExecutionTarget.LOCAL, ExecutionTarget.GENIE}:
                return local
            sql_backend = self.backends.get(request.target)
            if sql_backend is None:
                return BackendResult(status=GenieStatus.UNAVAILABLE, route=f"{request.target}_FAST_PATH", backend=str(request.target), explanation=f"El backend {request.target} está preparado, pero no está configurado en este entorno.", intent=local.intent, error_code="SQL_BACKEND_NOT_CONFIGURED", provenance={"reason": "backend_not_configured", "local_backend": local.backend})
            return self._run_backend(sql_backend, request, command, operation_id)
        if request.target in {ExecutionTarget.LOCAL, ExecutionTarget.LAKEBASE, ExecutionTarget.DATABRICKS_SQL}:
            return local
        if self.live_genie_backend is None:
            return replace(local, status=GenieStatus.UNAVAILABLE, route="LIVE_GENIE_REQUIRED", backend="NONE", explanation="No he podido interpretar esa orden con seguridad y Genie real no está disponible en este entorno.", error_code="GENIE_BACKEND_NOT_CONFIGURED", provenance={**dict(local.provenance), "reason": "live_genie_not_configured", "local_backend": local.backend})
        return self._run_backend(self.live_genie_backend, request, command, operation_id)

    @staticmethod
    def _aggregate(request: GenieRequest, operations: tuple[GenieOperationResult, ...], *, genie_calls: int) -> GenieResponse:
        statuses = {operation.status for operation in operations}
        if statuses == {GenieStatus.COMPLETED}:
            status = GenieStatus.COMPLETED
        elif GenieStatus.COMPLETED in statuses:
            status = GenieStatus.PARTIAL
        elif GenieStatus.UNSAFE in statuses:
            status = GenieStatus.UNSAFE
        elif GenieStatus.REFUSED in statuses:
            status = GenieStatus.REFUSED
        elif GenieStatus.ERROR in statuses:
            status = GenieStatus.ERROR
        elif GenieStatus.UNAVAILABLE in statuses:
            status = GenieStatus.UNAVAILABLE
        else:
            status = GenieStatus.NOT_UNDERSTOOD
        route = "MULTI_OPERATION" if len(operations) > 1 else next(iter({operation.route for operation in operations}))
        safety = {"truth_tables_queried": any(operation.safety.get("truth_tables_queried", False) for operation in operations), "player_safe_only": all(operation.safety.get("player_safe_only", False) for operation in operations)}
        backends = sorted({operation.backend for operation in operations})
        explanation = operations[0].explanation if len(operations) == 1 else ("Todas las operaciones se han completado." if status == GenieStatus.COMPLETED else "Una o más operaciones no se han podido completar; revisa el resultado de cada operación.")
        return GenieResponse(request.request_id, CONTRACT_VERSION, status, route, operations, explanation, safety, {"routing_policy": "local-first-v1", "operation_count": len(operations), "genie_call_count": genie_calls, "genie_called": genie_calls > 0, "backends": backends})
