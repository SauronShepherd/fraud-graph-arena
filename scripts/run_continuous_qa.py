"""Run repeatable local Test Center cycles with fail-closed evidence handling.

The runner owns only local processes and temporary SQLite files. It never edits
product source automatically: a failed gate is preserved with its remediation
hint and the next cycle continues, so a correctable failure cannot become a
silent final state. Visual review remains an explicit human/agent gate.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from typing import Any
from urllib.error import URLError
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
RUN_DIR = ROOT / ".fga" / "player-engine" / "runs"
DEFAULT_REPORT_DIR = Path(os.environ.get("FGA_QA_REPORT_DIR", r"C:\ANGEL\Personal\Articles\FGA"))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--cycles", type=int, default=1, help="Run this many cycles (default: 1).")
    group.add_argument("--forever", action="store_true", help="Continue until interrupted; every cycle keeps its own seed and evidence.")
    parser.add_argument("--seed", type=int, default=20261220, help="Seed for the first cycle.")
    parser.add_argument("--profile", default="methodical", choices=("novice_slow", "novice_normal", "novice_impulsive", "methodical"))
    parser.add_argument("--speed", default="fast", choices=("slow", "normal", "fast"))
    parser.add_argument("--port", type=int, default=8010, help="Local application port owned by this runner.")
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT_DIR)
    parser.add_argument("--pause-seconds", type=float, default=0.0, help="Pause between cycles.")
    parser.add_argument("--server-timeout", type=float, default=30.0)
    return parser.parse_args(argv)


def build_player_command(*, base_url: str, seed: int, profile: str, speed: str, panel_port: int) -> list[str]:
    return [
        "node",
        str(ROOT / "apps" / "web" / "scripts" / "player-engine.mjs"),
        "--all",
        "--profile",
        profile,
        "--speed",
        speed,
        "--seed",
        str(seed),
        "--autoplay",
        "--exit-on-complete",
        "--headless",
        "--no-open-panel",
        "--screenshots",
        "--base-url",
        base_url,
        "--port",
        str(panel_port),
    ]


def _wait_for_local_server(base_url: str, timeout: float) -> None:
    deadline = time.monotonic() + timeout
    last_error = "not attempted"
    while time.monotonic() < deadline:
        try:
            with urlopen(base_url + "/", timeout=2) as response:
                if 200 <= response.status < 500:
                    return
        except (OSError, URLError) as error:
            last_error = str(error)
        time.sleep(0.25)
    raise RuntimeError(f"local application did not become ready: {last_error}")


def _start_local_server(port: int, sqlite_path: Path) -> subprocess.Popen[str]:
    env = os.environ.copy()
    env["FGA_SQLITE_PATH"] = str(sqlite_path)
    command = [sys.executable, str(ROOT / "scripts" / "run_local.py"), "--skip-build", "--host", "127.0.0.1", "--port", str(port)]
    creation_flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    return subprocess.Popen(
        command,
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
        creationflags=creation_flags,
    )


def _stop_process(process: subprocess.Popen[str] | None) -> None:
    if process is None or process.poll() is not None:
        return
    if os.name == "nt":
        # run_local.py hands the server to a child Python process. CTRL_BREAK
        # can stop only the wrapper, so terminate the exact process tree that
        # this runner created and nothing else on the machine.
        subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    else:
        process.terminate()
    try:
        process.wait(timeout=8)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=8)


def _temporary_sqlite() -> Path:
    handle, name = tempfile.mkstemp(prefix="fga-qa-cycle-", suffix=".sqlite3")
    os.close(handle)
    path = Path(name)
    path.unlink(missing_ok=True)
    return path


def _cleanup_sqlite(path: Path) -> list[str]:
    remaining: list[str] = []
    candidates = (path, Path(str(path) + "-wal"), Path(str(path) + "-shm"))
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        remaining.clear()
        for candidate in candidates:
            if not candidate.exists():
                continue
            try:
                candidate.unlink()
            except PermissionError:
                remaining.append(str(candidate))
        if not remaining:
            return []
        time.sleep(0.2)
    return list(remaining)
    for candidate in (path, Path(str(path) + "-wal"), Path(str(path) + "-shm")):
        candidate.unlink(missing_ok=True)


def _new_run_logs(before: set[Path]) -> list[Path]:
    return sorted(
        (path for path in RUN_DIR.glob("*.jsonl") if path not in before),
        key=lambda path: path.stat().st_mtime_ns,
    )


def _write_jsonl(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False, sort_keys=True) + "\n")


def _report_name(report_dir: Path, cycle: int, seed: int) -> Path:
    stamp = datetime.now().astimezone().strftime("%Y-%m-%dT%H-%M-%S")
    return report_dir / f"QA_PLAYER_ENGINE_CONTINUOUS_{stamp}_cycle-{cycle:04d}_seed-{seed}.json"


def run_cycle(args: argparse.Namespace, cycle: int) -> dict[str, Any]:
    seed = args.seed + cycle - 1
    base_url = f"http://127.0.0.1:{args.port}"
    panel_port = 8800 + ((cycle - 1) % 100)
    started = time.monotonic()
    before_logs = set(RUN_DIR.glob("*.jsonl"))
    sqlite_path = _temporary_sqlite()
    server: subprocess.Popen[str] | None = None
    engine_exit: int | None = None
    validator_exit: int | None = None
    run_log: Path | None = None
    report_path = _report_name(args.report_dir, cycle, seed)
    remediation = ""
    cleanup_errors: list[str] = []
    try:
        server = _start_local_server(args.port, sqlite_path)
        _wait_for_local_server(base_url, args.server_timeout)
        command = build_player_command(base_url=base_url, seed=seed, profile=args.profile, speed=args.speed, panel_port=panel_port)
        completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
        engine_exit = completed.returncode
        new_logs = _new_run_logs(before_logs)
        run_log = new_logs[-1] if new_logs else None
        if run_log is None:
            remediation = "No JSONL run log was produced; inspect server readiness and preserve this cycle as NO VERIFICADO."
        else:
            validation = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "validate_player_engine_run.py"), str(run_log), "--expect-all", "--output", str(report_path)],
                cwd=ROOT,
                text=True,
                capture_output=True,
                check=False,
            )
            validator_exit = validation.returncode
            if validator_exit != 0:
                remediation = "Preserve the validator findings, correct the product or test contract, then rerun the affected gate; do not weaken assertions."
            elif engine_exit != 0:
                remediation = "The engine exited non-zero after logging; inspect the failure event and rerun after the root cause is corrected."
    except Exception as error:  # noqa: BLE001 - the cycle must be recorded before continuing.
        remediation = f"Runner exception: {error}. Retry the next cycle after inspecting local process readiness."
    finally:
        _stop_process(server)
        cleanup_errors = _cleanup_sqlite(sqlite_path)
        if cleanup_errors:
            remediation = (remediation + " " if remediation else "") + "Temporary SQLite handles remained after the bounded cleanup retry."

    report: dict[str, Any] = {}
    if report_path.is_file():
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            remediation = "The evidence report was not valid JSON; preserve it as FAIL and rerun the validator."
    functional_verdict = "PASS" if engine_exit == 0 and validator_exit == 0 and report.get("verdict") == "PASS" else "FAIL"
    cleanup_verdict = "PASS" if not cleanup_errors else "FAIL"
    cycle_verdict = "PASS" if functional_verdict == "PASS" and cleanup_verdict == "PASS" else "FAIL"
    result = {
        "schema_version": "fga.qa.continuous-cycle.v1",
        "timestamp": datetime.now().astimezone().isoformat(),
        "cycle": cycle,
        "seed": seed,
        "profile": args.profile,
        "speed": args.speed,
        "engine_exit": engine_exit,
        "validator_exit": validator_exit,
        "run_log": str(run_log) if run_log else None,
        "report": str(report_path) if report_path.is_file() else None,
        "functional_verdict": functional_verdict,
        "cleanup_verdict": cleanup_verdict,
        "cycle_verdict": cycle_verdict,
        "cleanup_errors": cleanup_errors,
        "visual_verdict": "NO VERIFICADO",
        "remediation": remediation or "Open every unique screenshot before assigning the visual verdict.",
        "duration_seconds": round(time.monotonic() - started, 2),
    }
    _write_jsonl(args.report_dir / "REGISTRO_QA_CONTINUO_RUNNER.jsonl", result)
    return result


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.forever and args.cycles < 1:
        raise SystemExit("--cycles must be at least 1")
    args.report_dir.mkdir(parents=True, exist_ok=True)
    cycle = 1
    failures = 0
    try:
        while args.forever or cycle <= args.cycles:
            result = run_cycle(args, cycle)
            print(json.dumps(result, ensure_ascii=False, sort_keys=True), flush=True)
            if result["cycle_verdict"] != "PASS":
                failures += 1
            cycle += 1
            if args.pause_seconds and (args.forever or cycle <= args.cycles):
                time.sleep(args.pause_seconds)
    except KeyboardInterrupt:
        print("continuous QA interrupted; prior cycles remain recorded", flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
