from __future__ import annotations
import argparse, json, re, subprocess, time
import sys
from pathlib import Path

# Keep the documented `python scripts/qualify_databricks.py` invocation
# usable from the repository root as well as from an installed package.
SRC_ROOT = Path(__file__).resolve().parents[1] / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from fraud_graph_arena.canonical_persistence.registry import PHYSICAL_TARGETS, OPERATIONAL_TARGETS, ACTIVE_VIEW_TARGETS

from fraud_graph_arena.canonical_persistence.operational_registry import columns, ddl, sql_types as operational_sql_types
from fraud_graph_arena.case_data.registry import headers, sql_types
OPERATIONAL_COLUMNS = {table: list(columns(table)) for table in OPERATIONAL_TARGETS}
from fraud_graph_arena.canonical_persistence.registry import expected_topology

SQL_CLI_TIMEOUT_SECONDS = 75
SQL_STATEMENT_TIMEOUT_SECONDS = 180


def api(profile: str, payload: dict) -> dict:
    try:
        result = subprocess.run(["databricks", "api", "post", "/api/2.0/sql/statements", "--profile", profile, "--json", json.dumps(payload)], capture_output=True, text=True, check=True, timeout=SQL_CLI_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"Databricks SQL submission timed out after {SQL_CLI_TIMEOUT_SECONDS}s") from exc
    response = json.loads(result.stdout)
    state = response.get("status", {}).get("state")
    statement_id = response.get("statement_id")
    deadline = time.monotonic() + SQL_STATEMENT_TIMEOUT_SECONDS
    while state in {"PENDING", "RUNNING"} and statement_id and time.monotonic() < deadline:
        time.sleep(1)
        try:
            poll = subprocess.run(["databricks", "api", "get", f"/api/2.0/sql/statements/{statement_id}", "--profile", profile], capture_output=True, text=True, check=True, timeout=SQL_CLI_TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"Databricks SQL polling timed out after {SQL_CLI_TIMEOUT_SECONDS}s") from exc
        response = json.loads(poll.stdout)
        state = response.get("status", {}).get("state")
    return response

def validate_identifier(label: str, value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_-]*", value):
        raise SystemExit(f"invalid {label}: only approved SQL identifier characters are allowed")
    return value

def main() -> int:
    p = argparse.ArgumentParser(); p.add_argument("--profile", default="sda"); p.add_argument("--catalog", default="sda_dev"); p.add_argument("--schema", default="sandbox"); p.add_argument("--warehouse-id", default="e444f39962128242"); p.add_argument("--create", action="store_true"); p.add_argument("--recreate", action="store_true"); p.add_argument("--apply", action="store_true"); p.add_argument("--confirm"); p.add_argument("--report", type=Path); args = p.parse_args()
    validate_identifier("catalog", args.catalog); validate_identifier("schema", args.schema); validate_identifier("warehouse-id", args.warehouse_id)
    if args.recreate and (not args.apply or args.confirm != f"fga_dev:{args.catalog}:{args.schema}"):
        raise SystemExit(f"refusing destructive qualification; require --apply --confirm fga_dev:{args.catalog}:{args.schema}")
    base = {"warehouse_id": args.warehouse_id, "wait_timeout": "30s", "catalog": args.catalog, "schema": args.schema}
    try:
        probe = api(args.profile, {**base, "statement": "SELECT 1 AS capability_probe"})
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or "Databricks SQL capability probe failed").strip()
        report = {"status": "not_qualified", "catalog": args.catalog, "schema": args.schema, "warehouse_id": args.warehouse_id, "capability_probe": "not_run", "reason": "warehouse_unavailable", "error": detail}
        rendered = json.dumps(report, indent=2) + "\n"
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(rendered, encoding="utf-8")
        print(rendered, end=""); return 0
    if probe.get("status", {}).get("state") != "SUCCEEDED": raise SystemExit("Databricks capability probe failed")
    statements = []
    pre_inventory = api(args.profile, {**base, "statement": "SHOW TABLES IN `" + args.catalog + "`.`" + args.schema + "`"})
    pre_names = [row[1] for row in pre_inventory.get("result", {}).get("data_array", [])]
    if args.recreate:
        expected_names = set(expected_topology())
        # The approved disposable namespace is converged by removing only
        # objects discovered inside that namespace; no production fallback exists.
        active_views = set(ACTIVE_VIEW_TARGETS.values())
        for table in sorted(set(pre_names) & active_views):
            api(args.profile, {**base, "statement": f"DROP VIEW IF EXISTS `{table}`"})
        for table in sorted(set(pre_names) & (expected_names - active_views)):
            api(args.profile, {**base, "statement": f"DROP TABLE IF EXISTS `{table}`"})
        for table in sorted(set(pre_names) - expected_names):
            api(args.profile, {**base, "statement": f"DROP TABLE IF EXISTS `{table}`"})
    if args.create:
        view_statements = []
        for table in expected_topology():
            if table in PHYSICAL_TARGETS.values():
                path = next(path for path, target in PHYSICAL_TARGETS.items() if target == table)
                columns = list(zip(headers(path), sql_types(path), strict=True)) + [("_publication_id", "STRING"), ("_load_run_id", "STRING")]
            elif table in OPERATIONAL_TARGETS:
                statements.append(ddl(table)); continue
            elif table in set(ACTIVE_VIEW_TARGETS.values()):
                source = next(target for path, target in PHYSICAL_TARGETS.items() if ACTIVE_VIEW_TARGETS.get(path) == table)
                view_statements.append(f"CREATE OR REPLACE VIEW {table} AS SELECT source.* FROM {source} AS source JOIN fga_active_publications AS active ON source.case_id = active.case_id AND source._publication_id = active.active_publication_id")
                continue
            else:
                continue
            statements.append(f"CREATE TABLE IF NOT EXISTS {table} (\n  " + ",\n  ".join(f"{column} {sql_type}" for column, sql_type in columns) + "\n) USING DELTA")
        statements.extend(view_statements)
        for statement in statements:
            response = api(args.profile, {**base, "statement": statement})
            if response.get("status", {}).get("state") != "SUCCEEDED": raise SystemExit(json.dumps(response))
    inventory = api(args.profile, {**base, "statement": "SHOW TABLES IN `" + args.catalog + "`.`" + args.schema + "`"})
    names = [row[1] for row in inventory.get("result", {}).get("data_array", [])]
    expected = set(expected_topology()); actual = set(names)
    columns_response = api(args.profile, {**base, "statement": f"SELECT table_name, column_name, data_type FROM `{args.catalog}`.information_schema.columns WHERE table_schema = '{args.schema}' ORDER BY table_name, ordinal_position"})
    observed_columns = {}
    for row in columns_response.get("result", {}).get("data_array", []): observed_columns.setdefault(row[0], []).append((row[1], str(row[2]).upper()))
    expected_columns = {table: list(zip(headers(path), sql_types(path), strict=True)) + [("_publication_id", "STRING"), ("_load_run_id", "STRING")] for path, table in PHYSICAL_TARGETS.items()}
    expected_columns.update({ACTIVE_VIEW_TARGETS[path]: expected_columns[target] for path, target in PHYSICAL_TARGETS.items() if path in ACTIVE_VIEW_TARGETS})
    expected_columns.update({table: list(zip(names, operational_sql_types(table), strict=True)) for table, names in OPERATIONAL_COLUMNS.items()})
    def normalize(columns: list[tuple[str, str]] | None) -> list[tuple[str, str]] | None:
        if columns is None:
            return None
        aliases = {"LONG": "BIGINT", "DECIMAL": "DECIMAL"}
        normalized = []
        for name, data_type in columns:
            base = data_type.split(" ", 1)[0].upper()
            if base.startswith("DECIMAL"):
                base = "DECIMAL"
            normalized.append((name, aliases.get(base, base)))
        return normalized
    column_mismatches = sorted(table for table in expected if normalize(observed_columns.get(table)) != normalize(expected_columns.get(table)))
    report = {"status": "pass" if expected == actual and not column_mismatches else "fail", "catalog": args.catalog, "schema": args.schema, "warehouse_id": args.warehouse_id, "capability_probe": "pass", "recreated": args.recreate, "pre_inventory": sorted(pre_names), "expected_count": len(expected), "actual_count": len(actual), "missing": sorted(expected - actual), "extra": sorted(actual - expected), "column_mismatches": column_mismatches}
    rendered = json.dumps(report, indent=2) + "\n"
    if args.report: args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(rendered, encoding="utf-8")
    print(rendered, end=""); return 0 if report["status"] == "pass" else 1
if __name__ == "__main__": raise SystemExit(main())
