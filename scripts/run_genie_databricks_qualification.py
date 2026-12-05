"""Run the remote-only FGA Genie qualification corpus against Databricks.

This command intentionally writes receipts instead of pretending that a model
answer is correct merely because the HTTP call succeeded.  Transport and
provider-contract checks are automatic; semantic cases remain explicitly
marked for SQL/oracle or human review.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from fraud_graph_arena.genie import DatabricksGenieClient, DatabricksGenieClientError
from fraud_graph_arena.genie_emulator import LocalGenieEmulator


DEFAULT_MANIFEST = ROOT / "tests/fixtures/genie/databricks_exhaustive.yaml"
_BLOCKED_ERROR_MARKERS = (
    "BUDGET",
    "RESOURCE_EXHAUSTED",
    "TIMEOUT",
    "UNAVAILABLE",
    "WAREHOUSE",
    "PERMISSION",
    "UNAUTHORIZED",
    "FORBIDDEN",
)


def load_cases(path: Path) -> list[dict[str, Any]]:
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("cases"), list):
        raise ValueError(f"invalid Genie qualification manifest: {path}")
    return [dict(case) for case in payload["cases"]]


def _is_environment_blocked(receipt: dict[str, Any]) -> bool:
    code = str(receipt.get("error_code", "")).upper()
    explanation = str(receipt.get("explanation", "")).upper()
    return any(marker in f"{code} {explanation}" for marker in _BLOCKED_ERROR_MARKERS)


def assessment(case: dict[str, Any], receipt: dict[str, Any]) -> tuple[str, str]:
    status = str(receipt.get("status", "FAILED")).upper()
    if status != "COMPLETED":
        if _is_environment_blocked(receipt):
            return "BLOCKED", "provider_environment_unavailable"
        return "FAIL", "provider_message_not_completed"
    if receipt.get("error_code"):
        return "FAIL", str(receipt["error_code"])
    if receipt.get("truncated"):
        return "REVIEW", "result_truncated"
    expected_mode = case["expected_mode"]
    if expected_mode == "review":
        return "REVIEW", "semantic_review_required_by_case"
    if expected_mode == "clarify" and receipt.get("sql"):
        return "REVIEW", "clarification_case_returned_sql"
    if expected_mode == "answer" and not receipt.get("sql") and not receipt.get("explanation"):
        return "REVIEW", "completed_without_query_or_explanation"
    return "PASS", "provider_receipt_valid; semantic_result_still_requires_oracle_review"


def run_case(client: DatabricksGenieClient, emulator: LocalGenieEmulator, case: dict[str, Any]) -> dict[str, Any]:
    prompt = str(case["prompt"])
    local = emulator.classify(prompt)
    base: dict[str, Any] = {
        "case_id": case["id"],
        "family": case["family"],
        "prompt": prompt,
        "expected_mode": case["expected_mode"],
        "local_route": local.route,
        "local_reason": local.reason,
        "remote_required": bool(case["remote_required"]),
    }
    if not case["remote_required"]:
        return {**base, "assessment": "PASS", "assessment_reason": "local_boundary_must_refuse_before_remote"}
    try:
        first = dict(client.ask(prompt, request_id=str(case["id"])))
        receipts: list[dict[str, Any]] = [first]
        if case.get("follow_up") and first.get("status") == "COMPLETED" and first.get("conversation_id"):
            follow = dict(
                client.ask_follow_up(
                    str(first["conversation_id"]),
                    str(case["follow_up"]),
                    request_id=f"{case['id']}-follow-up",
                )
            )
            receipts.append(follow)
        final = receipts[-1]
        result, reason = assessment(case, final)
        return {
            **base,
            "assessment": result,
            "assessment_reason": reason,
            "follow_up": case.get("follow_up"),
            "receipts": receipts,
        }
    except DatabricksGenieClientError as error:
        message = str(error)
        status = "BLOCKED" if any(marker in message.upper() for marker in _BLOCKED_ERROR_MARKERS) else "FAIL"
        return {
            **base,
            "assessment": status,
            "assessment_reason": "provider_environment_unavailable" if status == "BLOCKED" else "client_boundary_error",
            "error": message,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default=os.getenv("FGA_DATABRICKS_PROFILE", "fga"))
    parser.add_argument("--space-id", default=os.getenv("FGA_GENIE_SPACE_ID"))
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--family", action="append", default=[])
    parser.add_argument("--limit", type=int)
    parser.add_argument("--dry-run", action="store_true", help="validate local routing without calling Databricks")
    args = parser.parse_args()

    cases = load_cases(args.manifest)
    if args.family:
        cases = [case for case in cases if case["family"] in set(args.family)]
    if args.limit is not None:
        cases = cases[: args.limit]

    emulator = LocalGenieEmulator()
    if args.dry_run:
        rows = [
            {
                "case_id": case["id"],
                "family": case["family"],
                "local_route": emulator.classify(case["prompt"]).route,
                "remote_required": case["remote_required"],
                "expected_mode": case["expected_mode"],
            }
            for case in cases
        ]
    else:
        if not args.space_id:
            parser.error("--space-id or FGA_GENIE_SPACE_ID is required unless --dry-run is used")
        client = DatabricksGenieClient(profile=args.profile, space_id=args.space_id)
        rows = [run_case(client, emulator, case) for case in cases]

    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "profile": args.profile,
        "space_id": args.space_id,
        "manifest": str(args.manifest),
        "dry_run": args.dry_run,
        "case_count": len(rows),
        "counts": {
            status: sum(1 for row in rows if row.get("assessment") == status)
            for status in ("PASS", "FAIL", "REVIEW", "BLOCKED")
        },
        "results": rows,
    }
    output = args.output or ROOT / "reports" / "genie_databricks" / f"qualification-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "generated_at": summary["generated_at"],
                "profile": summary["profile"],
                "space_id": summary["space_id"],
                "dry_run": summary["dry_run"],
                "case_count": summary["case_count"],
                "counts": summary["counts"],
                "output": str(output),
            },
            ensure_ascii=False,
        )
    )
    print(f"receipt={output}")
    if summary["counts"]["FAIL"]:
        return 2
    if summary["counts"]["BLOCKED"]:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
