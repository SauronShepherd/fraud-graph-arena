from __future__ import annotations
from typing import Any, Iterable, Protocol
from .models import IdentityCandidate, IdentityReview, ResolutionRun


class EntityResolutionRepository(Protocol):
    def get_run_by_key(self, round_id: str, idempotency_key: str) -> ResolutionRun | None: ...
    def accept_run(self, run: ResolutionRun) -> tuple[ResolutionRun, bool]: ...
    def list_runs(self, round_id: str) -> tuple[ResolutionRun, ...]: ...
    def find_candidate(self, round_id: str, candidate_id: str) -> IdentityCandidate | None: ...
    def get_review_by_key(self, round_id: str, idempotency_key: str) -> IdentityReview | None: ...
    def accept_review(self, review: IdentityReview) -> tuple[IdentityReview, bool]: ...
    def list_reviews(self, round_id: str) -> tuple[IdentityReview, ...]: ...


class ZinggProvider(Protocol):
    """Minimal seam for the local emulation and a future Zingg adapter."""

    def analyze(
        self,
        raw_records: Iterable[dict[str, Any]],
        *,
        analysis_id: str,
        round_id: str,
        idempotency_key: str,
        request_hash: str,
        focus_record_id: str | None,
        charged_credits: int,
        created_at: str,
    ) -> ResolutionRun: ...
