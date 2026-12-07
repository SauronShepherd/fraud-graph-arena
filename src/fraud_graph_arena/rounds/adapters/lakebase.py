from __future__ import annotations

from fraud_graph_arena.storage import LakebaseDatabase

from .sqlite import SqliteRoundRepository


class LakebaseRoundRepository(SqliteRoundRepository):
    """Durable round repository backed by the Databricks Lakebase endpoint."""

    def __init__(self, database: LakebaseDatabase) -> None:
        self._database = database
        self._initialize()

    def _connect(self):
        return self._database.raw()

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS rounds (
                    id TEXT PRIMARY KEY, player_id TEXT NOT NULL, path_id TEXT NOT NULL,
                    case_id TEXT NOT NULL, case_version TEXT NOT NULL, status TEXT NOT NULL,
                    created_at TEXT NOT NULL, started_at TEXT NULL, intro_completed_at TEXT NULL,
                    credits_remaining INTEGER NOT NULL DEFAULT 0, time_remaining_seconds INTEGER NOT NULL DEFAULT 1200, version INTEGER NOT NULL DEFAULT 1,
                    submitted_at TEXT NULL, submission_id TEXT NULL,
                    release_id TEXT NOT NULL DEFAULT 'legacy-release',
                    package_version TEXT NOT NULL DEFAULT 'legacy-package',
                    rules_version TEXT NOT NULL DEFAULT 'legacy-rules',
                    economy_version TEXT NOT NULL DEFAULT 'legacy-economy',
                    scoring_version TEXT NOT NULL DEFAULT 'legacy-scoring',
                    screen_set_version TEXT NOT NULL DEFAULT 'legacy-screen-set',
                    api_contract_version TEXT NOT NULL DEFAULT 'v1',
                    analytics_version TEXT NOT NULL DEFAULT 'legacy-analytics',
                    package_digest TEXT NOT NULL DEFAULT 'legacy-package-digest'
                )
            """)
            columns = {row["name"] for row in connection.execute("PRAGMA table_info(rounds)").fetchall()}
            if "time_remaining_seconds" not in columns:
                connection.execute("ALTER TABLE rounds ADD COLUMN time_remaining_seconds INTEGER NOT NULL DEFAULT 1200")
