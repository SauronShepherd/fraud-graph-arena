from __future__ import annotations

from fraud_graph_arena.storage import LakebaseDatabase

from .sqlite import SqliteInvestigationCommandRepository


class LakebaseInvestigationCommandRepository(SqliteInvestigationCommandRepository):
    """Investigation commands backed by the optional PostgreSQL store."""

    def __init__(self, database: LakebaseDatabase) -> None:
        self._database = database
        self._initialize()

    def _connect(self):
        return self._database.raw()
