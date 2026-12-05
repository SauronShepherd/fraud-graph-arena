from __future__ import annotations

from fraud_graph_arena.storage import LakebaseDatabase

from .repository import SqliteLedgerRepository


class LakebaseLedgerRepository(SqliteLedgerRepository):
    """Credit ledger backed by the Databricks Lakebase endpoint."""

    def __init__(self, database: LakebaseDatabase) -> None:
        self._database = database
        self._initialize()

    def _connect(self):
        return self._database.raw()
