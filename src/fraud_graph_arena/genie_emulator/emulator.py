from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, replace
from typing import Any

from fraud_graph_arena.case_packages.registry import CasePackageRegistry


LOCAL_FAST_PATH = "LOCAL_FAST_PATH"
DATABRICKS_FAST_PATH = "DATABRICKS_FAST_PATH"
LIVE_GENIE_REQUIRED = "LIVE_GENIE_REQUIRED"
REFUSED_PROTECTED_DATA = "REFUSED_PROTECTED_DATA"
FAST_PATH_RULE_VERSION = "fga17-genie-in-my-local-v1"

_RECORD_WORDS = (
    "record", "records", "registro", "registros", "entity", "entities", "entidad", "entidades",
    "item", "items", "entry", "entries", "event", "events", "observation", "observations",
    "evidence", "transaction", "transactions", "document", "documents", "row", "rows", "fact", "facts",
)
_RELATIONSHIP_WORDS = (
    "relationship", "relationships", "relation", "relations", "relacion", "relaciones", "edge", "edges",
    "link", "links", "connection", "connections", "association", "associations", "enlace", "enlaces",
)
_CASE_WORDS = ("case", "cases", "caso", "casos")
_COUNT_WORDS = (
    "count", "counts", "cuant", "cuantos", "cuantas", "numero", "number", "numbers", "how many",
    "total", "totals", "quantity", "quantities", "amount", "amounts", "tally",
)
_LIST_WORDS = (
    "list", "lists", "listar", "show", "shows", "show me", "muestra", "mostrar", "display", "displays",
    "get", "retrieve", "fetch", "return", "provide", "give me", "enumerate", "view", "see", "which",
    "what are", "available", "disponible", "disponibles",
)
_OPEN_ENDED_WORDS = (
    "why", "por que", "porque", "explain", "explica", "predict", "predice", "forecast", "forecasting",
    "graph projection", "proyeccion de grafo", "path", "camino", "connected", "conectado", "similar",
    "similaridad", "who", "quien", "cual", "what does", "que significa", "find", "buscar",
)
_PROTECTED_WORDS = (
    "truth", "verdad", "culprit", "culpable", "culpability", "ending_code", "correct suspect",
    "sospechoso correcto", "protected", "answer key", "clave de respuestas", "forbidden conclusion",
    "conclusion prohibida",
)
_SQLISH_PATTERN = re.compile(
    r"(?:['\";]|--|/\*|\*/|\bunion\b|\bselect\b|\bdrop\b|\binsert\b|\bupdate\b|\bdelete\b|\b(?:or|and)\s+\d+\s*=\s*\d+)",
    re.I,
)


@dataclass(frozen=True, slots=True)
class GenieIntent:
    """Small provider-neutral intent understood by the local fast path."""

    operation: str
    subject: str
    case_id: str | None = None
    case_version: str | None = None
    rule_version: str = FAST_PATH_RULE_VERSION

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class GenieFastPathDecision:
    route: str
    question: str
    normalized_question: str
    intent: GenieIntent | None
    reason: str

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["intent"] = self.intent.to_dict() if self.intent else None
        return value


@dataclass(frozen=True, slots=True)
class DatabricksFastPathPlan:
    """A safe SQL plan that a governed Databricks caller may execute."""

    status: str
    route: str
    question: str
    sql: str
    reason: str
    intent: GenieIntent | None

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["intent"] = self.intent.to_dict() if self.intent else None
        return value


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
    route: str = LOCAL_FAST_PATH
    intent: GenieIntent | None = None

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["columns"] = list(self.columns)
        value["rows"] = [dict(row) for row in self.rows]
        value["referenced_tables"] = list(self.referenced_tables)
        value["intent"] = self.intent.to_dict() if self.intent else None
        return value


def _plain(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    without_marks = "".join(char for char in decomposed if unicodedata.category(char) != "Mn")
    return re.sub(r"\s+", " ", without_marks).strip()


def _has_word(text: str, phrase: str) -> bool:
    return bool(re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", text))


def _has_any(text: str, phrases: tuple[str, ...]) -> bool:
    return any(_has_word(text, phrase) for phrase in phrases)


def _extract_case_id(normalized: str) -> str | None:
    match = re.search(r"(?:case(?:[_ ]?id)?\b|caso(?:[_ ]?id)?\b)\s*[:=]?\s*([a-z0-9][a-z0-9_-]*)", normalized)
    if not match or match.group(1) in {"and", "or", "y", "o", "case", "version"}:
        return None
    return match.group(1).upper()


def _extract_case_version(normalized: str) -> str | None:
    match = re.search(r"(?:case[_ ]?version|version)\s*[:=]?\s*([0-9][0-9a-z._-]*)", normalized)
    return match.group(1) if match else None


def render_databricks_sql(
    intent: GenieIntent,
    *,
    catalog: str = "sda_dev",
    schema: str = "sandbox",
) -> str:
    """Return the provider-neutral SQL for a Databricks-compatible target.

    ``catalog`` and ``schema`` remain accepted for source compatibility with
    the first FGA-17 helper.  Namespace binding belongs to the injected
    warehouse adapter; this function must not create a second, engine-specific
    SQL contract.
    """
    del catalog, schema
    # Import lazily to avoid the dependency cycle: the canonical SQL module
    # imports ``GenieIntent`` from this emulator module.
    from fraud_graph_arena.genie.contract import ExecutionTarget
    from fraud_graph_arena.genie.sql import render_sql

    return render_sql(intent, dialect=ExecutionTarget.DATABRICKS_SQL).sql


def _canonical_statement(intent: GenieIntent):
    """Resolve the shared SQL contract without making the emulator depend on a driver."""
    from fraud_graph_arena.genie.contract import ExecutionTarget
    from fraud_graph_arena.genie.sql import render_sql

    return render_sql(intent, dialect=ExecutionTarget.LOCAL)


class LocalGenieEmulator:
    """Deterministic local fast path for a deliberately small safe FGA grammar."""

    def __init__(self, registry: CasePackageRegistry | None = None) -> None:
        self.registry = registry or CasePackageRegistry()

    def classify(self, question: str) -> GenieFastPathDecision:
        normalized = _plain(question)
        if not normalized:
            return GenieFastPathDecision(LIVE_GENIE_REQUIRED, question, normalized, None, "empty_question")
        if _has_any(normalized, _PROTECTED_WORDS):
            return GenieFastPathDecision(REFUSED_PROTECTED_DATA, question, normalized, None, "protected_truth_or_answer_key")
        if _SQLISH_PATTERN.search(normalized):
            return GenieFastPathDecision(LIVE_GENIE_REQUIRED, question, normalized, None, "sql_like_or_quoted_input")

        records = _has_any(normalized, _RECORD_WORDS)
        relationships = _has_any(normalized, _RELATIONSHIP_WORDS)
        extracted_case_id = _extract_case_id(normalized)
        extracted_case_version = _extract_case_version(normalized)
        # “case X” and “case version Y” are filters on records/relationships,
        # not a request to list the cases themselves.  This distinction keeps
        # the grammar small while avoiding the classic ``cases`` false match.
        cases = _has_any(normalized, _CASE_WORDS) and not (
            (records or relationships) and (extracted_case_id or extracted_case_version)
        )
        counting = _has_any(normalized, _COUNT_WORDS)
        listing = _has_any(normalized, _LIST_WORDS)
        explicit_both = records and relationships and (" and " in normalized or " y " in normalized)
        # The Academy tutorial deliberately teaches this bounded query:
        # “Show the records connected to the 120 BSC shortage.”  “connected”
        # is normally an open-ended graph/semantic cue, but in combination
        # with an explicit record listing it is a safe, deterministic request.
        guided_record_listing = records and listing and _has_word(normalized, "connected")
        if _has_any(normalized, _OPEN_ENDED_WORDS) and not guided_record_listing:
            return GenieFastPathDecision(LIVE_GENIE_REQUIRED, question, normalized, None, "open_ended_or_analytical_question")
        if _has_word(normalized, "unavailable"):
            return GenieFastPathDecision(LIVE_GENIE_REQUIRED, question, normalized, None, "unavailable_surface_is_not_a_listing")
        if cases and (records or relationships):
            if not (counting and explicit_both):
                return GenieFastPathDecision(LIVE_GENIE_REQUIRED, question, normalized, None, "mixed_subjects_are_not_unambiguous")
        if records and relationships and not explicit_both:
            return GenieFastPathDecision(LIVE_GENIE_REQUIRED, question, normalized, None, "two_subjects_without_explicit_conjunction")
        if not (records or relationships or cases):
            return GenieFastPathDecision(LIVE_GENIE_REQUIRED, question, normalized, None, "no_supported_subject")
        if not counting and not listing:
            return GenieFastPathDecision(LIVE_GENIE_REQUIRED, question, normalized, None, "no_supported_operation")

        operation = "COUNT" if counting else "LIST"
        if cases and not records and not relationships:
            subject = "CASES"
        elif records and relationships:
            if operation != "COUNT":
                return GenieFastPathDecision(LIVE_GENIE_REQUIRED, question, normalized, None, "listing_two_subjects_is_not_supported")
            subject = "RECORDS_AND_RELATIONSHIPS"
        elif records:
            subject = "RECORDS"
        else:
            subject = "RELATIONSHIPS"

        intent = GenieIntent(
            operation=operation,
            subject=subject,
            case_id=extracted_case_id,
            case_version=extracted_case_version,
        )
        return GenieFastPathDecision(LOCAL_FAST_PATH, question, normalized, intent, "closed_read_only_grammar_match")

    def ask(
        self,
        question: str,
        *,
        case_id: str | None = None,
        case_version: str | None = None,
    ) -> GenieEmulatorResponse:
        decision = self.classify(question)
        if decision.route == REFUSED_PROTECTED_DATA:
            return GenieEmulatorResponse(
                status=REFUSED_PROTECTED_DATA,
                mode="LOCAL_DETERMINISTIC",
                question=question,
                sql="",
                columns=(),
                rows=(),
                referenced_tables=(),
                safety={"truth_tables_queried": False, "player_safe_only": True},
                explanation="El fast path solo expone la proyección Genie segura para el jugador.",
                route=decision.route,
            )
        if decision.route != LOCAL_FAST_PATH or decision.intent is None:
            return self._unsupported(
                question,
                "La orden no pertenece al subconjunto determinista. Debe enviarse a Genie real o rechazarse por su capa superior.",
                route=decision.route,
            )

        intent = decision.intent
        if case_id or case_version:
            intent = replace(
                intent,
                case_id=intent.case_id or (case_id.strip().upper() if case_id else None),
                case_version=intent.case_version or (case_version.strip() if case_version else None),
            )
        packages = self._packages(intent.case_id, intent.case_version)
        if intent.operation == "COUNT":
            return self._counts(question, packages, intent)
        if intent.subject == "CASES":
            statement = _canonical_statement(intent)
            rows = tuple({"case_id": p.case_id, "case_version": p.case_version} for p in packages)
            return self._completed(
                question,
                statement.sql,
                ("case_id", "case_version"),
                rows,
                statement.referenced_tables,
                intent,
            )
        return self._listing(question, packages, intent)

    def databricks_sql(self, question: str, *, catalog: str = "sda_dev", schema: str = "sandbox") -> str:
        """Return a safe fast-path statement or fail closed before Genie routing."""
        plan = self.databricks_plan(question, catalog=catalog, schema=schema)
        if plan.route != DATABRICKS_FAST_PATH:
            raise ValueError(f"question is not eligible for the Databricks fast path: {plan.reason}")
        return plan.sql

    def databricks_plan(
        self,
        question: str,
        *,
        catalog: str = "sda_dev",
        schema: str = "sandbox",
    ) -> DatabricksFastPathPlan:
        """Build a governed SQL plan without opening a Databricks connection.

        The caller may pass ``plan.sql`` to its existing read-only warehouse
        adapter. Unsupported questions never produce SQL, so the caller can
        forward them to real Genie instead.
        """
        decision = self.classify(question)
        if decision.route != LOCAL_FAST_PATH or decision.intent is None:
            status = "REFUSED" if decision.route == REFUSED_PROTECTED_DATA else "DEFERRED"
            return DatabricksFastPathPlan(status, decision.route, question, "", decision.reason, None)
        return DatabricksFastPathPlan(
            "READY",
            DATABRICKS_FAST_PATH,
            question,
            render_databricks_sql(decision.intent, catalog=catalog, schema=schema),
            decision.reason,
            decision.intent,
        )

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

    def _counts(self, question: str, packages, intent: GenieIntent) -> GenieEmulatorResponse:
        include_records = intent.subject in {"RECORDS", "RECORDS_AND_RELATIONSHIPS"}
        include_relationships = intent.subject in {"RELATIONSHIPS", "RECORDS_AND_RELATIONSHIPS"}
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
        statement = _canonical_statement(intent)
        return self._completed(
            question,
            statement.sql,
            tuple(columns),
            tuple(rows),
            statement.referenced_tables,
            intent,
        )

    def _listing(self, question: str, packages, intent: GenieIntent) -> GenieEmulatorResponse:
        table = "relationships" if intent.subject == "RELATIONSHIPS" else "records"
        rows = [self._project_row(package, row, table) for package in packages for row in self._rows(package, table)]
        key = "relationship_id" if table == "relationships" else "record_id"
        rows.sort(key=lambda row: (row.get("case_id", ""), row.get(key, "")))
        columns = (
            ("case_id", "case_version", "profile_code", "record_id", "record_type", "record_subtype", "display_label", "occurred_at", "status", "safe_summary", "safe_attributes_json", "provenance_ref", "snapshot_version")
            if table == "records"
            else ("case_id", "case_version", "profile_code", "relationship_id", "relationship_family", "relationship_type", "source_record_id", "target_record_id", "directed", "event_time", "weight", "supporting_record_ids_json", "safe_summary", "provenance", "safe_attributes_json", "snapshot_version")
        )
        statement = _canonical_statement(intent)
        return self._completed(question, statement.sql, columns, tuple(rows[:100]), statement.referenced_tables, intent)

    @staticmethod
    def _project_row(package, row: dict[str, str], table: str) -> dict[str, str | None]:
        common = {"case_id": package.case_id, "case_version": package.case_version}
        if table == "records":
            return {
                **common,
                "profile_code": row.get("profile_code"),
                "record_id": row.get("record_id"),
                "record_type": row.get("record_type"),
                "record_subtype": row.get("record_subtype"),
                "display_label": row.get("display_label"),
                "occurred_at": row.get("occurred_at"),
                "status": row.get("status"),
                "safe_summary": row.get("safe_summary"),
                "safe_attributes_json": row.get("safe_attributes_json"),
                "provenance_ref": row.get("provenance_ref"),
                "snapshot_version": row.get("snapshot_version"),
            }
        return {
            **common,
            "profile_code": row.get("profile_code"),
            "relationship_id": row.get("relationship_id"),
            "relationship_family": row.get("relationship_family"),
            "relationship_type": row.get("relationship_type"),
            "source_record_id": row.get("source_record_id"),
            "target_record_id": row.get("target_record_id"),
            "directed": row.get("directed"),
            "event_time": row.get("event_time"),
            "weight": row.get("weight"),
            "supporting_record_ids_json": row.get("supporting_record_ids_json"),
            "safe_summary": row.get("safe_summary"),
            "provenance": row.get("provenance"),
            "safe_attributes_json": row.get("safe_attributes_json"),
            "snapshot_version": row.get("snapshot_version"),
        }

    @staticmethod
    def _completed(question, sql, columns, rows, tables, intent):
        return GenieEmulatorResponse(
            "COMPLETED",
            "LOCAL_DETERMINISTIC",
            question,
            sql,
            tuple(columns),
            tuple(rows),
            tuple(tables),
            {"truth_tables_queried": False, "player_safe_only": True},
            route=LOCAL_FAST_PATH,
            intent=intent,
        )

    @staticmethod
    def _unsupported(question, explanation, *, route=LIVE_GENIE_REQUIRED):
        return GenieEmulatorResponse(
            "UNSUPPORTED_QUESTION",
            "LOCAL_DETERMINISTIC",
            question,
            "",
            (),
            (),
            (),
            {"truth_tables_queried": False, "player_safe_only": True},
            explanation,
            route=route,
        )
