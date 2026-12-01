from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]

def test_databricks_qualification_is_explicit_and_scoped():
    source = (ROOT / "scripts/qualify_databricks.py").read_text()
    assert "sda_dev" in source and "sandbox" in source
    assert "SHOW TABLES" in source and "expected_topology" in source

def test_databricks_qualification_supports_direct_file_help():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/qualify_databricks.py"), "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "--profile" in result.stdout
