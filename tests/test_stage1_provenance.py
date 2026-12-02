"""Stage 1 provenance, registry, portable-path, and documentation consistency tests."""

from __future__ import annotations

import py_compile
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from jaldrishti.provenance import (
    get_project_root,
    load_data_registry,
    verify_locked_baselines,
    verify_registry_entries,
)


def test_provenance_registry_schema_and_locked_baselines():
    """Verify YAML registry structure and all four immutable Phase 3/4 baseline hashes."""
    assert get_project_root() == ROOT
    registry = load_data_registry()
    assert registry["schema_version"] == "1.0"
    assert registry["maharashtra_crs"] == "EPSG:32643"
    assert len(registry["locked_baseline_assets"]) == 4

    baseline_results = verify_locked_baselines(project_root=ROOT)
    assert len(baseline_results) == 4
    for res in baseline_results:
        assert res["status"] == "PASS", f"Baseline integrity mismatch for {res['path']}: {res}"


def test_all_registered_raw_and_processed_assets_match_hashes():
    """Verify every registered raw and processed file exists with matching byte size and SHA-256."""
    results = verify_registry_entries(project_root=ROOT)
    assert len(results) >= 35
    failures = [r for r in results if r["status"] != "PASS"]
    assert not failures, f"Registry verification failures: {failures}"


def test_no_hardcoded_user_paths_in_scripts_and_valid_syntax():
    """Ensure scripts have zero hardcoded user profile paths and compile cleanly."""
    scripts_dir = ROOT / "scripts"
    py_files = sorted(scripts_dir.glob("*.py"))
    assert py_files
    for py_file in py_files:
        text = py_file.read_text(encoding="utf-8")
        assert "MITALI SALHOTRA" not in text, f"Hardcoded user path remains in {py_file.name}"
        py_compile.compile(str(py_file), doraise=True)


def test_final_report_and_phase10_reconciled():
    """Verify reconciled report facts match verified code and data outputs."""
    final_report = (ROOT / "docs" / "20_FINAL_PROJECT_REPORT.md").read_text(encoding="utf-8")
    phase10_report = (ROOT / "docs" / "19_PHASE10_RELEASE_READINESS_REPORT.md").read_text(encoding="utf-8")

    assert "v1.1-reconciled" in final_report
    assert "0.35" in final_report and "0.30" in final_report and "0.20" in final_report and "0.15" in final_report
    assert "0.0015" in final_report
    assert "1,936" in final_report
    assert "636,605" in final_report
    assert "4,090" in final_report
    assert "4080031450" in final_report
    assert not re.search(r"Infiltration Proxy \(cm/hr\)", final_report)

    assert "636,605 rows x 14 columns" in phase10_report
    assert "370 rows x 6 columns" in phase10_report
    assert "518 rows x 23 columns" in phase10_report
    assert "518 rows x 46 columns" in phase10_report
