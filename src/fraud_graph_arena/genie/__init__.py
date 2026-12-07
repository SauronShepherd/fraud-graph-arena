"""Provider-neutral Genie contract, local-first routing and optional adapters."""

from .adapters import (
    BackendUnavailableError,
    DatabricksGenieBackend,
    DatabricksSqlBackend,
    DatabricksWarehouseExecutor,
    ExternalGenieBackend,
    LakebaseSqlBackend,
    LocalGenieBackend,
    LakebaseSqlExecutor,
    SqlBackend,
)
from .contract import (
    CONTRACT_VERSION,
    BackendResult,
    ExecutionTarget,
    GenieMode,
    GenieOperationResult,
    GenieRequest,
    GenieResponse,
    GenieStatus,
    QueryStats,
    SqlExecutionResult,
    SqlStatement,
)
from .databricks_client import DatabricksGenieClient, DatabricksGenieClientError
from .service import GenieApplicationService, split_commands
from .sql import CANONICAL_SQL_DIALECT, render_canonical_sql, render_sql

__all__ = [
    "BackendUnavailableError",
    "BackendResult",
    "CANONICAL_SQL_DIALECT",
    "CONTRACT_VERSION",
    "DatabricksGenieBackend",
    "DatabricksGenieClient",
    "DatabricksGenieClientError",
    "DatabricksSqlBackend",
    "DatabricksWarehouseExecutor",
    "ExecutionTarget",
    "GenieMode",
    "ExternalGenieBackend",
    "GenieApplicationService",
    "GenieOperationResult",
    "GenieRequest",
    "GenieResponse",
    "GenieStatus",
    "LakebaseSqlBackend",
    "LocalGenieBackend",
    "LakebaseSqlExecutor",
    "QueryStats",
    "SqlBackend",
    "SqlExecutionResult",
    "SqlStatement",
    "render_canonical_sql",
    "render_sql",
    "split_commands",
]
