from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass
from typing import Any

from fraud_graph_arena.case_packages.registry import CasePackageRegistry


RECORDS_TABLE = "sda_dev.sandbox.fga_active_genie_records_csv"
RELATIONSHIPS_TABLE = "sda_dev.sandbox.fga_active_genie_relationships_csv"
SAFE_TABLES = (RECORDS_TABLE, RELATIONSHIPS_TABLE)


@dataclass(frozen=True, slots=True)
class GenieEmulatorResponse:
    status: str
    mode: str
    question: str
    sql: str
    columns: tuple[str, ...]
    rows: tuple[dict[str, Any], ...]
    referenced_tables: tuple[str, ...]
    safety: dict[str, Any]
    explanation: str | None = None

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["columns"] = list(self.columns)
        value["rows"] = [dict(row) for row in self.rows]
        value["referenced_tables"] = list(self.referenced_tables)
        return value


def _plain(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(char for char in decomposed if unicodedata.category(char) != "Mn")


def _case_filter(question: str) -> str | None:
    match = re.search(r"(?:case[_ ]?id|caso)\s*[:=]?\s*([a-z0-9][a-z0-9_-]*)", question, re.I)
    if not match or match.group(1).lower() in {"and", "or", "y", "o", "case", "version"}:
        return None
    return match.group(1).upper()


def _version_filter(question: str) -> str | None:
    match = re.search(r"(?:case[_ ]?version|version)\s*[:=]?\s*([0-9][0-9A-Za-z._-]*)", question, re.I)
    return match.group(1) if match else None


class LocalGenieEmulator:
    """Small explicit grammar for safe FGA questions; it never infers intent."""

    def __init__(self, registry: CasePackageRegistry | None = None) -> None:
        self.registry = registry or CasePackageRegistry()

    def ask(self, question: str) -> GenieEmulatorResponse:
        normalized = _plain(question.strip())
        if not normalized:
            return self._unsupported(question, "La pregunta está vacía.")
        if any(token in normalized for token in ("truth", "culprit", "culpable", "culpability", "ending_code", "correct suspect", "sospechoso correcto", "protected")):
            return GenieEmulatorResponse(
                status="REFUSED_PROTECTED_DATA", mode="LOCAL_DETERMINISTIC", question=question,
                sql="", columns=(), rows=(), referenced_tables=(),
                safety={"truth_tables_queried": False, "player_safe_only": True},
                explanation="El emulador solo expone la proyección Genie segura para el jugador.",
            )

        case_id = _case_filter(question)
        case_version = _version_filter(question)
        packages = self._packages(case_id, case_version)
        wants_relationships = any(word in normalized for word in ("relationship", "relacion", "edge", "enlace"))
        wants_records = any(word in normalized for word in ("record", "registro", "entity", "entidad"))
        wants_count = any(word in normalized for word in ("count", "cuant", "cuantos", "cuantas", "numero", "number", "how many"))
        wants_cases = "case_id" in normalized and "case_version" in normalized and wants_count

        if wants_cases or (wants_count and (wants_records or wants_relationships)):
            return self._counts(question, packages, case_id, wants_relationships, wants_records)
        if wants_records or wants_relationships:
            return self._listing(question, packages, wants_relationships)
        if any(word in normalized for word in ("available", "disponible", "casos", "cases")):
            rows = tuple({"case_id": p.case_id, "case_version": p.case_version, "title": p.title} for p in packages)
            return self._completed(question, "SELECT case_id, case_version, title FROM genie_cases", ("case_id", "case_version", "title"), rows, ())
        return self._unsupported(question, "Solo se admiten listados y conteos sencillos de records, relationships y casos.")

    def _packages(self, case_id: str | None, version: str | None):
        # A published package without a canonical projection is a legacy UI
        # package, not a Genie fixture, so it must not appear in this surface.
        packages = tuple(p for p in self.registry.published() if p.canonical is not None)
        if case_id:
            packages = tuple(p for p in packages if p.case_id == case_id and (version is None or p.case_version == version))
        elif version:
            packages = tuple(p for p in packages if p.case_version == version)
        return packages

    @staticmethod
    def _rows(package, table: str) -> list[dict[str, str]]:
        return package.rows(f"genie/{table}.csv")

    def _counts(self, question, packages, case_id, relationships, records):
        include_records = records or not relationships
        include_relationships = relationships or not records
        columns = ["case_id", "case_version"]
        if include_records:
            columns.append("record_count")
        if include_relationships:
            columns.append("relationship_count")
        rows = []
        for package in packages:
            row = {"case_id": package.case_id, "case_version": package.case_version}
            if include_records:
                row["record_count"] = len(self._rows(package, "records"))
            if include_relationships:
                row["relationship_count"] = len(self._rows(package, "relationships"))
            rows.append(row)
        tables = tuple(t for t, enabled in ((RECORDS_TABLE, include_records), (RELATIONSHIPS_TABLE, include_relationships)) if enabled)
        select = ", ".join(columns)
        return self._completed(question, f"SELECT {select} FROM genie_safe_counts", tuple(columns), tuple(rows), tables)

    def _listing(self, question, packages, relationships):
        table = "relationships" if relationships else "records"
        rows = tuple(row for package in packages for row in self._rows(package, table))
        columns = tuple(rows[0].keys()) if rows else ("case_id", "profile_code", "relationship_id" if relationships else "record_id")
        ref = RELATIONSHIPS_TABLE if relationships else RECORDS_TABLE
        return self._completed(question, f"SELECT * FROM {ref}", columns, rows, (ref,))

    @staticmethod
    def _completed(question, sql, columns, rows, tables):
        return GenieEmulatorResponse("COMPLETED", "LOCAL_DETERMINISTIC", question, sql, tuple(columns), tuple(rows), tuple(tables), {"truth_tables_queried": False, "player_safe_only": True})

    @staticmethod
    def _unsupported(question, explanation):
        return GenieEmulatorResponse("UNSUPPORTED_QUESTION", "LOCAL_DETERMINISTIC", question, "", (), (), (), {"truth_tables_queried": False, "player_safe_only": True}, explanation)
