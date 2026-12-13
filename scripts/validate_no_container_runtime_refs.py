"""Reject forbidden local-runtime and remote-provider references outside policy."""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "docs" / "LOCAL_RUNTIME_POLICY.md"
SKIP_DIRS = {".git", "node_modules", "dist", "coverage", "test-results", "playwright-report", ".venv", "__pycache__"}

# Build the product name without storing the literal in this guard itself.
FORBIDDEN = ("dock" + "er", "dock" + "erfile", "dock" + "er-compose", "compose" + ".yaml", ".dock" + "erignore")

# The local checkout is intentionally provider-free. Keep the product and its
# local documentation from accidentally reintroducing a hosted provider name.
# Historical qualification fixtures are excluded explicitly and never imported
# by the local runtime.
FORBIDDEN_ACTIVE_PROVIDER = ("data" + "bricks",)
EXCLUDED_HISTORICAL = {"tests", "specifications", "script_fraud_graph_arena_30min_revisado.md"}
PROVIDER_CHECK_ROOTS = {Path("apps") / "web" / "src", Path("apps") / "web" / "public"}


def iter_text_files() -> list[Path]:
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        try:
            path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        files.append(path)
    return files


def main() -> int:
    violations: list[str] = []
    for path in iter_text_files():
        if path == POLICY:
            continue
        text = path.read_text(encoding="utf-8").casefold()
        for token in FORBIDDEN:
            if token.casefold() in text:
                violations.append(f"{path.relative_to(ROOT)}: {token}")
        relative = path.relative_to(ROOT)
        if not any(part in EXCLUDED_HISTORICAL for part in relative.parts) and any(
            relative == root or root in relative.parents for root in PROVIDER_CHECK_ROOTS
        ):
            for token in FORBIDDEN_ACTIVE_PROVIDER:
                if token.casefold() in text:
                    violations.append(f"{relative}: {token}")
    if violations:
        print("Forbidden local runtime references found:")
        print("\n".join(violations))
        return 1
    print("no forbidden local runtime references")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
