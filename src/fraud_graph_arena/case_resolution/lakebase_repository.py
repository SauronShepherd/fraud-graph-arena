from __future__ import annotations

from fraud_graph_arena.storage import LakebaseDatabase

from .repository import SqliteSubmissionRepository


class LakebaseSubmissionRepository(SqliteSubmissionRepository):
    """Case submissions backed by the Databricks Lakebase endpoint."""

    def __init__(self, database: LakebaseDatabase) -> None:
        self._database = database
        self._initialize()

    def _connect(self):
        return self._database.raw()
