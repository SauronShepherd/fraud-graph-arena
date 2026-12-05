from __future__ import annotations

from threading import RLock
from fraud_graph_arena.shared.errors import ConflictError
from .models import SubmissionResult


class InMemorySubmissionRepository:
    def __init__(self) -> None:
        self._results: dict[tuple[str, str], SubmissionResult] = {}
        self._lock = RLock()

    def get_by_key(self, round_id: str, idempotency_key: str) -> SubmissionResult | None:
        with self._lock:
            return self._results.get((round_id, idempotency_key))

    def add(self, result: SubmissionResult) -> None:
        with self._lock:
            key = (result.round_id, result.idempotency_key)
            existing = self._results.get(key)
            if existing is not None:
                if existing.request_hash != result.request_hash:
                    raise ConflictError(code="IDEMPOTENCY_KEY_REUSED", title="Submission request identity was reused", detail="The submission key already belongs to different evidence.")
                return
            if any(item.round_id == result.round_id for item in self._results.values()):
                raise ConflictError(code="ROUND_ALREADY_SUBMITTED", title="Case is already closed", detail="A submitted case cannot be replaced by another submission.")
            self._results[key] = result

    def delete(self, submission_id: str) -> None:
        with self._lock:
            key = next((key for key, item in self._results.items() if item.submission_id == submission_id), None)
            if key is not None:
                del self._results[key]

    def list_for_round(self, round_id: str) -> tuple[SubmissionResult, ...]:
        with self._lock:
            return tuple(sorted((item for item in self._results.values() if item.round_id == round_id), key=lambda item: (item.created_at, item.submission_id)))
