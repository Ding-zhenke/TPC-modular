"""Verify the documented sweep helper works from the portable ZIP."""
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import zipfile


def test_sweep_reconciliation_from_portable_zip(tmp_path):
    root = Path(__file__).resolve().parents[1]
    build = runpy.run_path(str(root / "scripts" / "build_plugin.py"))["build_plugin"]
    archive = build(root, tmp_path / "dist")
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(tmp_path / "extracted")
    scan = tmp_path / "extracted" / "tpc" / "skills" / "topological-parameter-scan"
    guide = scan / "references" / "reconcile.md"
    assert "../scripts/check_cases.py" in guide.read_text(encoding="utf-8")
    helper = (guide.parent / "../scripts/check_cases.py").resolve()
    assert helper.is_file(), "Reconciliation helper must ship with its guide"

    data = tmp_path / "s21.csv"
    data.write_bytes(b"f_GHz,s21_dB\n140,-5\n")
    receipt = {
        "basis": "baseline", "status": "complete", "artifact": data.name,
        "artifact_sha256": hashlib.sha256(data.read_bytes()).hexdigest(),
        "metrics": {"s21_dB": -5.0},
    }
    cases = tmp_path / "cases.json"
    cases.write_text(json.dumps({
        "basis": "baseline", "expected": ["good", "live", "missing"],
        "required_metrics": ["s21_dB"],
        "receipts": {"good": receipt, "live": {"status": "running"}},
    }), encoding="utf-8")
    before = data.read_bytes(), cases.read_bytes()
    result = subprocess.run(
        [sys.executable, str(helper), str(cases)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 2, result.stderr
    status = json.loads(result.stdout)
    assert status == {
        "verified": ["good"], "pending": ["live"],
        "review": {"missing": "no usable receipt"}, "extra": [],
    }
    assert (data.read_bytes(), cases.read_bytes()) == before
