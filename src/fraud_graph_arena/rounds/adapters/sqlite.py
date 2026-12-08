from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

from fraud_graph_arena.catalogue.domain import PathId
from fraud_graph_arena.rounds.domain import Round, RoundStatus
from fraud_graph_arena.observability import instrumented
from fraud_graph_arena.release_engineering.migration import apply_round_migrations
from fraud_graph_arena.storage.sqlite import connect


class SqliteRoundRepository:
    """Small durable adapter for Iteration 01.

    The domain depends only on the RoundRepository port. This adapter can be replaced
    without changing round rules or API contracts.
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        return connect(self._path)

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS rounds (
                    id TEXT PRIMARY KEY,
                    player_id TEXT NOT NULL,
                    path_id TEXT NOT NULL,
                    case_id TEXT NOT NULL,
                    case_version TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    started_at TEXT NULL,
                    intro_completed_at TEXT NULL,
                    credits_remaining INTEGER NOT NULL DEFAULT 0,
                    time_remaining_seconds INTEGER NOT NULL DEFAULT 1200,
                    version INTEGER NOT NULL DEFAULT 1,
                    submitted_at TEXT NULL,
                    submission_id TEXT NULL
                )
                """
            )
            columns = {row["name"] for row in connection.execute("PRAGMA table_info(rounds)").fetchall()}
            if "intro_completed_at" not in columns:
                connection.execute("ALTER TABLE rounds ADD COLUMN intro_completed_at TEXT NULL")
            if "credits_remaining" not in columns:
                connection.execute("ALTER TABLE rounds ADD COLUMN credits_remaining INTEGER NOT NULL DEFAULT 0")
            if "time_remaining_seconds" not in columns:
                connection.execute("ALTER TABLE rounds ADD COLUMN time_remaining_seconds INTEGER NOT NULL DEFAULT 1200")
            if "version" not in columns:
                connection.execute("ALTER TABLE rounds ADD COLUMN version INTEGER NOT NULL DEFAULT 1")
            if "submitted_at" not in columns:
                connection.execute("ALTER TABLE rounds ADD COLUMN submitted_at TEXT NULL")
            if "submission_id" not in columns:
                connection.execute("ALTER TABLE rounds ADD COLUMN submission_id TEXT NULL")
            apply_round_migrations(connection)

    def add(self, round_: Round) -> None:
        self._add(round_)

    @instrumented("repository.sqlite.round.add")
    def _add(self, round_: Round) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO rounds (
                    id, player_id, path_id, case_id, case_version, status, created_at,
                    started_at, intro_completed_at, credits_remaining, time_remaining_seconds, version, submitted_at, submission_id,
                    release_id, package_version, rules_version, economy_version, scoring_version,
                    screen_set_version, api_contract_version, analytics_version, package_digest
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                self._to_row(round_),
            )

    def get(self, round_id: str) -> Round | None:
        return self._get(round_id)

    @instrumented("repository.sqlite.round.get")
    def _get(self, round_id: str) -> Round | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM rounds WHERE id = ?",
                (round_id,),
            ).fetchone()
        return None if row is None else self._from_row(row)

    def save(self, round_: Round) -> None:
        self._save(round_)

    @instrumented("repository.sqlite.round.save")
    def _save(self, round_: Round) -> None:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE rounds
                   SET player_id = ?, path_id = ?, case_id = ?, case_version = ?, status = ?,
                       created_at = ?, started_at = ?, intro_completed_at = ?,
                       credits_remaining = ?, time_remaining_seconds = ?, version = ?, submitted_at = ?, submission_id = ?,
                       release_id = ?, package_version = ?, rules_version = ?, economy_version = ?,
                       scoring_version = ?, screen_set_version = ?, api_contract_version = ?,
                       analytics_version = ?, package_digest = ?
                 WHERE id = ?
                """,
                (
                    round_.player_id,
                    round_.path_id.value,
                    round_.case_id,
                    round_.case_version,
                    round_.status.value,
                    round_.created_at.isoformat(),
                    None if round_.started_at is None else round_.started_at.isoformat(),
                    (
                        None
                        if round_.intro_completed_at is None
                        else round_.intro_completed_at.isoformat()
                    ),
                    round_.credits_remaining,
                    round_.time_remaining_seconds,
                    round_.version,
                    None if round_.submitted_at is None else round_.submitted_at.isoformat(),
                    round_.submission_id,
                    round_.release_id,
                    round_.package_version,
                    round_.rules_version,
                    round_.economy_version,
                    round_.scoring_version,
                    round_.screen_set_version,
                    round_.api_contract_version,
                    round_.analytics_version,
                    round_.package_digest,
                    round_.id,
                ),
            )
            if cursor.rowcount != 1:
                raise KeyError(round_.id)

    def is_ready(self) -> bool:
        try:
            with self._connect() as connection:
                row = connection.execute("SELECT 1 AS ready").fetchone()
                value = row["ready"] if isinstance(row, dict) else row[0]
            return value == 1
        except sqlite3.Error:
            return False

    def charge(self, round_id: str, amount: int, minutes: int = 0) -> Round:
        return self._charge(round_id, amount, minutes)

    @instrumented("repository.sqlite.round.charge")
    def _charge(self, round_id: str, amount: int, minutes: int = 0) -> Round:
        if amount <= 0:
            raise ValueError("charge amount must be positive")
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE rounds
                   SET credits_remaining = credits_remaining - ?, time_remaining_seconds = time_remaining_seconds - ?, version = version + 1
                 WHERE id = ? AND credits_remaining >= ? AND time_remaining_seconds >= ?
                """,
                (amount, minutes * 60, round_id, amount, minutes * 60),
            )
            if cursor.rowcount != 1:
                row = connection.execute("SELECT id, credits_remaining, time_remaining_seconds FROM rounds WHERE id = ?", (round_id,)).fetchone()
                if row is None:
                    raise KeyError(round_id)
                if int(row["time_remaining_seconds"] or 0) < minutes * 60:
                    raise ValueError("INSUFFICIENT_TIME")
                raise ValueError("INSUFFICIENT_CREDITS")
            row = connection.execute("SELECT * FROM rounds WHERE id = ?", (round_id,)).fetchone()
        return self._from_row(row)

    def refund(self, round_id: str, amount: int, minutes: int = 0) -> Round:
        return self._refund(round_id, amount, minutes)

    @instrumented("repository.sqlite.round.refund")
    def _refund(self, round_id: str, amount: int, minutes: int = 0) -> Round:
        if amount <= 0:
            raise ValueError("refund amount must be positive")
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE rounds
                    SET credits_remaining = credits_remaining + ?, time_remaining_seconds = time_remaining_seconds + ?, version = version + 1
                 WHERE id = ?
                """,
                (amount, minutes * 60, round_id),
            )
            if cursor.rowcount != 1:
                raise KeyError(round_id)
            row = connection.execute("SELECT * FROM rounds WHERE id = ?", (round_id,)).fetchone()
        return self._from_row(row)

    @staticmethod
    def _to_row(round_: Round) -> tuple[object, ...]:
        return (
            round_.id,
            round_.player_id,
            round_.path_id.value,
            round_.case_id,
            round_.case_version,
            round_.status.value,
            round_.created_at.isoformat(),
            None if round_.started_at is None else round_.started_at.isoformat(),
            (
                None
                if round_.intro_completed_at is None
                else round_.intro_completed_at.isoformat()
            ),
            round_.credits_remaining,
            round_.time_remaining_seconds,
            round_.version,
            None if round_.submitted_at is None else round_.submitted_at.isoformat(),
            round_.submission_id,
            round_.release_id,
            round_.package_version,
            round_.rules_version,
            round_.economy_version,
            round_.scoring_version,
            round_.screen_set_version,
            round_.api_contract_version,
            round_.analytics_version,
            round_.package_digest,
        )

    @staticmethod
    def _from_row(row: sqlite3.Row) -> Round:
        return Round(
            id=row["id"],
            player_id=row["player_id"],
            path_id=PathId(row["path_id"]),
            case_id=row["case_id"],
            case_version=row["case_version"],
            status=RoundStatus(row["status"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            started_at=(
                None if row["started_at"] is None else datetime.fromisoformat(row["started_at"])
            ),
            intro_completed_at=(
                None
                if row["intro_completed_at"] is None
                else datetime.fromisoformat(row["intro_completed_at"])
            ),
            credits_remaining=int(row["credits_remaining"] or 0),
            time_remaining_seconds=int(row["time_remaining_seconds"] or 0),
            version=int(row["version"] or 1),
            submitted_at=(None if row["submitted_at"] is None else datetime.fromisoformat(row["submitted_at"])),
            submission_id=row["submission_id"],
            release_id=row["release_id"],
            package_version=row["package_version"],
            rules_version=row["rules_version"],
            economy_version=row["economy_version"],
            scoring_version=row["scoring_version"],
            screen_set_version=row["screen_set_version"],
            api_contract_version=row["api_contract_version"],
            analytics_version=row["analytics_version"],
            package_digest=row["package_digest"],
        )
