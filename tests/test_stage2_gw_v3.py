"""Stage 2 v3 agency-stratified groundwater recovery & conflict classification tests."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from jaldrishti.gw_validation_v3 import (
    CONFLICT_CLASSES,
    compute_seasonal_kendall,
    compute_theil_sen_with_ci,
    summarize_gsda_waterfall,
)
from jaldrishti.provenance import verify_locked_baselines


def test_stage2_outputs_exist_and_baseline_locks_intact():
    """Verify Stage 2 v3 CSV artifacts exist while all 4 Phase 3/4 baselines remain unaltered."""
    v3_dir = ROOT / "data" / "processed" / "v3"
    basin_path = v3_dir / "jaldrishti_gw_agency_stratified_v3.csv"
    station_path = v3_dir / "gw_station_exclusion_ledger_v3.csv"
    assert basin_path.is_file()
    assert station_path.is_file()

    for res in verify_locked_baselines(project_root=ROOT):
        assert res["status"] == "PASS", f"Protected baseline altered: {res}"


def test_gsda_exact_waterfall_and_coverage_preservation():
    """Verify exact 4,571 -> 4,158 -> 4,090 -> 3,761 (+329) GSDA waterfall and 1,936 CGWB wells."""
    station_df = pd.read_csv(ROOT / "data" / "processed" / "v3" / "gw_station_exclusion_ledger_v3.csv")
    basin_df = pd.read_csv(ROOT / "data" / "processed" / "v3" / "jaldrishti_gw_agency_stratified_v3.csv")

    wf = summarize_gsda_waterfall(station_df)
    assert wf["raw_total"] == 4571
    assert wf["excluded_temporal_window"] == 413
    assert wf["in_2015_2024_window"] == 4158
    assert wf["excluded_invalid_water_level"] == 68
    assert wf["valid_water_level"] == 4090
    assert wf["excluded_outside_basins"] == 0
    assert wf["in_basin_coverage"] == 4090
    assert wf["excluded_short_0yr"] == 89
    assert wf["excluded_short_1yr"] == 90
    assert wf["excluded_short_2yr"] == 60
    assert wf["excluded_short_3yr"] == 55
    assert wf["excluded_short_4yr"] == 35
    assert wf["excluded_short_total"] == 329
    assert wf["trend_eligible"] == 3761

    assert len(basin_df) == 518
    assert basin_df["HYBAS_ID"].nunique() == 518
    assert int(basin_df["cgwb_monitoring_well_count"].sum()) == 1936
    assert int(basin_df["gsda_monitoring_well_count"].sum()) == 4090
    assert int(basin_df["gsda_trend_well_count"].sum()) == 3761
    assert int(basin_df["gsda_short_record_well_count"].sum()) == 329
    assert int(basin_df["total_monitoring_well_count_v3"].sum()) == 6026
    assert int(basin_df["has_valid_premonsoon_trend_v3"].sum()) >= 450


def test_agency_separation_ci_bounds_and_seasonal_kendall():
    """Verify no blind agency averaging, valid Sen 95% CI ordering, and Seasonal Kendall math."""
    basin_df = pd.read_csv(ROOT / "data" / "processed" / "v3" / "jaldrishti_gw_agency_stratified_v3.csv")
    assert (basin_df["trend_aggregation_policy"] == "AGENCY_STRATIFIED_NO_BLIND_AVERAGING").all()

    # Verify NaNs remain NaN when zero trend wells exist for an agency
    no_cgwb = basin_df[basin_df["cgwb_trend_well_count"] == 0]
    assert no_cgwb["cgwb_trend_median_m_yr"].isna().all()
    no_gsda = basin_df[basin_df["gsda_trend_well_count"] == 0]
    assert no_gsda["gsda_trend_median_m_yr"].isna().all()

    # Check Sen 95% CI ordering (low <= slope <= high) across basins with valid CI
    for prefix in ("cgwb", "gsda"):
        sub = basin_df.dropna(
            subset=[f"{prefix}_basin_series_slope_m_yr", f"{prefix}_sen_ci_low_m_yr", f"{prefix}_sen_ci_high_m_yr"]
        )
        assert len(sub) >= 350
        assert (sub[f"{prefix}_sen_ci_low_m_yr"] <= sub[f"{prefix}_basin_series_slope_m_yr"] + 1e-12).all()
        assert (sub[f"{prefix}_basin_series_slope_m_yr"] <= sub[f"{prefix}_sen_ci_high_m_yr"] + 1e-12).all()

    # Unit check on synthetic monotonic seasonal series
    years = np.repeat(np.arange(2015, 2023), 4)
    seasons = np.tile(["Winter", "PreMonsoon", "Monsoon", "PostMonsoon"], 8)
    levels = (years - 2015) * 0.5 + np.tile([1.0, 4.0, 2.0, 1.5], 8)
    tau, pval = compute_seasonal_kendall(years, seasons, levels)
    assert tau == 1.0
    assert pval < 1e-4

    slope, lo, hi = compute_theil_sen_with_ci(np.arange(2015, 2023), (np.arange(2015, 2023) - 2015) * 0.5)
    assert abs(slope - 0.5) < 1e-9
    assert lo <= slope <= hi


def test_conflict_classes_and_no_mar_auto_downgrade():
    """Verify 100% of 518 basins receive valid conflict_class and all 12 MAR Cat A remain preserved."""
    basin_df = pd.read_csv(ROOT / "data" / "processed" / "v3" / "jaldrishti_gw_agency_stratified_v3.csv")
    p7_df = pd.read_csv(ROOT / "data" / "processed" / "jaldrishti_phase7_evidence_assessment.csv")

    assert set(basin_df["conflict_class"].unique()).issubset(set(CONFLICT_CLASSES))
    assert (basin_df["phase7_mar_preserved_unmodified"] == True).all()

    merged = basin_df.merge(
        p7_df[["HYBAS_ID", "provisional_action_category_MAR"]],
        on="HYBAS_ID",
        suffixes=("_v3", "_p7"),
    )
    assert (merged["provisional_action_category_MAR_v3"] == merged["provisional_action_category_MAR_p7"]).all()

    mar_a = basin_df[basin_df["provisional_action_category_MAR"].str.startswith("Category A")]
    assert len(mar_a) == 12
    # Confirm 8 conflicting basins are flagged rather than downgraded
    assert int(mar_a["mar_conflict_flag"].sum()) == 8
    assert mar_a["conflict_class"].value_counts().to_dict() == {
        "AGENCY_DEPTH_CONFLICT": 8,
        "CONCORDANT_DEPLETING": 2,
        "SINGLE_WELL_OR_SPARSE": 2,
    }
