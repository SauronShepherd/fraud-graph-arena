from __future__ import annotations

from fraud_graph_arena.storage import LakebaseDatabase

from .repository import SqliteEntityResolutionRepository


class LakebaseEntityResolutionRepository(SqliteEntityResolutionRepository):
    """Identity-resolution history backed by the Databricks Lakebase endpoint."""

    def __init__(self, database: LakebaseDatabase) -> None:
        self._database = database
        self._initialize()

    def _connect(self):
        return self._database.raw()
