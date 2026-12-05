"""Optional Lakebase connection boundary for remote Databricks deployments."""

from __future__ import annotations

from contextlib import contextmanager
import sqlite3
from typing import Any, Iterator


class LakebaseUnavailable(RuntimeError):
    """Raised when Lakebase cannot be reached or its optional driver is absent."""


class LakebaseDatabase:
    """Small composition-root boundary for a Lakebase-compatible endpoint.

    The driver is imported only when this remote backend is selected, so local
    SQLite development does not require the Lakebase client dependency.
    """

    def __init__(self, url: str) -> None:
        self.url = url

    @contextmanager
    def connection(self) -> Iterator[Any]:
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError as error:
            raise LakebaseUnavailable("Lakebase requires the optional psycopg driver") from error
        try:
            connection = psycopg.connect(self.url, row_factory=dict_row)
            try:
                yield connection
                connection.commit()
            except Exception:
                connection.rollback()
                raise
            finally:
                connection.close()
        except psycopg.Error as error:
            raise LakebaseUnavailable("Lakebase operation failed") from error

    def raw(self) -> "LakebaseConnection":
        return LakebaseConnection(self)


class LakebaseConnection:
    """Tiny DB-API compatibility wrapper used by the shared repositories."""

    def __init__(self, database: LakebaseDatabase) -> None:
        self._database = database
        self._context = database.connection()
        self._connection: Any = None

    def __enter__(self) -> "LakebaseConnection":
        self._ensure()
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> bool:
        return self._context.__exit__(exc_type, exc, traceback)

    def execute(self, statement: str, parameters: tuple[object, ...] = ()) -> Any:
        self._ensure()
        try:
            return self._connection.execute(statement.replace("?", "%s"), parameters)
        except Exception as error:
            if getattr(error, "sqlstate", None) == "23505":
                raise sqlite3.IntegrityError(str(error)) from error
            raise

    def commit(self) -> None:
        self._ensure()
        self._connection.commit()

    def rollback(self) -> None:
        self._ensure()
        self._connection.rollback()

    def close(self) -> None:
        self._ensure()
        self._context.__exit__(None, None, None)

    def _ensure(self) -> None:
        if self._connection is None:
            self._connection = self._context.__enter__()
