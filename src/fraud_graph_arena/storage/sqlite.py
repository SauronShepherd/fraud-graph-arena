"""One small, durable SQLite boundary for the local edition."""

from __future__ import annotations

import sqlite3
from pathlib import Path


def connect(path: Path, *, isolation_level: str | None = "") -> sqlite3.Connection:
    """Open a configured SQLite connection for one repository operation.

    The game is intentionally single-process, but the web server can still have
    overlapping requests. WAL, foreign keys and a bounded busy timeout make that
    case predictable without adding a database server or ORM.
    """

    path = Path(path)
    if path != Path(":memory:"):
        path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=5, isolation_level=isolation_level)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA busy_timeout = 5000")
    connection.execute("PRAGMA foreign_keys = ON")
    if path != Path(":memory:"):
        connection.execute("PRAGMA journal_mode = WAL")
    return connection
