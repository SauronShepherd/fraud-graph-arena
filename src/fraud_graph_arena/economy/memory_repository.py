from __future__ import annotations

from threading import RLock
from fraud_graph_arena.shared.errors import ConflictError
from .models import LedgerEntry, LedgerEntryType


class InMemoryLedgerRepository:
    def __init__(self) -> None:
        self._entries: dict[tuple[str, str, LedgerEntryType], LedgerEntry] = {}
        self._lock = RLock()

    def get_charge(self, round_id: str, idempotency_key: str) -> LedgerEntry | None:
        with self._lock:
            return self._entries.get((round_id, idempotency_key, LedgerEntryType.CHARGE))

    def add(self, entry: LedgerEntry) -> None:
        with self._lock:
            key = (entry.round_id, entry.idempotency_key, entry.entry_type)
            if key in self._entries:
                raise ConflictError(code="LEDGER_ENTRY_EXISTS", title="Ledger entry already exists", detail="The same economy event has already been recorded.")
            self._entries[key] = entry

    def update(self, entry: LedgerEntry) -> None:
        with self._lock:
            key = (entry.round_id, entry.idempotency_key, entry.entry_type)
            if key not in self._entries:
                raise KeyError(key)
            self._entries[key] = entry

    def list_for_round(self, round_id: str) -> tuple[LedgerEntry, ...]:
        with self._lock:
            return tuple(sorted((entry for entry in self._entries.values() if entry.round_id == round_id), key=lambda item: (item.created_at, item.entry_id)))
