"""Validate a local Fraud Graph Arena Test Center/player-engine run.

This is deliberately an evidence gate, not a mutating fixer.  It fails closed
when a run is incomplete, malformed, visually under-specified, or contains a
selection-screen capture.  The human/agent remediation loop can then correct
the source and rerun the gate without weakening assertions.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "apps" / "web" / "player-engine" / "cases.json"
MIN_SCREENSHOT_BYTES = 12_000
SELECTION_STEP_RE = re.compile(r"path|case.?selection|select.?path|select.?case", re.IGNORECASE)
SELECTION_URL_RE = re.compile(r"/(?:paths|case-selection)(?:/|$)", re.IGNORECASE)


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def _png_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def _comic_dark_state(path: Path) -> tuple[float, float] | None:
    """Return mean luminance and near-black fraction for a comic checkpoint."""
    try:
        with Image.open(path) as image:
            sample = image.convert("L")
            sample.thumbnail((120, 75))
            get_flattened_data = getattr(sample, "get_flattened_data", None)
            pixels = list(get_flattened_data() if callable(get_flattened_data) else sample.getdata())
    except (OSError, ValueError):
        return None
    if not pixels:
        return None
    return sum(pixels) / len(pixels), sum(pixel < 16 for pixel in pixels) / len(pixels)


def _resolution_comic_dark_state(path: Path) -> tuple[float, float] | None:
    """Return luminance for the closing-comic region of a resolution receipt."""
    try:
        with Image.open(path) as image:
            sample = image.convert("L")
            width, height = sample.size
            sample = sample.crop((int(width * 0.10), int(height * 0.38), int(width * 0.90), int(height * 0.93)))
            sample.thumbnail((120, 75))
            get_flattened_data = getattr(sample, "get_flattened_data", None)
            pixels = list(get_flattened_data() if callable(get_flattened_data) else sample.getdata())
    except (OSError, ValueError):
        return None
    if not pixels:
        return None
    return sum(pixels) / len(pixels), sum(pixel < 16 for pixel in pixels) / len(pixels)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _timestamp(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _load_jsonl(path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    records: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        findings.append({"id": "run-log-readable", "severity": "error", "message": str(error), "evidence": str(path)})
        return records, findings
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as error:
            findings.append({
                "id": "jsonl-parse",
                "severity": "error",
                "message": f"invalid JSONL at line {line_number}: {error.msg}",
                "evidence": f"{path}:{line_number}",
            })
            continue
        if not isinstance(value, dict):
            findings.append({"id": "record-shape", "severity": "error", "message": "JSONL record is not an object", "evidence": f"{path}:{line_number}"})
            continue
        value["_line"] = line_number
        records.append(value)
    return records, findings


def _check(name: str, verdict: str, message: str, evidence: Iterable[str] = ()) -> dict[str, Any]:
    return {"name": name, "verdict": verdict, "message": message, "evidence": list(evidence)}


def _finding(finding_id: str, message: str, evidence: Iterable[str], remediation: str) -> dict[str, Any]:
    return {"id": finding_id, "severity": "error", "message": message, "evidence": list(evidence), "remediation": remediation}


def _case_catalog(path: Path) -> list[dict[str, Any]]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    return value if isinstance(value, list) else []


def _context_for_step(records: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    context: dict[int, dict[str, Any]] = {}
    for record in records:
        if record.get("phase") == "step" and record.get("source") == "scenario" and record.get("action") != "capture_screenshot":
            step = record.get("step")
            if isinstance(step, int):
                context.setdefault(step, record)
    return context


def _screen_name(url: str, context: dict[str, Any]) -> str:
    if "/board" in url:
        return "board"
    if "/resolution" in url or context.get("target") == "resolution":
        return "resolution"
    if "/intro" in url or context.get("action") == "play_comic":
        return "comic"
    if "comic" in str(context.get("screen", "")).casefold():
        return "comic"
    if "/paths" in url or "case_" in str(context.get("target", "")):
        return "selection"
    if url.endswith("/") or not url:
        return "launch"
    return "other"


def validate_run(run_log: Path, *, root: Path = ROOT, catalog_path: Path = DEFAULT_CATALOG, expect_all: bool = False, max_screenshots: int = 10) -> dict[str, Any]:
    run_log = run_log if run_log.is_absolute() else (root / run_log)
    catalog_path = catalog_path if catalog_path.is_absolute() else (root / catalog_path)
    checks: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    if not run_log.is_file():
        return {
            "schema_version": "fga.qa.player-engine.v1",
            "verdict": "NO VERIFICADO",
            "run_log": _relative(run_log, root),
            "checks": [_check("run-log-present", "NO VERIFICADO", "No current Test Center run log was provided.", [str(run_log)])],
            "findings": [{"id": "run-log-present", "severity": "warning", "message": "Run log is missing; no gameplay claim can be made.", "evidence": [str(run_log)]}],
            "screenshots": [],
        }

    records, parse_findings = _load_jsonl(run_log)
    findings.extend(parse_findings)
    if parse_findings:
        checks.append(_check("jsonl-parse", "FAIL", "The run log contains malformed or non-object records.", [f"{run_log}:{item.get('evidence', '')}" for item in parse_findings]))
    else:
        checks.append(_check("jsonl-parse", "PASS", f"Parsed {len(records)} JSONL records.", [f"{run_log}:1-{max(1, len(records))}"]))
    if not records:
        checks.append(_check("run-has-records", "NO VERIFICADO", "The run log has no usable records.", [str(run_log)]))
        return {
            "schema_version": "fga.qa.player-engine.v1",
            "verdict": "NO VERIFICADO",
            "run_log": _relative(run_log, root),
            "checks": checks,
            "findings": findings,
            "screenshots": [],
        }

    sequences = [record.get("sequence") for record in records]
    expected_sequences = list(range(1, len(records) + 1))
    if sequences != expected_sequences:
        message = "Event sequence is not contiguous and monotonic from 1."
        findings.append(_finding("sequence-integrity", message, [f"{run_log}:{record.get('_line')}" for record in records if record.get("sequence") not in expected_sequences[: max(0, len(records))]][:5], "Preserve the engine event append order and rerun the scenario."))
        checks.append(_check("sequence-integrity", "FAIL", message, [_relative(run_log, root)]))
    else:
        checks.append(_check("sequence-integrity", "PASS", "Event sequence is contiguous and monotonic.", [_relative(run_log, root)]))

    timestamps = [_timestamp(record.get("timestamp")) for record in records]
    if all(timestamp is not None for timestamp in timestamps) and all(left <= right for left, right in zip(timestamps, timestamps[1:])):
        checks.append(_check("timestamp-order", "PASS", "Event timestamps are parseable and monotonic.", [_relative(run_log, root)]))
    else:
        findings.append(_finding("timestamp-order", "Event timestamps are missing, malformed, or out of order.", [_relative(run_log, root)], "Fix event timestamp emission before relying on timing evidence."))
        checks.append(_check("timestamp-order", "FAIL", "Timestamp ordering is not trustworthy.", [_relative(run_log, root)]))

    failures = [record for record in records if record.get("status") == "failed"]
    completed = [record for record in records if record.get("action") == "scenario_complete" and record.get("status") == "completed"]
    if failures:
        findings.append(_finding("scenario-failures", f"Found {len(failures)} failed engine/step event(s).", [f"{run_log}:{record.get('_line')}" for record in failures[:10]], "Reproduce the first failed movement, correct its root cause, and rerun the affected regression."))
        checks.append(_check("scenario-completion", "FAIL", "The scenario contains failed events.", [f"{run_log}:{record.get('_line')}" for record in failures[:10]]))
    elif not completed or records[-1].get("action") != "scenario_complete":
        findings.append(_finding("scenario-completion", "The run did not end with a completed scenario_complete event.", [_relative(run_log, root)], "Run the Test Center scenario to completion; do not treat a paused or truncated log as PASS."))
        checks.append(_check("scenario-completion", "FAIL", "No trustworthy completed scenario boundary was found.", [_relative(run_log, root)]))
    else:
        checks.append(_check("scenario-completion", "PASS", "The final event is a completed scenario_complete.", [f"{run_log}:{records[-1].get('_line')}"]))

    scenario_records = [record for record in records if record.get("phase") == "step" and record.get("source") == "scenario"]
    by_step: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for record in scenario_records:
        if isinstance(record.get("step"), int):
            by_step[record["step"]].append(record)
    step_numbers = sorted(by_step)
    lifecycle_errors: list[str] = []
    if step_numbers and step_numbers != list(range(1, step_numbers[-1] + 1)):
        lifecycle_errors.append(f"scenario steps have gaps: {step_numbers}")
    for step, events in by_step.items():
        states = [event.get("status") for event in events]
        if "running" not in states or "passed" not in states:
            lifecycle_errors.append(f"step {step} does not have running+passed lifecycle: {states}")
    if lifecycle_errors:
        findings.append(_finding("step-lifecycle", "; ".join(lifecycle_errors), [_relative(run_log, root)], "Keep every scenario movement observable with running and passed events; fix the first missing transition."))
        checks.append(_check("step-lifecycle", "FAIL", "One or more scenario movements are incomplete.", [_relative(run_log, root)]))
    else:
        checks.append(_check("step-lifecycle", "PASS", f"Validated {len(step_numbers)} scenario movement lifecycles.", [_relative(run_log, root)]))

    catalog = _case_catalog(catalog_path)
    catalog_by_id = {str(item.get("id")): item for item in catalog if item.get("id")}
    case_ids = sorted({str(record.get("caseId")) for record in records if record.get("action") == "mark" and record.get("caseId")})
    if not case_ids:
        case_ids = sorted({str(record.get("caseId")) for record in scenario_records if record.get("caseId")})
    paths = sorted({str(catalog_by_id[case_id].get("pathKey")) for case_id in case_ids if case_id in catalog_by_id})
    coverage_message = f"Observed {len(case_ids)} case(s) across {len(paths)} path(s): {', '.join(case_ids)}."
    if not case_ids:
        findings.append(_finding("case-coverage", "No case identity was recorded in the run.", [_relative(run_log, root)], "Start the engine with a catalog case and preserve caseId on every scenario movement."))
        checks.append(_check("case-coverage", "NO VERIFICADO", "Case coverage cannot be established.", [_relative(run_log, root)]))
    elif expect_all and set(case_ids) != set(catalog_by_id):
        missing = sorted(set(catalog_by_id) - set(case_ids))
        findings.append(_finding("case-coverage", f"The all-cases run missed: {', '.join(missing)}.", [_relative(run_log, root)], "Run --all from a clean session and keep every catalog case in the scenario."))
        checks.append(_check("case-coverage", "FAIL", coverage_message, [_relative(run_log, root)]))
    elif expect_all and len(paths) < 4:
        findings.append(_finding("path-coverage", f"The all-cases run covered only {len(paths)} path(s).", [_relative(run_log, root)], "Ensure the four catalogue paths are included in the Test Center batch."))
        checks.append(_check("case-coverage", "FAIL", coverage_message, [_relative(run_log, root)]))
    else:
        checks.append(_check("case-coverage", "PASS", coverage_message, [_relative(run_log, root)]))

    ready = next((record for record in records if record.get("action") == "launch_chrome"), None)
    capture_plan = ready.get("capturePlan") if isinstance(ready, dict) else None
    if isinstance(capture_plan, dict) and isinstance(capture_plan.get("seed"), (int, float)) and isinstance(capture_plan.get("selectedStepIndexes"), list):
        selected = capture_plan["selectedStepIndexes"]
        if len(selected) <= 20 and all(isinstance(item, int) and item >= 0 for item in selected):
            checks.append(_check("capture-plan", "PASS", f"Reproducible screenshot plan recorded for seed {capture_plan['seed']}.", [f"{run_log}:{ready.get('_line')}"]))
        else:
            findings.append(_finding("capture-plan", "Screenshot plan has invalid selected step indexes.", [f"{run_log}:{ready.get('_line')}"], "Emit a bounded, seed-derived capture plan before starting the scenario."))
            checks.append(_check("capture-plan", "FAIL", "Screenshot plan is not bounded or valid.", [f"{run_log}:{ready.get('_line')}"]))
    else:
        checks.append(_check("capture-plan", "NO VERIFICADO", "This log predates the explicit reproducible capture plan metadata.", [_relative(run_log, root)]))

    step_context = _context_for_step(records)
    screenshot_events = [record for record in records if record.get("action") == "capture_screenshot" and isinstance(record.get("media"), dict) and record["media"].get("screenshot")]
    screenshot_inventory: list[dict[str, Any]] = []
    hashes: dict[str, str] = {}
    screenshot_errors: list[str] = []
    for record in screenshot_events:
        raw_path = Path(str(record["media"]["screenshot"]))
        path = raw_path if raw_path.is_absolute() else root / raw_path
        context = step_context.get(int(record.get("step", 0)), {})
        target_url = str(record.get("target", ""))
        selection = bool(
            SELECTION_URL_RE.search(target_url)
            or ("/intro" not in target_url and SELECTION_STEP_RE.search(" ".join(str(context.get(key, "")) for key in ("action", "target", "screen", "why"))))
        )
        dimensions = _png_dimensions(path)
        digest = _sha256(path) if path.is_file() else None
        duplicate_of = hashes.get(digest) if digest else None
        if digest and digest not in hashes:
            hashes[digest] = _relative(path, root)
        problems: list[str] = []
        screen_name = _screen_name(target_url, context)
        if not path.is_file():
            problems.append("file missing")
        elif path.stat().st_size < MIN_SCREENSHOT_BYTES:
            problems.append(f"screenshot is implausibly small ({path.stat().st_size} bytes); likely blank or loading state")
        if dimensions != (1440, 900):
            problems.append(f"viewport {dimensions or 'not a PNG'} (expected 1440x900)")
        if selection:
            problems.append("selection screen capture is forbidden")
        if duplicate_of:
            problems.append(f"duplicate of {duplicate_of}; discard before visual analysis")
        if screen_name == "comic" and "/intro" in target_url and path.is_file():
            dark_state = _comic_dark_state(path)
            if dark_state and dark_state[0] < 55 and dark_state[1] > 0.80:
                problems.append(f"comic art is overwhelmingly dark (mean luminance {dark_state[0]:.1f}, near-black fraction {dark_state[1]:.3f}); likely unloaded or collapsed")
        if screen_name == "resolution" and "/resolution" in target_url and path.is_file():
            dark_state = _resolution_comic_dark_state(path)
            if dark_state and dark_state[0] < 45 and dark_state[1] > 0.65:
                problems.append(f"resolution comic art is overwhelmingly dark (mean luminance {dark_state[0]:.1f}, near-black fraction {dark_state[1]:.3f}); likely unloaded or collapsed")
        verdict = "FAIL" if any(problem in problems for problem in ("file missing", "selection screen capture is forbidden")) or dimensions is None or any(problem.startswith("screenshot is implausibly small") or problem.startswith("comic art is overwhelmingly dark") or problem.startswith("resolution comic art is overwhelmingly dark") for problem in problems) else ("NO VERIFICADO" if duplicate_of else "PASS")
        if verdict == "FAIL":
            screenshot_errors.extend(problems)
        screenshot_inventory.append({
            "path": _relative(path, root),
            "hash": digest,
            "viewport": {"width": dimensions[0], "height": dimensions[1]} if dimensions else None,
            "screen": screen_name,
            "case": record.get("caseId") or context.get("caseId"),
            "path_key": catalog_by_id.get(record.get("caseId") or context.get("caseId"), {}).get("pathKey"),
            "origin": "Test Center player-engine",
            "seed": capture_plan.get("seed") if isinstance(capture_plan, dict) else None,
            "result": "captured",
            "problems_detected": problems,
            "corrections_proposed": ["discard duplicate before visual review"] if duplicate_of else [],
            "verdict": verdict,
            "step": record.get("step"),
        })
    if len(screenshot_events) > max_screenshots:
        screenshot_errors.append(f"{len(screenshot_events)} captures exceed maximum {max_screenshots}")
    if screenshot_errors:
        findings.append(_finding("screenshot-integrity", "; ".join(screenshot_errors), [_relative(run_log, root)], "Keep at most ten current screenshots, exclude selection screens, and inspect only existing unique PNGs."))
        checks.append(_check("screenshot-integrity", "FAIL", f"Screenshot evidence has {len(screenshot_errors)} issue(s).", [_relative(run_log, root)]))
    elif screenshot_events:
        checks.append(_check("screenshot-integrity", "PASS", f"Validated {len(screenshot_events)} captures, {len(hashes)} unique PNG hash(es), maximum {max_screenshots}.", [_relative(run_log, root)]))
    else:
        checks.append(_check("screenshot-integrity", "NO VERIFICADO", "The run did not produce current visual checkpoints.", [_relative(run_log, root)]))

    check_verdicts = {check["verdict"] for check in checks}
    if "FAIL" in check_verdicts:
        verdict = "FAIL"
    elif "NO VERIFICADO" in check_verdicts:
        verdict = "NO VERIFICADO"
    else:
        verdict = "PASS"
    for record in records:
        record.pop("_line", None)
    return {
        "schema_version": "fga.qa.player-engine.v1",
        "verdict": verdict,
        "run_log": _relative(run_log, root),
        "run": {
            "scenario": records[0].get("scenario") if records else None,
            "profile": records[0].get("profile") if records else None,
            "speed": records[0].get("speed") if records else None,
            "seed": capture_plan.get("seed") if isinstance(capture_plan, dict) else None,
            "case_ids": case_ids,
            "path_keys": paths,
            "event_count": len(records),
            "step_count": len(step_numbers),
        },
        "checks": checks,
        "screenshots": screenshot_inventory,
        "metrics": {
            "screenshot_count": len(screenshot_events),
            "unique_screenshot_count": len(hashes),
            "duplicate_screenshot_count": len(screenshot_events) - len(hashes),
            "failed_event_count": len(failures),
        },
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_log", type=Path)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--expect-all", action="store_true")
    parser.add_argument("--max-screenshots", type=int, default=10)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    result = validate_run(args.run_log, root=args.root, catalog_path=args.catalog, expect_all=args.expect_all, max_screenshots=args.max_screenshots)
    output = json.dumps(result, indent=2, ensure_ascii=False)
    print(output)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output + "\n", encoding="utf-8")
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
