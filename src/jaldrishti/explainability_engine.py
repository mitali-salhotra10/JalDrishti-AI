"""
JalDrishti-AI: Explainability & Mathematical Proof Ledger Engine

Computes exact per-catchment mathematical decompositions for the Four-Pillar MCDA
model, consensus stability rules, MAR/SWH threshold screening gates, and empirical
groundwater monitoring reliability without modifying any locked baseline files.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from jaldrishti.mcda_sensitivity_engine import standard_min_max

# Exact 13 indicators across 4 pillars matching src/jaldrishti/mcda_sensitivity_engine.py
PILLAR_SPEC: Dict[str, Dict] = {
    "Climate_Stress": {
        "label": "Climate Stress",
        "s2_pillar_weight": 0.35,
        "indicators": [
            ("village_rainfall_baseline_mean_mm", "cost", "Baseline Rain (mm/yr)", 0.35),
            ("village_rainfall_cv_pct", "benefit", "Rainfall Variability CV (%)", 0.25),
            ("village_drought_years_count", "benefit", "Drought Years (2001-2025)", 0.25),
            ("village_rainfall_anomaly_2025_pct", "cost", "2025 Rain Anomaly (%)", 0.15),
        ],
    },
    "Agricultural_Demand": {
        "label": "Agricultural Demand",
        "s2_pillar_weight": 0.30,
        "indicators": [
            ("village_cropland_pct", "benefit", "Cropland Share (%)", 0.50),
            ("village_natural_veg_pct", "cost", "Natural Vegetation (%)", 0.30),
            ("village_built_up_pct", "benefit", "Built-up Area (%)", 0.20),
        ],
    },
    "Topographic_Runoff": {
        "label": "Topographic Runoff",
        "s2_pillar_weight": 0.20,
        "indicators": [
            ("village_slope_mean_deg", "benefit", "Mean Slope (deg)", 0.40),
            ("run_mm_syr", "benefit", "Runoff Depth (mm/yr)", 0.40),
            ("village_elevation_mean_m", "benefit", "Mean Elevation (m)", 0.20),
        ],
    },
    "Soil_Infiltration_Storage": {
        "label": "Soil & Storage",
        "s2_pillar_weight": 0.15,
        "indicators": [
            ("village_clay_0_5cm_g_kg", "benefit", "Topsoil Clay (g/kg)", 0.40),
            ("village_sand_0_5cm_g_kg", "cost", "Topsoil Sand (g/kg)", 0.30),
            ("village_soc_0_5cm_dg_kg", "benefit", "Soil Organic Carbon (dg/kg)", 0.30),
        ],
    },
}

PLANNING_SCENARIOS: List[Tuple[str, str]] = [
    ("rank_S1_Equal_Pillars", "S1 Equal"),
    ("rank_S2_AHP_Expert", "S2 AHP"),
    ("rank_S4_Managed_Aquifer_Recharge", "S4 MAR"),
    ("rank_S5_Surface_Water_Harvesting", "S5 SWH"),
    ("rank_S7_Winsorized_AHP", "S7 Winsorized"),
]


def get_project_root() -> Path:
    current = Path(__file__).resolve().parent
    for parent in [current] + list(current.parents):
        if (parent / "pyproject.toml").exists() or (parent / ".git").exists() or (parent / "data").exists():
            return parent
    return Path.cwd()


def _format_gw_reliability(total_wells: int, trend_wells: int, trend_std: float) -> str:
    if total_wells <= 0:
        return "Unmonitored (0 wells)"
    if trend_wells <= 0:
        return f"Inconclusive ({total_wells} wells, <5 yrs record)"
    std_val = 0.0 if pd.isna(trend_std) else float(trend_std)
    if trend_wells >= 5:
        return f"Strong ({trend_wells} trend wells, SD {std_val:.2f} m/yr)"
    if trend_wells >= 2:
        return f"Moderate ({trend_wells} trend wells, SD {std_val:.2f} m/yr)"
    return f"Low Sample (1 trend well out of {total_wells})"


def _build_mar_gate_trace(row: pd.Series) -> Tuple[str, str]:
    cov_pct = float(row.get("village_coverage_pct", 0.0))
    cov_flag = str(row.get("village_coverage_flag", "")).strip()
    is_low_cov = (cov_flag in ["partial_border", "transboundary_uncovered"]) or (cov_pct < 50.0)
    wells = int(row.get("total_monitoring_well_count", 0))
    tier_rev = str(row.get("consensus_priority_tier_revised", ""))
    is_tier1 = "Tier 1" in tier_rev
    trend = row.get("gw_depth_trend_median_m_yr")
    sand = float(row.get("village_sand_0_5cm_g_kg", 250.0)) if pd.notna(row.get("village_sand_0_5cm_g_kg")) else 250.0
    infil = float(row.get("village_infiltration_proxy", 1.0)) if pd.notna(row.get("village_infiltration_proxy")) else 1.0

    g1 = f"G1 Coverage {cov_pct:.1f}% >= 50% ({'PASS' if not is_low_cov else 'FAIL'})"
    g2 = f"G2 Wells {wells} >= 2 ({'PASS' if wells >= 2 else 'FAIL'})"
    g3 = f"G3 Tier 1 Consensus ({'PASS' if is_tier1 else 'FAIL'})"
    if pd.isna(trend):
        g4 = "G4 GW Trend >= 5yr (INCONCLUSIVE)"
    elif float(trend) > 0:
        g4 = f"G4 GW Depletion +{float(trend):.3f} > 0 m/yr (PASS)"
    else:
        g4 = f"G4 GW Recovery {float(trend):.3f} <= 0 m/yr (CONFLICT)"

    if not is_low_cov and wells >= 2 and is_tier1 and pd.notna(trend) and float(trend) > 0:
        if sand >= 280.0 or infil >= 1.0:
            sub = f"Tech: Surface Infiltration (Sand {sand:.0f} g/kg, Perm. Index {infil:.2f} ratio)"
        else:
            sub = f"Tech: Subsurface Shafts (Clay cap, Perm. Index {infil:.2f} ratio)"
        summary = "ELIGIBLE (Cat A) — All 4 hydrogeological & monitoring gates passed"
    elif is_low_cov or wells < 2:
        sub = "Blocked by insufficient monitoring/coverage"
        summary = "DATA GAP (Cat D) — Requires >=2 wells & >=50% coverage"
    elif not is_tier1:
        sub = "Non-Tier-1 macro priority"
        summary = "NON-TIER-1 (Cat C) — Not in top consensus tier"
    else:
        sub = "Trend does not confirm active depletion"
        summary = "CONFLICT / INCONCLUSIVE (Cat C) — Field survey required"

    return f"{g1} | {g2} | {g3} | {g4} | {sub}", summary


def _build_swh_gate_trace(row: pd.Series) -> Tuple[str, str]:
    cov_pct = float(row.get("village_coverage_pct", 0.0))
    cov_flag = str(row.get("village_coverage_flag", "")).strip()
    is_low_cov = (cov_flag in ["partial_border", "transboundary_uncovered"]) or (cov_pct < 50.0)
    tier_rev = str(row.get("consensus_priority_tier_revised", ""))
    is_tier1 = "Tier 1" in tier_rev
    clay = float(row.get("village_clay_0_5cm_g_kg", 350.0)) if pd.notna(row.get("village_clay_0_5cm_g_kg")) else 350.0
    cropland = float(row.get("village_cropland_pct", 50.0)) if pd.notna(row.get("village_cropland_pct")) else 50.0

    g1 = f"G1 Coverage {cov_pct:.1f}% >= 50% ({'PASS' if not is_low_cov else 'FAIL'})"
    g2 = f"G2 Tier 1 Consensus ({'PASS' if is_tier1 else 'FAIL'})"
    g3 = f"G3 Clay Retention {clay:.0f} >= 280 g/kg ({'PASS' if clay >= 280.0 else 'FAIL'})"
    g4 = f"G4 Vertisol+Cropland ({clay:.0f}>=380 & {cropland:.1f}%>=60%: {'OPTIMAL' if (clay >= 380.0 and cropland >= 60.0) else 'STANDARD'})"

    if not is_low_cov and is_tier1 and clay >= 280.0:
        summary = "ELIGIBLE (Cat A) — Impermeable clay retention & runoff priority passed"
    elif is_low_cov:
        summary = "DATA GAP (Cat D) — Low village mapping coverage (<50%)"
    elif not is_tier1:
        summary = "NON-TIER-1 (Cat C) — Not in top consensus tier"
    else:
        summary = "CONFLICT (Cat C) — Coarse soil seepage risk (clay < 280 g/kg)"

    return f"{g1} | {g2} | {g3} | {g4}", summary


def build_proof_ledger(project_root: Path | None = None, write_csv: bool = True) -> pd.DataFrame:
    """
    Build the complete 518-catchment mathematical proof & explainability ledger.
    Reproduces the exact 13-indicator normalization from mcda_sensitivity_engine.py
    and appends pillar sub-scores, exact indicator contributions, consensus verdicts,
    MAR/SWH threshold gate traces, and groundwater reliability stats.
    """
    if project_root is None:
        project_root = get_project_root()

    processed_dir = project_root / "data" / "processed"
    df_v2 = pd.read_csv(processed_dir / "jaldrishti_watersheds_with_village_indicators_v2.csv")
    df_audit = pd.read_csv(processed_dir / "jaldrishti_consensus_priority_audit.csv")
    df_eval = pd.read_csv(processed_dir / "jaldrishti_phase7_evidence_assessment.csv")
    df_gw = pd.read_csv(processed_dir / "jaldrishti_groundwater_validation_results.csv")

    # Impute missing values identically to mcda_sensitivity_engine.py and track imputed flags
    df_imp = df_v2.copy()
    imputed_flags: Dict[int, List[str]] = {int(h): [] for h in df_imp["HYBAS_ID"]}
    norm_vals: Dict[str, np.ndarray] = {}
    pct_stress: Dict[str, np.ndarray] = {}

    for p_key, p_cfg in PILLAR_SPEC.items():
        for col, direction, label, _ in p_cfg["indicators"]:
            na_mask = df_imp[col].isna()
            if na_mask.any():
                for hid in df_imp.loc[na_mask, "HYBAS_ID"]:
                    imputed_flags[int(hid)].append(label)
            med = df_imp[col].median()
            df_imp[col] = df_imp[col].fillna(med)
            vals = df_imp[col].values.astype(float)
            n_arr = standard_min_max(vals, direction)
            norm_vals[col] = n_arr
            # Percentile rank of stress (0-100, higher = more stressed than X% of catchments)
            pct_stress[col] = pd.Series(n_arr).rank(pct=True, method="average").values * 100.0

    # Compute exact Pillar Sub-Scores (0-100) and Exact S2 AHP Contributions (sum == score_S2_AHP_Expert)
    df_out = pd.DataFrame({"HYBAS_ID": df_imp["HYBAS_ID"].astype(int)})

    pillar_contrib_cols = []
    ind_contrib_cols: List[Tuple[str, str, str, float]] = []

    for p_key, p_cfg in PILLAR_SPEC.items():
        p_w = p_cfg["s2_pillar_weight"]
        p_sub = np.zeros(len(df_imp), dtype=float)
        for col, direction, label, w_within in p_cfg["indicators"]:
            w_global = p_w * w_within
            n_arr = norm_vals[col]
            p_sub += w_within * n_arr

            df_out[f"norm_{col}"] = np.round(n_arr * 100.0, 2)
            df_out[f"pct_stress_{col}"] = np.round(pct_stress[col], 1)
            contrib_col = f"contrib_s2_{col}"
            df_out[contrib_col] = np.round(w_global * n_arr * 100.0, 4)
            ind_contrib_cols.append((col, contrib_col, label, w_global))

        sub_col = f"pillar_score_{p_key.lower()}"
        contrib_p_col = f"pillar_contrib_s2_{p_key.lower()}"
        df_out[sub_col] = np.round(p_sub * 100.0, 2)
        df_out[contrib_p_col] = np.round(p_w * p_sub * 100.0, 2)
        pillar_contrib_cols.append(contrib_p_col)

    df_out["reconstructed_s2_score"] = np.round(
        df_out[[c[1] for c in ind_contrib_cols]].sum(axis=1), 2
    )

    # Merge consensus audit, phase7 evaluation, and gw validation stats
    audit_cols = [
        "HYBAS_ID", "rank_S1_Equal_Pillars", "rank_S2_AHP_Expert",
        "rank_S3_Shannon_Entropy", "rank_S4_Managed_Aquifer_Recharge",
        "rank_S5_Surface_Water_Harvesting", "rank_S6_Robust_Core_Ex_Border",
        "rank_S7_Winsorized_AHP", "rank_median_planning", "rank_iqr_planning",
        "rank_std_planning", "top20pct_count_planning",
        "village_coverage_pct", "village_coverage_flag",
        "village_sand_0_5cm_g_kg", "village_clay_0_5cm_g_kg",
        "village_infiltration_proxy", "village_cropland_pct",
    ]
    eval_cols = [
        "HYBAS_ID", "score_S2_AHP_Expert", "consensus_priority_tier_revised",
        "total_monitoring_well_count", "gw_depth_trend_median_m_yr",
        "provisional_action_category_MAR", "provisional_action_category_SWH",
    ]
    gw_cols = [
        "HYBAS_ID", "obs_well_count", "wells_with_trend_count", "gw_depth_trend_std_m_yr"
    ]

    merged = (
        df_out.merge(df_audit[audit_cols], on="HYBAS_ID", how="left")
        .merge(df_eval[eval_cols], on="HYBAS_ID", how="left")
        .merge(df_gw[gw_cols], on="HYBAS_ID", how="left")
    )
    merged["wells_with_trend_count"] = merged["wells_with_trend_count"].fillna(0).astype(int)
    merged["obs_well_count"] = merged["obs_well_count"].fillna(0).astype(int)

    # Verify exact match with authoritative S2 score
    score_diff = np.abs(merged["reconstructed_s2_score"] - merged["score_S2_AHP_Expert"]).max()
    if score_diff > 0.05:
        raise ValueError(f"Reconstructed S2 score diverged from baseline by {score_diff:.4f}")

    # Compute top-3 mathematical drivers & consensus / gate proofs per catchment
    top_d1, top_d2, top_d3, top_mit, top_summary = [], [], [], [], []
    scen_top20_lists, cons_verdicts = [], []
    border_flags, border_details = [], []
    mar_traces, mar_summaries, swh_traces, swh_summaries = [], [], [], []
    gw_rels, imputed_notes = [], []

    for idx, row in merged.iterrows():
        hid = int(row["HYBAS_ID"])
        # Rank 13 indicators by normalized stress score * weight (exact contribution)
        contribs = []
        for raw_col, c_col, label, w_glob in ind_contrib_cols:
            norm_s = float(row[f"norm_{raw_col}"])
            pct_s = float(row[f"pct_stress_{raw_col}"])
            pts = float(row[c_col])
            raw_v = float(df_imp.loc[df_imp["HYBAS_ID"] == hid, raw_col].iloc[0])
            contribs.append((pts, norm_s, pct_s, label, raw_v, w_glob * 100.0))

        # Top contributors by share of max possible weight (norm_s * weight)
        by_pts = sorted(contribs, key=lambda x: x[0], reverse=True)
        by_low_stress = sorted(contribs, key=lambda x: x[1])

        def fmt_driver(item):
            pts, norm_s, pct_s, lbl, raw_v, max_pts = item
            return f"{lbl}: {raw_v:.1f} (+{pts:.2f}/{max_pts:.2f} pts, {pct_s:.0f}th pct stress)"

        top_d1.append(fmt_driver(by_pts[0]))
        top_d2.append(fmt_driver(by_pts[1]))
        top_d3.append(fmt_driver(by_pts[2]))
        top_mit.append(fmt_driver(by_low_stress[0]))
        top_summary.append(
            f"1) {by_pts[0][3]} (+{by_pts[0][0]:.1f} pts); "
            f"2) {by_pts[1][3]} (+{by_pts[1][0]:.1f} pts); "
            f"3) {by_pts[2][3]} (+{by_pts[2][0]:.1f} pts)"
        )

        # Consensus Rule Proof
        in_top20 = [lbl for col_r, lbl in PLANNING_SCENARIOS if int(row[col_r]) <= 104]
        t20_cnt = int(row["top20pct_count_planning"])
        med_r = float(row["rank_median_planning"])
        scen_top20_lists.append(", ".join(in_top20) if in_top20 else "None")
        if t20_cnt >= 4 and med_r <= 104:
            cons_verdicts.append(
                f"TIER 1 PASS: Top 20% in {t20_cnt}/5 scenarios (>=4 req) & Median Rank #{med_r:.0f} (<=104 req)"
            )
        elif t20_cnt >= 2 or med_r <= 180:
            cons_verdicts.append(
                f"TIER 2: Top 20% in {t20_cnt}/5 scenarios & Median Rank #{med_r:.0f} (Specialized / Moderate)"
            )
        else:
            cons_verdicts.append(
                f"TIER 3: Top 20% in {t20_cnt}/5 scenarios & Median Rank #{med_r:.0f} (Baseline Conservation)"
            )

        # Border Coverage Caveat
        cov_pct = float(row["village_coverage_pct"])
        cov_flag = str(row["village_coverage_flag"])
        is_border = cov_pct < 90.0 or cov_flag != "full_coverage"
        border_flags.append(bool(is_border))
        if is_border:
            s6_r = row["rank_S6_Robust_Core_Ex_Border"]
            s6_note = f"Excluded from Core S6 (cov < 90%)" if pd.isna(s6_r) or cov_pct < 90.0 else f"S6 Core Rank #{int(s6_r)}"
            border_details.append(
                f"Edge/Partial Basin: {cov_pct:.1f}% Maharashtra village coverage ({cov_flag}); {s6_note}."
            )
        else:
            border_details.append(
                f"Full Internal Coverage ({cov_pct:.1f}%); Core S6 Rank #{int(row['rank_S6_Robust_Core_Ex_Border'])}."
            )

        # MAR & SWH Gates
        mt, ms = _build_mar_gate_trace(row)
        st_trace, ss = _build_swh_gate_trace(row)
        mar_traces.append(mt)
        mar_summaries.append(ms)
        swh_traces.append(st_trace)
        swh_summaries.append(ss)

        # Groundwater reliability
        gw_rels.append(
            _format_gw_reliability(
                int(row["total_monitoring_well_count"]),
                int(row["wells_with_trend_count"]),
                row["gw_depth_trend_std_m_yr"],
            )
        )

        # Imputed note
        imp_list = imputed_flags[hid]
        imputed_notes.append(", ".join(imp_list) if imp_list else "None (100% observed)")

    merged["top_driver_1"] = top_d1
    merged["top_driver_2"] = top_d2
    merged["top_driver_3"] = top_d3
    merged["top_mitigator_1"] = top_mit
    merged["top_drivers_summary"] = top_summary
    merged["scenarios_in_top20pct"] = scen_top20_lists
    merged["consensus_rule_verdict"] = cons_verdicts
    merged["border_edge_caveat_flag"] = border_flags
    merged["border_caveat_detail"] = border_details
    merged["mar_gate_trace"] = mar_traces
    merged["mar_gate_summary"] = mar_summaries
    merged["swh_gate_trace"] = swh_traces
    merged["swh_gate_summary"] = swh_summaries
    merged["gw_reliability_label"] = gw_rels
    merged["imputed_indicators_note"] = imputed_notes

    # Drop duplicate columns already in eval/audit so the proof ledger stays clean and unambiguous
    keep_cols = (
        ["HYBAS_ID", "reconstructed_s2_score"]
        + [f"pillar_score_{k.lower()}" for k in PILLAR_SPEC]
        + [f"pillar_contrib_s2_{k.lower()}" for k in PILLAR_SPEC]
        + [f"norm_{c[0]}" for c in ind_contrib_cols]
        + [f"pct_stress_{c[0]}" for c in ind_contrib_cols]
        + [c[1] for c in ind_contrib_cols]
        + [
            "wells_with_trend_count", "gw_depth_trend_std_m_yr", "gw_reliability_label",
            "top_driver_1", "top_driver_2", "top_driver_3", "top_mitigator_1", "top_drivers_summary",
            "scenarios_in_top20pct", "consensus_rule_verdict",
            "border_edge_caveat_flag", "border_caveat_detail",
            "mar_gate_trace", "mar_gate_summary", "swh_gate_trace", "swh_gate_summary",
            "imputed_indicators_note",
        ]
    )
    ledger = merged[keep_cols].copy()

    if write_csv:
        out_path = processed_dir / "jaldrishti_catchment_proof_ledger.csv"
        ledger.to_csv(out_path, index=False)
        print(f"[SUCCESS] Generated {out_path.name}: {len(ledger)} rows x {ledger.shape[1]} cols (max S2 diff={score_diff:.4f})")

    return ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build JalDrishti-AI Catchment Proof Ledger")
    parser.add_argument("--root", type=str, default=None, help="Project root path")
    args = parser.parse_args()
    build_proof_ledger(project_root=Path(args.root) if args.root else None)
