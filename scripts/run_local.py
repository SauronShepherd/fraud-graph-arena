"""Build the web client and run the complete local FGA application.

This is the canonical local runtime: FastAPI serves both the API and the
compiled React application, matching the single-app deployment shape.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "apps" / "web"


def npm_command() -> str:
    command = "npm.cmd" if os.name == "nt" else "npm"
    resolved = shutil.which(command)
    if resolved is None:
        raise SystemExit("npm is required to build the local frontend.")
    return resolved


def run(command: list[str], *, cwd: Path, env: dict[str, str] | None = None) -> None:
    print(f"[fga] {' '.join(command)}", flush=True)
    subprocess.run(command, cwd=cwd, env=env, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-build",
        action="store_true",
        help="reuse the existing apps/web/dist instead of rebuilding the frontend",
    )
    parser.add_argument("--host", default=None, help="override the local bind host")
    parser.add_argument("--port", type=int, default=None, help="override the local bind port")
    args = parser.parse_args()

    if not args.skip_build:
        run([npm_command(), "run", "build"], cwd=WEB)

    frontend_index = WEB / "dist" / "index.html"
    if not frontend_index.is_file():
        raise SystemExit(
            "apps/web/dist/index.html is missing; run without --skip-build first."
        )

    env = os.environ.copy()
    source_path = str(ROOT / "src")
    existing_pythonpath = env.get("PYTHONPATH")
    env["PYTHONPATH"] = os.pathsep.join(
        part for part in (source_path, existing_pythonpath) if part
    )
    if args.host is not None:
        env["FGA_HOST"] = args.host
    if args.port is not None:
        env["FGA_PORT"] = str(args.port)
    run([sys.executable, "-m", "fraud_graph_arena.runtime"], cwd=ROOT, env=env)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
