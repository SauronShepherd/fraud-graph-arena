from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, replace
from typing import Any

from fraud_graph_arena.case_packages.registry import CasePackageRegistry


RECORDS_TABLE = "sda_dev.sandbox.fga_active_genie_records_csv"
RELATIONSHIPS_TABLE = "sda_dev.sandbox.fga_active_genie_relationships_csv"
ACTIVE_PUBLICATIONS_TABLE = "sda_dev.sandbox.fga_active_publications"
SAFE_TABLES = (RECORDS_TABLE, RELATIONSHIPS_TABLE)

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
    r"(?:['\";]|--|/\*|\*/|\bunion\b|\bselect\b|\bdrop\b|\binsert\b|\bupdate\b|\bdelete\b|\bor\s+\d+\s*=\s*\d+)",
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


def _sql_literal(value: str) -> str:
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9_.-]*", value, re.I):
        raise ValueError("fast-path filter is not a closed identifier")
    return "'" + value.replace("'", "''") + "'"


def _qualified(catalog: str, schema: str, object_name: str) -> str:
    for label, value in (("catalog", catalog), ("schema", schema), ("object", object_name)):
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_]*", value):
            raise ValueError(f"{label} is not an approved SQL identifier")
    return f"{catalog}.{schema}.{object_name}"


def _predicate_sql(intent: GenieIntent, alias: str = "source", publication_alias: str = "active") -> str:
    predicates = []
    if intent.case_id:
        predicates.append(f"{alias}.case_id = {_sql_literal(intent.case_id)}")
    if intent.case_version:
        predicates.append(f"{publication_alias}.case_version = {_sql_literal(intent.case_version)}")
    return " AND ".join(predicates) if predicates else "TRUE"


def render_databricks_sql(
    intent: GenieIntent,
    *,
    catalog: str = "sda_dev",
    schema: str = "sandbox",
) -> str:
    """Render only closed fast-path intents as read-only Databricks SQL.

    This is a plan renderer, not a Genie implementation. The caller still owns
    the Databricks SQL connection, publication checks and result normalization.
    """
    if intent.rule_version != FAST_PATH_RULE_VERSION:
        raise ValueError("intent was created by an incompatible fast-path grammar")
    records = _qualified(catalog, schema, "fga_active_genie_records_csv")
    relationships = _qualified(catalog, schema, "fga_active_genie_relationships_csv")
    publications = _qualified(catalog, schema, "fga_active_publications")
    join_records = f"JOIN {publications} AS active ON source._publication_id = active.active_publication_id AND source.case_id = active.case_id"
    predicate = _predicate_sql(intent)

    if intent.subject == "CASES" and intent.operation == "LIST":
        return (
            f"SELECT DISTINCT source.case_id AS case_id, active.case_version AS case_version "
            f"FROM {records} AS source {join_records} WHERE {predicate} "
            "ORDER BY case_id, case_version"
        )

    if intent.operation == "COUNT" and intent.subject in {"RECORDS", "RELATIONSHIPS"}:
        table = records if intent.subject == "RECORDS" else relationships
        count_name = "record_count" if intent.subject == "RECORDS" else "relationship_count"
        return (
            f"SELECT source.case_id AS case_id, active.case_version AS case_version, COUNT(*) AS {count_name} "
            f"FROM {table} AS source {join_records} WHERE {predicate} "
            "GROUP BY source.case_id, active.case_version ORDER BY case_id, case_version"
        )

    if intent.operation == "COUNT" and intent.subject == "RECORDS_AND_RELATIONSHIPS":
        return (
            "WITH record_counts AS ("
            f"SELECT source.case_id AS case_id, active.case_version AS case_version, COUNT(*) AS record_count FROM {records} AS source {join_records} "
            f"WHERE {predicate} GROUP BY source.case_id, active.case_version), "
            "relationship_counts AS ("
            f"SELECT source.case_id AS case_id, active.case_version AS case_version, COUNT(*) AS relationship_count FROM {relationships} AS source {join_records} "
            f"WHERE {predicate} GROUP BY source.case_id, active.case_version) "
            "SELECT COALESCE(record_counts.case_id, relationship_counts.case_id) AS case_id, "
            "COALESCE(record_counts.case_version, relationship_counts.case_version) AS case_version, "
            "COALESCE(record_counts.record_count, 0) AS record_count, "
            "COALESCE(relationship_counts.relationship_count, 0) AS relationship_count "
            "FROM record_counts FULL OUTER JOIN relationship_counts USING (case_id, case_version) "
            "ORDER BY case_id, case_version"
        )

    if intent.operation == "LIST" and intent.subject in {"RECORDS", "RELATIONSHIPS"}:
        table = records if intent.subject == "RECORDS" else relationships
        key = "record_id" if intent.subject == "RECORDS" else "relationship_id"
        columns = (
            "source.case_id AS case_id, active.case_version AS case_version, source.profile_code, source.record_id, "
            "source.record_type, source.record_subtype, source.display_label, source.occurred_at, source.status, "
            "source.safe_summary, source.safe_attributes_json, source.provenance_ref, source.snapshot_version"
            if intent.subject == "RECORDS"
            else "source.case_id AS case_id, active.case_version AS case_version, source.profile_code, source.relationship_id, "
            "source.relationship_family, source.relationship_type, source.source_record_id, source.target_record_id, "
            "source.directed, source.event_time, source.weight, source.supporting_record_ids_json, source.safe_summary, "
            "source.provenance, source.safe_attributes_json, source.snapshot_version"
        )
        return (
            f"SELECT {columns} FROM {table} AS source {join_records} WHERE {predicate} "
            f"ORDER BY source.case_id, active.case_version, source.{key} LIMIT 100"
        )

    raise ValueError("intent is outside the local fast-path SQL contract")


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
        if _has_any(normalized, _OPEN_ENDED_WORDS):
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
            rows = tuple({"case_id": p.case_id, "case_version": p.case_version, "title": p.title} for p in packages)
            return self._completed(
                question,
                "SELECT case_id, case_version, title FROM genie_cases",
                ("case_id", "case_version", "title"),
                rows,
                (),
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
        tables = tuple(
            table
            for table, enabled in (
                (RECORDS_TABLE, include_records),
                (RELATIONSHIPS_TABLE, include_relationships),
            )
            if enabled
        )
        return self._completed(
            question,
            f"SELECT {', '.join(columns)} FROM genie_safe_counts",
            tuple(columns),
            tuple(rows),
            tables,
            intent,
        )

    def _listing(self, question: str, packages, intent: GenieIntent) -> GenieEmulatorResponse:
        table = "relationships" if intent.subject == "RELATIONSHIPS" else "records"
        rows = [row for package in packages for row in self._rows(package, table)]
        key = "relationship_id" if table == "relationships" else "record_id"
        rows.sort(key=lambda row: (row.get("case_id", ""), row.get(key, "")))
        columns = tuple(rows[0].keys()) if rows else ("case_id", "profile_code", "relationship_id" if table == "relationships" else "record_id")
        ref = RELATIONSHIPS_TABLE if table == "relationships" else RECORDS_TABLE
        return self._completed(question, f"SELECT * FROM {ref} LIMIT 100", columns, tuple(rows[:100]), (ref,), intent)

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
