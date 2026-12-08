from __future__ import annotations

from typing import Any

from fraud_graph_arena.genie_emulator.emulator import FAST_PATH_RULE_VERSION, GenieIntent

from .contract import ExecutionTarget, SqlStatement


CANONICAL_SQL_DIALECT = "CANONICAL_SQL"
_LOGICAL_VIEWS = {
    "records": "genie_records",
    "relationships": "genie_relationships",
    "publications": "genie_publications",
}
_SUPPORTED_TARGETS = {
    ExecutionTarget.AUTO,
    ExecutionTarget.LOCAL,
    ExecutionTarget.LAKEBASE,
    ExecutionTarget.DATABRICKS_SQL,
    ExecutionTarget.GENIE,
}


def _predicate(intent: GenieIntent) -> tuple[str, dict[str, Any]]:
    values: list[str] = []
    parameters: dict[str, Any] = {}
    if intent.case_id:
        values.append("source.case_id = :case_id")
        parameters["case_id"] = intent.case_id
    if intent.case_version:
        values.append("active.case_version = :case_version")
        parameters["case_version"] = intent.case_version
    return (" AND ".join(values) if values else "TRUE"), parameters


def render_canonical_sql(intent: GenieIntent, *, schema: str = "") -> SqlStatement:
    if intent.rule_version != FAST_PATH_RULE_VERSION:
        raise ValueError("intent was created by an incompatible fast-path grammar")
    namespace = f"{schema.strip()}." if schema.strip() else ""
    records = f"{namespace}{_LOGICAL_VIEWS['records']}"
    relationships = f"{namespace}{_LOGICAL_VIEWS['relationships']}"
    publications = f"{namespace}{_LOGICAL_VIEWS['publications']}"
    join_records = (
        f"JOIN {publications} AS active "
        "ON source._publication_id = active.active_publication_id "
        "AND source.case_id = active.case_id"
    )
    predicate, parameters = _predicate(intent)

    if intent.subject == "CASES" and intent.operation == "LIST":
        statement = (
            "SELECT DISTINCT source.case_id AS case_id, active.case_version AS case_version "
            f"FROM {records} AS source {join_records} WHERE {predicate} "
            "ORDER BY case_id, case_version"
        )
        return SqlStatement(CANONICAL_SQL_DIALECT, statement, parameters, (records, publications))

    if intent.operation == "COUNT" and intent.subject in {"RECORDS", "RELATIONSHIPS"}:
        table = records if intent.subject == "RECORDS" else relationships
        count_name = "record_count" if intent.subject == "RECORDS" else "relationship_count"
        statement = (
            f"SELECT source.case_id AS case_id, active.case_version AS case_version, COUNT(*) AS {count_name} "
            f"FROM {table} AS source {join_records} WHERE {predicate} "
            "GROUP BY source.case_id, active.case_version ORDER BY case_id, case_version"
        )
        return SqlStatement(CANONICAL_SQL_DIALECT, statement, parameters, (table, publications))

    if intent.operation == "COUNT" and intent.subject == "RECORDS_AND_RELATIONSHIPS":
        statement = (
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
        return SqlStatement(CANONICAL_SQL_DIALECT, statement, parameters, (records, relationships, publications))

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
        statement = (
            f"SELECT {columns} FROM {table} AS source {join_records} WHERE {predicate} "
            f"ORDER BY source.case_id, active.case_version, source.{key} LIMIT 100"
        )
        return SqlStatement(CANONICAL_SQL_DIALECT, statement, parameters, (table, publications))

    raise ValueError("intent is outside the local fast-path SQL contract")


def render_sql(
    intent: GenieIntent,
    *,
    dialect: ExecutionTarget | str,
    catalog: str = "sda_dev",
    schema: str = "sandbox",
) -> SqlStatement:
    """Return the same canonical statement for every supported target.

    Catalog and schema remain accepted for migration compatibility. They are
    configured by the driver/session adapter and never interpolated into the
    public statement.
    """
    del catalog
    try:
        target = dialect if isinstance(dialect, ExecutionTarget) else ExecutionTarget(str(dialect).upper())
    except ValueError as error:
        raise ValueError(f"unsupported SQL target: {dialect}") from error
    if target not in _SUPPORTED_TARGETS:
        raise ValueError(f"intent cannot be rendered for {target}")
    # The public fast-path contract remains schema-neutral for the default
    # migration schema, while an explicitly selected dedicated Lakebase
    # schema must qualify its read model.
    effective_schema = schema.strip() if target == ExecutionTarget.LAKEBASE and schema.strip() not in {"", "sandbox"} else ""
    return render_canonical_sql(intent, schema=effective_schema)
