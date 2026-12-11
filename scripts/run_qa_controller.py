"""Coordinate parallel local QA domain workers with fail-closed evidence.

The controller is the durable local counterpart of the agent lead: domain
workers inspect disjoint scopes in parallel, while source corrections remain a
reviewed hand-off instead of concurrent edits. It never deploys, contacts a
remote service, or mutates product source automatically.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any, Sequence


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "scripts" / "qa_agent_domains.json"
DEFAULT_REPORT_DIR = Path(os.environ.get("FGA_QA_REPORT_DIR", r"C:\ANGEL\Personal\Articles\FGA"))
EXPECTED_BRANCH = "codex/fga-audit-fixes-20261208"


@dataclass(frozen=True)
class DomainCheck:
    domain_id: str
    label: str
    cwd: str
    write_scope: tuple[str, ...]
    visual_states: tuple[str, ...]
    case_scope: str
    checks: tuple[tuple[str, ...], ...]


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--cycles", type=int, default=1)
    group.add_argument("--forever", action="store_true")
    parser.add_argument("--seed", type=int, default=20261230)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT_DIR)
    parser.add_argument("--domains", nargs="*", help="Run only these manifest domain ids.")
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--timeout", type=float, default=900.0)
    return parser.parse_args(argv)


def load_manifest(path: Path = MANIFEST) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    validate_manifest(payload)
    return payload


def validate_manifest(payload: dict[str, Any]) -> None:
    if payload.get("schema_version") != "fga.qa.agent-domains.v1":
        raise ValueError("unsupported agent-domain manifest schema")
    domains = payload.get("domains")
    if not isinstance(domains, list) or not domains:
        raise ValueError("agent-domain manifest must contain domains")
    ids: set[str] = set()
    scopes: dict[str, str] = {}
    for domain in domains:
        domain_id = domain.get("id")
        if not isinstance(domain_id, str) or not domain_id:
            raise ValueError("every domain needs a non-empty id")
        if domain_id in ids:
            raise ValueError(f"duplicate domain id: {domain_id}")
        ids.add(domain_id)
        cwd = domain.get("cwd", ".")
        if not isinstance(cwd, str) or not cwd:
            raise ValueError(f"domain {domain_id} needs a non-empty cwd")
        resolved_cwd = (ROOT / cwd).resolve()
        try:
            resolved_cwd.relative_to(ROOT)
        except ValueError as error:
            raise ValueError(f"domain {domain_id} cwd escapes checkout: {cwd}") from error
        if not resolved_cwd.is_dir():
            raise ValueError(f"domain {domain_id} cwd does not exist: {cwd}")
        checks = domain.get("checks")
        if not isinstance(checks, list) or not checks or any(not isinstance(command, list) or not command for command in checks):
            raise ValueError(f"domain {domain_id} needs non-empty argv checks")
        for scope in domain.get("write_scope", []):
            owner = scopes.setdefault(scope, domain_id)
            if owner != domain_id:
                raise ValueError(f"write scope overlap: {scope} ({owner}, {domain_id})")


def domain_checks(payload: dict[str, Any], selected: Sequence[str] | None = None) -> list[DomainCheck]:
    selected_ids = set(selected or ())
    domains: list[DomainCheck] = []
    for raw in payload["domains"]:
        if selected_ids and raw["id"] not in selected_ids:
            continue
        domains.append(
            DomainCheck(
                domain_id=raw["id"],
                label=raw["label"],
                cwd=raw.get("cwd", "."),
                write_scope=tuple(raw.get("write_scope", ())),
                visual_states=tuple(raw.get("visual_states", ())),
                case_scope=raw.get("case_scope", "unspecified"),
                checks=tuple(tuple(command) for command in raw["checks"]),
            )
        )
    unknown = selected_ids - {domain.domain_id for domain in domains}
    if unknown:
        raise ValueError(f"unknown domains: {', '.join(sorted(unknown))}")
    return domains


def _normalise_command(command: Sequence[str]) -> list[str]:
    values = list(command)
    if values and values[0] == "python":
        values[0] = sys.executable
    elif values and values[0] == "npm" and os.name == "nt":
        values[0] = "npm.cmd"
    return values


def _run_command(command: Sequence[str], timeout: float, cwd: str = ".") -> dict[str, Any]:
    argv = _normalise_command(command)
    started = time.monotonic()
    command_cwd = (ROOT / cwd).resolve()
    try:
        completed = subprocess.run(
            argv,
            cwd=command_cwd,
            env=os.environ.copy(),
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
        return {
            "argv": argv,
            "cwd": str(command_cwd),
            "exit_code": completed.returncode,
            "verdict": "PASS" if completed.returncode == 0 else "FAIL",
            "stdout_tail": completed.stdout[-4000:],
            "stderr_tail": completed.stderr[-4000:],
            "duration_seconds": round(time.monotonic() - started, 2),
        }
    except subprocess.TimeoutExpired as error:
        return {
            "argv": argv,
            "cwd": str(command_cwd),
            "exit_code": None,
            "verdict": "NO VERIFICADO",
            "stdout_tail": str(error.stdout or "")[-4000:],
            "stderr_tail": str(error.stderr or "")[-4000:],
            "duration_seconds": round(time.monotonic() - started, 2),
            "remediation": "Preserve the timeout, split the check or fix the root cause before rerunning.",
        }


def run_domain(domain: DomainCheck, timeout: float) -> dict[str, Any]:
    started = time.monotonic()
    checks = [_run_command(command, timeout, domain.cwd) for command in domain.checks]
    failed = [check for check in checks if check["verdict"] == "FAIL"]
    unverified = [check for check in checks if check["verdict"] == "NO VERIFICADO"]
    verdict = "FAIL" if failed else "NO VERIFICADO" if unverified else "PASS"
    return {
        "domain_id": domain.domain_id,
        "label": domain.label,
        "cwd": domain.cwd,
        "write_scope": list(domain.write_scope),
        "visual_states": list(domain.visual_states),
        "case_scope": domain.case_scope,
        "verdict": verdict,
        "checks": checks,
        "correction_queue": [
            {
                "status": "OPEN",
                "domain": domain.domain_id,
                "reason": check.get("stderr_tail") or check.get("remediation") or "command failed",
                "evidence": check["argv"],
            }
            for check in [*failed, *unverified]
        ],
        "duration_seconds": round(time.monotonic() - started, 2),
    }


def _git_value(*args: str) -> str:
    completed = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, check=False)
    return completed.stdout.strip()


def preflight() -> dict[str, Any]:
    branch = _git_value("branch", "--show-current")
    head = _git_value("rev-parse", "HEAD")
    divergence = _git_value("rev-list", "--left-right", "--count", "main...HEAD")
    working_tree_status = _git_value("status", "--short")
    return {
        "branch": branch,
        "head": head,
        "main_divergence": divergence,
        "working_tree_status": working_tree_status,
        "working_tree_dirty": bool(working_tree_status),
        "branch_verdict": "PASS" if branch == EXPECTED_BRANCH else "FAIL",
        "policy_check": _run_command(["python", "scripts/validate_no_container_runtime_refs.py"], 120),
    }


def aggregate_verdict(preflight_result: dict[str, Any], results: list[dict[str, Any]]) -> str:
    verdicts = [result["verdict"] for result in results]
    if preflight_result["branch_verdict"] != "PASS" or preflight_result["policy_check"]["verdict"] != "PASS" or "FAIL" in verdicts:
        return "FAIL"
    return "NO VERIFICADO" if "NO VERIFICADO" in verdicts else "PASS"


def run_cycle(args: argparse.Namespace, cycle: int, domains: list[DomainCheck]) -> dict[str, Any]:
    started = time.monotonic()
    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=max(1, args.max_workers), thread_name_prefix="fga-qa-domain") as executor:
        futures = {executor.submit(run_domain, domain, args.timeout): domain.domain_id for domain in domains}
        for future in as_completed(futures):
            results.append(future.result())
    results.sort(key=lambda result: result["domain_id"])
    preflight_result = preflight()
    overall = aggregate_verdict(preflight_result, results)
    return {
        "schema_version": "fga.qa.agent-controller-cycle.v1",
        "timestamp": datetime.now().astimezone().isoformat(),
        "cycle": cycle,
        "seed": args.seed + cycle - 1,
        "controller": "local-domain-controller",
        "parallel_workers": max(1, args.max_workers),
        "preflight": preflight_result,
        "domains": results,
        "correction_queue": [item for result in results for item in result["correction_queue"]],
        "verdict": overall,
        "visual_verdict": "NO VERIFICADO",
        "visual_gate": "Open the unique Test Center snapshots and add their hashes before assigning PASS.",
        "duration_seconds": round(time.monotonic() - started, 2),
    }


def report_path(report_dir: Path, cycle: int, seed: int) -> Path:
    stamp = datetime.now().astimezone().strftime("%Y-%m-%dT%H-%M-%S")
    return report_dir / f"QA_AGENT_CONTROLLER_{stamp}_cycle-{cycle:04d}_seed-{seed}.json"


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.forever and args.cycles < 1:
        raise SystemExit("--cycles must be at least 1")
    if args.max_workers < 1:
        raise SystemExit("--max-workers must be at least 1")
    payload = load_manifest(args.manifest)
    domains = domain_checks(payload, args.domains)
    args.report_dir.mkdir(parents=True, exist_ok=True)
    cycle = 1
    failures = 0
    try:
        while args.forever or cycle <= args.cycles:
            result = run_cycle(args, cycle, domains)
            path = report_path(args.report_dir, cycle, result["seed"])
            path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            with (args.report_dir / "REGISTRO_QA_AGENT_CONTROLLER.jsonl").open("a", encoding="utf-8") as handle:
                handle.write(json.dumps({"report": str(path), "verdict": result["verdict"], "cycle": cycle, "seed": result["seed"]}, ensure_ascii=False) + "\n")
            print(json.dumps({"report": str(path), "verdict": result["verdict"], "cycle": cycle, "seed": result["seed"]}, ensure_ascii=False), flush=True)
            if result["verdict"] != "PASS":
                failures += 1
            cycle += 1
    except KeyboardInterrupt:
        print("agent controller interrupted; prior reports remain recorded", flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
