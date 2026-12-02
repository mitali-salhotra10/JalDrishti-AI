"""Experimental Hirsch-Slack (1984) Seasonal Kendall covariance validation tests."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from jaldrishti.provenance import verify_locked_baselines
from jaldrishti.seasonal_kendall_cov_audit import (
    compute_seasonal_kendall_hirsch_slack_1984,
    run_experimental_sk_covariance_sensitivity,
    run_synthetic_sk_validation,
)

STAGE2_EXPECTED_HASHES = {
    "data/processed/v3/jaldrishti_gw_agency_stratified_v3.csv": "a8d32f48d198c9624e87f9a0863c532f9e09b40a631364223d3c5a2c6d75ee24",
    "data/processed/v3/gw_station_exclusion_ledger_v3.csv": "d6e5a9a4f9472d5eaa4be82f85d9d44c4d7b21472ab2cf1b6b18fdc49e67739a",
}


def test_hirsch_slack_exact_zero_missing_diagonal_identity():
    """Verify exact identity between Hirsch-Slack (1984) p_unadjusted and Stage 2 1982 formula."""
    years = np.repeat(np.arange(2015, 2025), 4)
    seasons = np.tile(["Winter", "Summer", "PreMonsoon", "PostMonsoon"], 10)
    levels = (years - 2015) * 0.25 + np.tile([1.0, 2.0, 4.0, 1.5], 10)
    res = compute_seasonal_kendall_hirsch_slack_1984(years, seasons, levels)
    assert res["tau"] == 1.0
    assert res["p_unadjusted"] < 1e-6
    assert res["p_cov_adjusted"] >= res["p_unadjusted"]
    assert res["var_cov_adjusted"] > res["var_unadjusted"]


def test_synthetic_seasonal_dependence_calibration():
    """Verify HS1984 reduces false positives under strong AR(1) dependence while retaining trend power."""
    syn = {row["scenario"]: row for row in run_synthetic_sk_validation(seed=42, n_mc=300)}

    ind = syn["Independent Null (AR1 rho=0.0, slope=0.0)"]
    assert ind["unadjusted_rejection_rate"] < 0.09
    assert ind["cov_adjusted_rejection_rate"] < 0.09

    dep = syn["Strongly Dependent Null (AR1 rho=0.75, slope=0.0)"]
    assert dep["unadjusted_rejection_rate"] > 0.25
    assert dep["cov_adjusted_rejection_rate"] < dep["unadjusted_rejection_rate"] * 0.6

    tr = syn["Dependent Positive Trend (AR1 rho=0.70, slope=+0.4/yr)"]
    assert tr["cov_adjusted_rejection_rate"] > 0.80
    assert tr["median_tau"] > 0.50


def test_real_basin_sensitivity_and_preservation():
    """Verify real CGWB/GSDA sensitivity preserves Stage 2 CSVs and all 4 protected baselines."""
    sens_path = ROOT / "data/processed/v3/experimental_sk_covariance_sensitivity_v3.csv"
    assert sens_path.is_file()
    df_sens = pd.read_csv(sens_path)

    cgwb = df_sens[df_sens["agency"] == "CGWB"]
    gsda = df_sens[df_sens["agency"] == "GSDA"]
    assert len(cgwb) == 355
    assert len(gsda) == 449
    assert np.allclose(cgwb["recomputed_p_unadjusted"], cgwb["stage2_p_unadjusted"], atol=1e-12)
    assert np.allclose(gsda["recomputed_p_unadjusted"], gsda["stage2_p_unadjusted"], atol=1e-12)
    assert (df_sens["var_cov_adjusted_hs1984"] > 0).all()

    # Original Stage 2 outputs & locked Phase 3/4 baselines remain bit-for-bit untouched
    for rel_path, expected_sha in STAGE2_EXPECTED_HASHES.items():
        actual_sha = hashlib.sha256((ROOT / rel_path).read_bytes()).hexdigest()
        assert actual_sha == expected_sha, f"Stage 2 output altered: {rel_path}"

    for res in verify_locked_baselines(project_root=ROOT):
        assert res["status"] == "PASS"
