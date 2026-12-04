"""Optional Stage 1 provenance & Stage 2 v3 analytics loader for app.py.

Provides additive, non-destructive enrichment on top of Phase 7/Explainability
datasets while guaranteeing graceful fallback if v3 or YAML provenance files
are unavailable. Never modifies protected Phase 3/4 baselines or MAR/SWH
action categories.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from jaldrishti.provenance import load_data_registry, verify_locked_baselines

V3_GW_REL = Path("data") / "processed" / "v3" / "jaldrishti_gw_agency_stratified_v3.csv"
V3_SK_REL = (
    Path("data") / "processed" / "v3" / "experimental_sk_covariance_sensitivity_v3.csv"
)

CONFLICT_DISPLAY_MAP: dict[str, tuple[str, str]] = {
    "CONCORDANT_DEPLETING": ("Concordant Depleting (CGWB & GSDA > 0)", "#C0392B"),
    "AGENCY_DEPTH_CONFLICT": ("Agency / Depth Conflict (Opposing Signs)", "#D97706"),
    "CONCORDANT_NON_DEPLETING": ("Concordant Non-Depleting (Both <= 0)", "#27AE60"),
    "SINGLE_WELL_OR_SPARSE": ("Single-Well / Single-Agency Sparse", "#1457A8"),
    "UNMONITORED_OR_NO_TREND": ("No >=5yr Trend / Unmonitored", "#94A3B8"),
    "UNAVAILABLE_V3_FALLBACK": ("v3 Dual-Agency Data Unavailable", "#CBD5E1"),
}

_V3_DEFAULT_STR_COLS: dict[str, str] = {
    "conflict_class": "UNAVAILABLE_V3_FALLBACK",
    "agency_regime_detail": "UNAVAILABLE",
    "conflict_explanation": "Stage 2 v3 agency-stratified ledger not present; showing baseline Phase 7 telemetry only.",
    "trend_aggregation_policy": "BASELINE_ONLY",
    "cgwb_sk_sig_shift_exp": "UNAVAILABLE",
    "gsda_sk_sig_shift_exp": "UNAVAILABLE",
}

_V3_DEFAULT_NUM_COLS: tuple[str, ...] = (
    "total_monitoring_well_count_v3",
    "total_trend_well_count_v3",
    "cgwb_trend_well_count",
    "cgwb_short_record_well_count",
    "cgwb_trend_median_m_yr",
    "cgwb_trend_std_m_yr",
    "cgwb_trend_iqr_m_yr",
    "cgwb_basin_series_slope_m_yr",
    "cgwb_sen_ci_low_m_yr",
    "cgwb_sen_ci_high_m_yr",
    "cgwb_well_ci_low_median_m_yr",
    "cgwb_well_ci_high_median_m_yr",
    "cgwb_seasonal_kendall_tau",
    "cgwb_seasonal_kendall_p",
    "cgwb_well_depth_median_m",
    "cgwb_pre_wl_median_mbgl",
    "cgwb_post_wl_median_mbgl",
    "cgwb_seasonal_recharge_median_m",
    "cgwb_sk_p_cov_adjusted_exp",
    "cgwb_sk_vif_exp",
    "gsda_trend_well_count",
    "gsda_short_record_well_count",
    "gsda_trend_median_m_yr",
    "gsda_trend_std_m_yr",
    "gsda_trend_iqr_m_yr",
    "gsda_basin_series_slope_m_yr",
    "gsda_sen_ci_low_m_yr",
    "gsda_sen_ci_high_m_yr",
    "gsda_well_ci_low_median_m_yr",
    "gsda_well_ci_high_median_m_yr",
    "gsda_seasonal_kendall_tau",
    "gsda_seasonal_kendall_p",
    "gsda_trend_2015_2023_mayjun_m_yr",
    "gsda_trend_may_only_m_yr",
    "gsda_well_depth_median_m",
    "gsda_pre_wl_median_mbgl",
    "gsda_post_wl_median_mbgl",
    "gsda_seasonal_recharge_median_m",
    "gsda_sk_p_cov_adjusted_exp",
    "gsda_sk_vif_exp",
)


def _apply_v3_defaults(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure expected v3 columns exist cleanly when optional v3 CSVs are absent."""
    out = df.copy()
    for col, val in _V3_DEFAULT_STR_COLS.items():
        if col not in out.columns:
            out[col] = val
    for col in _V3_DEFAULT_NUM_COLS:
        if col not in out.columns:
            out[col] = np.nan
    for bool_col, default_bool in (
        ("has_valid_premonsoon_trend_v3", False),
        ("mar_conflict_flag", False),
        ("phase7_mar_preserved_unmodified", True),
    ):
        if bool_col not in out.columns:
            out[bool_col] = default_bool
    return out


def _pivot_experimental_sk(sk_csv: Path) -> pd.DataFrame:
    """Pivot experimental Hirsch-Slack 1984 sensitivity CSV cleanly to per-HYBAS columns."""
    sk = pd.read_csv(sk_csv)
    piv_parts: list[pd.DataFrame] = []
    for agency, prefix in (("CGWB", "cgwb"), ("GSDA", "gsda")):
        sub = sk[sk["agency"] == agency][
            [
                "HYBAS_ID",
                "p_cov_adjusted_hs1984",
                "variance_inflation_factor",
                "sig_status_change",
            ]
        ].rename(
            columns={
                "p_cov_adjusted_hs1984": f"{prefix}_sk_p_cov_adjusted_exp",
                "variance_inflation_factor": f"{prefix}_sk_vif_exp",
                "sig_status_change": f"{prefix}_sk_sig_shift_exp",
            }
        )
        piv_parts.append(sub)
    merged = piv_parts[0].merge(piv_parts[1], on="HYBAS_ID", how="outer")
    return merged


def merge_v3_analytics(
    df_base: pd.DataFrame, project_root: Path
) -> tuple[pd.DataFrame, dict[str, bool]]:
    """Left-join optional Stage 2 v3 dual-agency GW and experimental SK sensitivity tables.

    Returns ``(enriched_df, availability_flags)`` without altering any Phase 7 baseline
    column (e.g., ``provisional_action_category_MAR``, ``gw_depth_trend_median_m_yr``).
    """
    gw_path = project_root / V3_GW_REL
    sk_path = project_root / V3_SK_REL
    flags = {
        "v3_gw_available": gw_path.is_file(),
        "v3_sk_exp_available": sk_path.is_file(),
    }

    if not flags["v3_gw_available"]:
        return _apply_v3_defaults(df_base), flags

    df_v3 = pd.read_csv(gw_path)
    # Exclude baseline duplicate columns already present in df_base so Phase 7 stays pristine
    drop_dups = [
        c
        for c in (
            "consensus_priority_tier_revised",
            "provisional_action_category_MAR",
            "provisional_action_category_SWH",
            "cgwb_monitoring_well_count",
            "gsda_monitoring_well_count",
        )
        if c in df_v3.columns and c in df_base.columns
    ]
    v3_cols = [c for c in df_v3.columns if c not in drop_dups]
    merged = df_base.merge(df_v3[v3_cols], on="HYBAS_ID", how="left")

    if flags["v3_sk_exp_available"]:
        sk_piv = _pivot_experimental_sk(sk_path)
        merged = merged.merge(sk_piv, on="HYBAS_ID", how="left")

    return _apply_v3_defaults(merged), flags


def load_provenance_status(project_root: Path) -> dict[str, Any]:
    """Load data provenance registry counts and locked baseline verification safely."""
    reg_path = project_root / "config" / "data_sources_registry.yaml"
    if not reg_path.is_file():
        return {
            "registry_available": False,
            "baseline_results": [],
            "baselines_all_pass": False,
            "raw_source_count": 0,
            "processed_asset_count": 0,
            "locked_asset_count": 0,
            "maharashtra_crs": "EPSG:32643",
        }

    registry = load_data_registry(registry_path=reg_path)
    baseline_results = verify_locked_baselines(project_root=project_root)
    return {
        "registry_available": True,
        "baseline_results": baseline_results,
        "baselines_all_pass": all(r["status"] == "PASS" for r in baseline_results),
        "raw_source_count": len(registry.get("raw_sources", [])),
        "processed_asset_count": len(registry.get("processed_assets", [])),
        "locked_asset_count": len(registry.get("locked_baseline_assets", [])),
        "maharashtra_crs": str(registry.get("maharashtra_crs", "EPSG:32643")),
    }


def compute_soil_mass_balance_stats(df: pd.DataFrame) -> dict[str, float | int]:
    """Compute topsoil sand+clay+silt mass conservation diagnostics across mapped catchments."""
    req = ("village_sand_0_5cm_g_kg", "village_clay_0_5cm_g_kg", "village_silt_0_5cm_g_kg")
    if not all(c in df.columns for c in req):
        return {"valid_count": 0, "pass_count": 0, "max_abs_err_g_kg": np.nan, "mean_sum_g_kg": np.nan}
    sub = df[list(req)].dropna()
    tex_sum = sub.sum(axis=1)
    abs_err = np.abs(tex_sum - 1000.0)
    return {
        "valid_count": int(len(sub)),
        "pass_count": int((abs_err <= 1.0).sum()),
        "max_abs_err_g_kg": float(abs_err.max()),
        "mean_sum_g_kg": float(tex_sum.mean()),
    }
