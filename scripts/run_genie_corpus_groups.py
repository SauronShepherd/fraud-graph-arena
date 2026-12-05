from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
import subprocess
import sys
from typing import Any

import yaml


ROOT = Path(__file__).parents[1]
MANIFEST_PATH = ROOT / "tests/fixtures/genie/english_queries.yaml"
TEST_PATH = ROOT / "tests/iteration_21/test_genie_english_corpus.py"


@dataclass(frozen=True)
class GroupRun:
    group_id: str
    returncode: int
    output: str


def _groups() -> tuple[str, ...]:
    manifest: dict[str, Any] = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))
    return tuple(str(group["id"]) for group in manifest["groups"])


def _run(group_id: str) -> GroupRun:
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", str(TEST_PATH), "--genie-group", group_id, "--disable-warnings"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return GroupRun(group_id, completed.returncode, completed.stdout + completed.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run declarative Genie prompt groups in parallel.")
    parser.add_argument("--group", action="append", dest="groups", help="run only this group; repeat for several groups")
    parser.add_argument("--workers", type=int, default=4, help="maximum number of concurrent group processes (default: 4)")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be at least 1")

    available = _groups()
    selected = tuple(args.groups or available)
    unknown = sorted(set(selected) - set(available))
    if unknown:
        parser.error(f"unknown Genie prompt group(s): {', '.join(unknown)}")

    with ThreadPoolExecutor(max_workers=min(args.workers, len(selected))) as executor:
        results = tuple(executor.map(_run, selected))

    failed = []
    for result in results:
        print(f"=== {result.group_id} (exit {result.returncode}) ===")
        print(result.output.rstrip())
        if result.returncode:
            failed.append(result.group_id)
    if failed:
        print(f"Failed groups: {', '.join(failed)}", file=sys.stderr)
        return 1
    print(f"All {len(results)} Genie prompt groups passed with up to {min(args.workers, len(results))} workers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
