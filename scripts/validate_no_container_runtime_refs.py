"""Reject forbidden container-runtime references outside the canonical policy."""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "docs" / "LOCAL_RUNTIME_POLICY.md"
SKIP_DIRS = {".git", "node_modules", "dist", "coverage", "test-results", "playwright-report", ".venv", "__pycache__"}

# Build the product name without storing the literal in this guard itself.
FORBIDDEN = ("dock" + "er", "dock" + "erfile", "dock" + "er-compose", "compose" + ".yaml", ".dock" + "erignore")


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
    if violations:
        print("Forbidden local runtime references found:")
        print("\n".join(violations))
        return 1
    print("no forbidden local runtime references")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
