from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parents[2]
CATALOG = ROOT / "config/audio/song_profiles.yaml"


def test_audio_migration_requires_explicit_apply_before_mutating_catalog() -> None:
    before = hashlib.sha256(CATALOG.read_bytes()).hexdigest()
    result = subprocess.run(
        [sys.executable, "scripts/audio/migrate_audio_layout.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    after = hashlib.sha256(CATALOG.read_bytes()).hexdigest()

    assert result.returncode != 0
    assert "--apply" in result.stderr
    assert before == after
