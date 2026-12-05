from __future__ import annotations

from threading import RLock
from fraud_graph_arena.shared.errors import ConflictError
from .models import IdentityCandidate, IdentityReview, ResolutionRun


class InMemoryEntityResolutionRepository:
    def __init__(self) -> None:
        self._runs: dict[tuple[str, str], ResolutionRun] = {}
        self._reviews: dict[tuple[str, str], IdentityReview] = {}
        self._lock = RLock()

    def get_run_by_key(self, round_id: str, idempotency_key: str) -> ResolutionRun | None:
        return self._runs.get((round_id, idempotency_key))

    def accept_run(self, run: ResolutionRun) -> tuple[ResolutionRun, bool]:
        with self._lock:
            key = (run.round_id, run.idempotency_key)
            existing = self._runs.get(key)
            if existing is not None:
                if existing.request_hash != run.request_hash:
                    raise ConflictError(code="IDEMPOTENCY_KEY_REUSED", title="Analysis request identity was reused", detail="The idempotency key already belongs to a different request.")
                return existing, False
            self._runs[key] = run
            return run, True

    def list_runs(self, round_id: str) -> tuple[ResolutionRun, ...]:
        return tuple(sorted((run for run in self._runs.values() if run.round_id == round_id), key=lambda item: (item.created_at, item.analysis_id)))

    def find_candidate(self, round_id: str, candidate_id: str) -> IdentityCandidate | None:
        return next((candidate for run in self.list_runs(round_id) for candidate in run.candidates if candidate.candidate_id == candidate_id), None)

    def get_review_by_key(self, round_id: str, idempotency_key: str) -> IdentityReview | None:
        return self._reviews.get((round_id, idempotency_key))

    def accept_review(self, review: IdentityReview) -> tuple[IdentityReview, bool]:
        with self._lock:
            key = (review.round_id, review.idempotency_key)
            existing = self._reviews.get(key)
            if existing is not None:
                if existing.request_hash != review.request_hash:
                    raise ConflictError(code="IDEMPOTENCY_KEY_REUSED", title="Review request identity was reused", detail="The idempotency key already belongs to a different review.")
                return existing, False
            self._reviews[key] = review
            return review, True

    def list_reviews(self, round_id: str) -> tuple[IdentityReview, ...]:
        return tuple(sorted((review for review in self._reviews.values() if review.round_id == round_id), key=lambda item: (item.created_at, item.review_id)))
