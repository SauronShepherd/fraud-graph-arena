from __future__ import annotations

from pathlib import Path

import pytest

from fraud_graph_arena.application import create_app
from fraud_graph_arena.config import Settings
from fraud_graph_arena.economy import EconomyService, InMemoryLedgerRepository
from fraud_graph_arena.rounds.adapters.memory import InMemoryRoundRepository
from fraud_graph_arena.rounds.domain import Round, RoundStatus
from fraud_graph_arena.rounds.service import RoundService


@pytest.mark.skip(reason="legacy placeholder superseded by local SQLite coverage")
def test_sqlite_ledger_records_charge_and_refund_without_losing_round_state() -> None:
    pytest.skip("covered by local SQLite integration coverage")
