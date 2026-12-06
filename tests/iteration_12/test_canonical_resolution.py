from __future__ import annotations

from datetime import UTC, datetime

import pytest

from fraud_graph_arena.case_packages import CasePackageRegistry
from fraud_graph_arena.case_resolution.evaluator import (
    _entity_ids_for_records,
    _primary_ids,
    evaluate,
    required_claims,
)
from fraud_graph_arena.economy.models import LedgerEntry, LedgerEntryType
from fraud_graph_arena.rounds.domain import Round, RoundStatus


CANONICAL_CASES = tuple(
    package.case_id
    for package in CasePackageRegistry().published()
    if package.kind == "canonical"
)


@pytest.mark.parametrize("case_id", CANONICAL_CASES)
def test_canonical_primary_record_uses_record_to_entity_projection(case_id: str) -> None:
    package = CasePackageRegistry().require(case_id)
    primary_ids = _primary_ids(package)
    records = package.rows("published/records.csv")
    primary_record = next(
        row["record_id"]
        for row in records
        if _entity_ids_for_records(package, {row["record_id"]}) & primary_ids
    )
    round_ = Round(
        id=f"test-{case_id}",
        player_id="player-1",
        path_id=package.path_id,
        case_id=package.case_id,
        case_version=package.case_version,
        status=RoundStatus.ACTIVE,
        created_at=datetime.now(UTC),
        credits_remaining=package.initial_credits,
    )

    ledger = (
        LedgerEntry(
            entry_id="charge-1",
            round_id=round_.id,
            idempotency_key="analysis-1",
            request_hash="hash",
            action="RUN_GRAPH_ANALYSIS",
            entry_type=LedgerEntryType.CHARGE,
            amount=3,
            balance_after=package.initial_credits - 3,
            status="SETTLED",
            rules_version="test",
            created_at=datetime.now(UTC).isoformat(),
        ),
    )
    score, ending, _, false_accusations, complete, _, _ = evaluate(
        round_, package, ledger, [primary_record], list(required_claims(package))
    )

    assert score >= 850
    assert ending == "CLEAN_COLLAR"
    assert false_accusations == 0
    assert complete is True
