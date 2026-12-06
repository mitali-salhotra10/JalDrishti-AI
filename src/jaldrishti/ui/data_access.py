"""Source-grounded data loading, plain-language mapping, and AHP verification."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pandas as pd
import streamlit as st

from jaldrishti.dashboard_v3_data import (
    compute_soil_mass_balance_stats,
    load_provenance_status,
    merge_v3_analytics,
)
from jaldrishti.explainability_engine import PILLAR_SPEC, build_proof_ledger
from jaldrishti.intervention_priority import assess_watershed_interventions
from jaldrishti.ui.theme import PALETTE

# Plain-language groundwater conflict classifications mapped 1:1 from internal v3 codes
GW_PLAIN_MAP: dict[str, tuple[str, str, str]] = {
    "CONCORDANT_DEPLETING": (
        "Both agencies indicate declining groundwater",
        PALETTE["red"],
        "Pre-monsoon depths are getting deeper over time in both monitoring networks.",
    ),
    "AGENCY_DEPTH_CONFLICT": (
        "Monitoring agencies show different trends",
        PALETTE["amber"],
        "Deep borewells and shallow village dug wells point in different directions across depths or years.",
    ),
    "CONCORDANT_NON_DEPLETING": (
        "Both agencies indicate no decline",
        PALETTE["forest"],
        "Observed pre-monsoon groundwater levels are stable or rising in both monitoring networks.",
    ),
    "SINGLE_WELL_OR_SPARSE": (
        "Limited monitoring evidence",
        PALETTE["cgwb_blue"],
        "Only a single station or one agency has usable multi-year records; confidence is constrained.",
    ),
    "UNMONITORED_OR_NO_TREND": (
        "No usable monitoring evidence",
        PALETTE["slate"],
        "No 5+ year continuous well record exists here. Missing evidence does not mean groundwater is stable.",
    ),
    "UNAVAILABLE_V3_FALLBACK": (
        "Agency comparison data unavailable",
        PALETTE["slate"],
        "Extended agency-stratified groundwater table is not present; baseline summary shown.",
    ),
}

PILLAR_PLAIN_META: list[dict[str, Any]] = [
    {
        "key": "Climate_Stress",
        "contrib_col": "pillar_contrib_s2_climate_stress",
        "score_col": "pillar_score_climate_stress",
        "label": "Climate stress",
        "max_pts": 35.0,
        "tooltip": (
            "Weighted up to 35 points from baseline rainfall deficit, rainfall variability (CV), "
            "2001–2025 drought-year count, and 2025 rainfall anomaly."
        ),
    },
    {
        "key": "Agricultural_Demand",
        "contrib_col": "pillar_contrib_s2_agricultural_demand",
        "score_col": "pillar_score_agricultural_demand",
        "label": "Agricultural vulnerability",
        "max_pts": 30.0,
        "tooltip": (
            "Weighted up to 30 points from cropland share (water demand pressure), low natural vegetation cover, "
            "and built-up land fraction."
        ),
    },
    {
        "key": "Topographic_Runoff",
        "contrib_col": "pillar_contrib_s2_topographic_runoff",
        "score_col": "pillar_score_topographic_runoff",
        "label": "Runoff",
        "max_pts": 20.0,
        "tooltip": (
            "Weighted up to 20 points from mean slope, natural runoff depth, and elevation — "
            "reflecting seasonal storm runoff potential."
        ),
    },
    {
        "key": "Soil_Infiltration_Storage",
        "contrib_col": "pillar_contrib_s2_soil_infiltration_storage",
        "score_col": "pillar_score_soil_infiltration_storage",
        "label": "Soil storage & texture",
        "max_pts": 15.0,
        "tooltip": (
            "Weighted up to 15 points from topsoil clay, low sand fraction, and soil organic carbon (0–5 cm) — "
            "capturing moisture-holding vs. drainage traits."
        ),
    },
]

SCENARIO_DEFINITIONS: list[dict[str, str]] = [
    {"code": "S1", "score_col": "score_S1_Equal_Pillars", "rank_col": "rank_S1_Equal_Pillars", "name": "S1 Equal Pillars", "planning": "Yes", "summary": "Equal 25% weight on each of the four pillars."},
    {"code": "S2", "score_col": "score_S2_AHP_Expert", "rank_col": "rank_S2_AHP_Expert", "name": "S2 Expert AHP", "planning": "Yes", "summary": "Domain-weighted priority (35% Climate, 30% Ag, 20% Runoff, 15% Soil)."},
    {"code": "S3", "score_col": "score_S3_Shannon_Entropy", "rank_col": "rank_S3_Shannon_Entropy", "name": "S3 Shannon Entropy", "planning": "No (sensitivity)", "summary": "Data-dispersion weights; excluded from planning consensus due to coastal runoff skew."},
    {"code": "S4", "score_col": "score_S4_Managed_Aquifer_Recharge", "rank_col": "rank_S4_Managed_Aquifer_Recharge", "name": "S4 MAR Focus", "planning": "Yes", "summary": "Higher soil infiltration weighting with permeable sand prioritized."},
    {"code": "S5", "score_col": "score_S5_Surface_Water_Harvesting", "rank_col": "rank_S5_Surface_Water_Harvesting", "name": "S5 SWH Focus", "planning": "Yes", "summary": "Higher runoff and clay retention weighting for surface check dams."},
    {"code": "S6", "score_col": "score_S6_Robust_Core_Ex_Border", "rank_col": "rank_S6_Robust_Core_Ex_Border", "name": "S6 Interior Core (>=90% cov.)", "planning": "No (402 basins)", "summary": "AHP run strictly on 402 full-coverage non-border basins; partial borders unranked."},
    {"code": "S7", "score_col": "score_S7_Winsorized_AHP", "rank_col": "rank_S7_Winsorized_AHP", "name": "S7 Winsorized AHP", "planning": "Yes", "summary": "AHP with 1st–99th percentile outlier clipping to check plateau rank robustness."},
]


def tier_key_from_str(tier_str: str) -> str:
    s = str(tier_str)
    if "Tier 1" in s:
        return "Tier 1"
    if "Tier 2" in s:
        return "Tier 2"
    return "Tier 3"


def confidence_key_from_str(conf_str: str) -> str:
    s = str(conf_str)
    if "High" in s:
        return "High"
    if "Moderate" in s:
        return "Medium"
    return "Low"


def classify_rank_stability_plain(row: pd.Series) -> tuple[str, str]:
    """Map stored IQR and SD across the 5 planning scenarios to plain-language labels."""
    iqr = float(row.get("rank_iqr_planning", 0.0) or 0.0)
    std = float(row.get("rank_std_planning", 0.0) or 0.0)
    if iqr <= 25.0 and std <= 20.0:
        return (
            "Consistently high priority" if "Tier 1" in str(row.get("tier_key", "")) else "Consistently ranked",
            f"Rank shifts very little across planning weightings (spread IQR {iqr:.0f} ranks, SD {std:.1f}).",
        )
    if iqr <= 60.0 and std <= 45.0:
        return (
            "Priority varies across scenarios",
            f"Moderate sensitivity to weighting choices (IQR {iqr:.0f} ranks, SD {std:.1f}).",
        )
    return (
        "Less consistent priority",
        f"Ranking depends strongly on whether recharge or surface runoff is emphasized (IQR {iqr:.0f} ranks, SD {std:.1f}).",
    )


def classify_monitoring_coverage(row: pd.Series) -> str:
    """Three-tier monitoring coverage status preserving no-data vs limited distinction."""
    wells = int(row.get("total_monitoring_well_count", 0) or 0)
    if wells <= 0:
        return "No monitoring"
    c_cls = str(row.get("conflict_class", ""))
    has_trend = bool(row.get("has_valid_premonsoon_trend_v3", False))
    if not has_trend or c_cls == "SINGLE_WELL_OR_SPARSE":
        return "Limited monitoring"
    return "Monitoring available"


def format_trend_plain(val: Any) -> str:
    if pd.isna(val):
        return "No >=5-year pre-monsoon record"
    v = float(val)
    if v > 0.05:
        return f"Declining faster ({v:+.3f} m/yr deeper)"
    if v > 0.0:
        return f"Declining slowly ({v:+.3f} m/yr deeper)"
    if v >= -0.05:
        return f"Near stable ({v:+.3f} m/yr)"
    return f"Rising water level ({v:+.3f} m/yr shallower)"


def short_mar_status(val: str) -> str:
    s = str(val)
    if "Category A" in s:
        return "Candidate (Category A)"
    if "Category D" in s:
        return "Data Gap (Category D)"
    return "Not Screened In (Category C)"


def short_swh_status(val: str) -> str:
    s = str(val)
    if "Category A" in s:
        return "Candidate (Category A)"
    if "Category D" in s:
        return "Data Gap (Category D)"
    return "Not Screened In (Category C)"


def compute_authoritative_ahp_verification() -> dict[str, Any]:
    """Independently compute eigenvalue, CI, CR, and priority vector from the 4x4 matrix."""
    A = np.array(
        [
            [1.0, 1.25, 1.75, 2.25],
            [1 / 1.25, 1.0, 1.50, 2.00],
            [1 / 1.75, 1 / 1.50, 1.0, 1 / 0.75],
            [1 / 2.25, 1 / 2.00, 0.75, 1.0],
        ],
        dtype=float,
    )
    vals, vecs = np.linalg.eig(A)
    max_idx = int(np.argmax(np.real(vals)))
    lambda_max = float(np.real(vals[max_idx]))
    n = 4
    ri = 0.90
    ci = (lambda_max - n) / (n - 1)
    cr = ci / ri
    vec = np.real(vecs[:, max_idx])
    vec = vec / np.sum(vec)
    return {
        "matrix": A,
        "lambda_max": lambda_max,
        "ci": ci,
        "ri": ri,
        "cr_exact": cr,
        "weights_eigen": vec.tolist(),
        "weights_implemented": [
            PILLAR_SPEC["Climate_Stress"]["s2_pillar_weight"],
            PILLAR_SPEC["Agricultural_Demand"]["s2_pillar_weight"],
            PILLAR_SPEC["Topographic_Runoff"]["s2_pillar_weight"],
            PILLAR_SPEC["Soil_Infiltration_Storage"]["s2_pillar_weight"],
        ],
    }


@st.cache_data(show_spinner=False)
def load_dashboard_data(project_root: Path) -> tuple[pd.DataFrame, gpd.GeoDataFrame, gpd.GeoDataFrame]:
    """Load and merge all verified datasets plus catchment-approximated district outlines."""
    data_dir = project_root / "data" / "processed"
    df_eval = pd.read_csv(data_dir / "jaldrishti_phase7_evidence_assessment.csv")
    df_audit = pd.read_csv(data_dir / "jaldrishti_consensus_priority_audit.csv")
    df_infra = pd.read_csv(data_dir / "jaldrishti_infrastructure_by_catchment.csv")
    df_v2 = pd.read_csv(data_dir / "jaldrishti_watersheds_with_village_indicators_v2.csv")
    names_csv = data_dir / "jaldrishti_catchment_geographic_names.csv"
    proof_csv = data_dir / "jaldrishti_catchment_proof_ledger.csv"

    audit_extra_cols = [
        "HYBAS_ID", "village_coverage_pct", "village_coverage_flag",
        "village_sand_0_5cm_g_kg", "village_clay_0_5cm_g_kg",
        "village_soc_0_5cm_dg_kg", "village_infiltration_proxy",
        "score_S1_Equal_Pillars", "rank_S1_Equal_Pillars",
        "rank_S2_AHP_Expert",
        "score_S3_Shannon_Entropy", "rank_S3_Shannon_Entropy",
        "rank_S4_Managed_Aquifer_Recharge", "rank_S5_Surface_Water_Harvesting",
        "score_S6_Robust_Core_Ex_Border", "rank_S6_Robust_Core_Ex_Border",
        "score_S7_Winsorized_AHP", "rank_S7_Winsorized_AHP",
        "mean_rank_all_scenarios", "rank_std_all_scenarios",
        "rank_mean_planning", "rank_std_planning", "rank_iqr_planning",
        "top20pct_count_planning", "village_rainfall_cv_pct", "village_natural_veg_pct",
    ]
    avail_audit = [c for c in audit_extra_cols if c in df_audit.columns]
    df = df_eval.merge(df_audit[avail_audit], on="HYBAS_ID", how="left")
    for base_c in (
        "score_S1_Equal_Pillars",
        "rank_S4_Managed_Aquifer_Recharge",
        "rank_S5_Surface_Water_Harvesting",
        "score_S7_Winsorized_AHP",
    ):
        if base_c not in df.columns and f"{base_c}_x" in df.columns:
            df[base_c] = df[f"{base_c}_x"]

    v2_cols = [
        "HYBAS_ID", "village_count_intersecting", "village_silt_0_5cm_g_kg",
        "village_rainfall_baseline_mean_mm", "village_rainfall_anomaly_2025_pct",
        "village_drought_years_count", "village_drought_frequency_pct",
        "village_slope_mean_deg", "village_elevation_mean_m",
        "village_cropland_pct", "village_built_up_pct", "run_mm_syr",
    ]
    df = df.merge(df_v2[[c for c in v2_cols if c in df_v2.columns]], on="HYBAS_ID", how="left")

    infra_cols = [
        "HYBAS_ID", "inventory_status", "inventory_data_policy",
        "inventory_confidence", "monitoring_network_coverage_flag",
    ]
    for c in (
        "structure_count_total",
        "structure_count_check_dam",
        "structure_count_percolation_tank",
        "structure_count_farm_pond",
        "designed_storage_capacity_m3",
    ):
        if c in df_infra.columns:
            infra_cols.append(c)
    df = df.merge(df_infra[infra_cols], on="HYBAS_ID", how="left")

    if proof_csv.is_file():
        df_proof = pd.read_csv(proof_csv)
    else:
        df_proof = build_proof_ledger(project_root=project_root, write_csv=False)
    df = df.merge(df_proof, on="HYBAS_ID", how="left")

    if names_csv.is_file():
        df_names = pd.read_csv(names_csv)
        name_cols = [c for c in ("HYBAS_ID", "district", "taluka", "primary_village", "display_area_name") if c in df_names.columns]
        df = df.merge(
            df_names[name_cols],
            on="HYBAS_ID",
            how="left",
        )
    else:
        df["district"] = "Maharashtra"
        df["taluka"] = "Unclassified"
        df["primary_village"] = ""
        df["display_area_name"] = "Watershed " + df["HYBAS_ID"].astype(str)

    df["district"] = df["district"].fillna("Maharashtra")
    df["taluka"] = df["taluka"].fillna("")
    if "primary_village" not in df.columns:
        df["primary_village"] = ""
    df["primary_village"] = df["primary_village"].fillna("").astype(str).str.strip()
    df["display_area_name"] = df["display_area_name"].fillna("Watershed " + df["HYBAS_ID"].astype(str))

    df["tier_key"] = df["consensus_priority_tier_revised"].apply(tier_key_from_str)
    tier_plain_map = {"Tier 1": "High need", "Tier 2": "Medium need", "Tier 3": "Lower need"}
    df["plain_tier_label"] = df["tier_key"].map(lambda k: tier_plain_map.get(str(k), "Lower need"))

    # Sequential deterministic 1..N priority order (Tier 1 first, zero gaps, zero ties)
    tier_order_map = {"Tier 1": 0, "Tier 2": 1, "Tier 3": 2}
    sort_df = pd.DataFrame(
        {
            "_tier": df["tier_key"].map(lambda k: tier_order_map.get(str(k), 2)),
            "_med": pd.to_numeric(df.get("rank_median_planning"), errors="coerce").fillna(9999.0),
            "_mean": pd.to_numeric(df.get("rank_mean_planning"), errors="coerce").fillna(9999.0),
            "_s2": pd.to_numeric(df.get("rank_S2_AHP_Expert"), errors="coerce").fillna(9999.0),
            "_id": df["HYBAS_ID"].astype(int),
        },
        index=df.index,
    )
    ordered_idx = sort_df.sort_values(["_tier", "_med", "_mean", "_s2", "_id"]).index
    rank_series = pd.Series(range(1, len(df) + 1), index=ordered_idx, dtype=int)
    df["display_rank"] = rank_series.reindex(df.index).astype(int)

    # Disambiguated plain-language place labels where taluka+district spans multiple basins
    name_counts = df["display_area_name"].value_counts()
    combo_labels = []
    short_names = []
    for _, r in df.iterrows():
        base_name = str(r["display_area_name"])
        dist = str(r["district"])
        tal = str(r["taluka"]).strip()
        vil = str(r["primary_village"]).strip()
        base_short = base_name.replace(f", {dist}", "").strip() if f", {dist}" in base_name else base_name
        if int(name_counts.get(base_name, 1)) > 1 and vil and vil.lower() != base_short.lower():
            short = f"{base_short} ({vil})"
            full = f"{short}, {dist}" if dist and dist not in short else short
        else:
            short = base_short
            full = base_name
        combo_labels.append(full)
        short_names.append(short)

    # Break any remaining rare 2-3 basin village-name ties using sequential rank
    label_counts = pd.Series(combo_labels).value_counts()
    unique_labels = []
    unique_shorts = []
    for idx_pos, (full, short) in enumerate(zip(combo_labels, short_names)):
        drank = int(df["display_rank"].iloc[idx_pos])
        dist = str(df["district"].iloc[idx_pos])
        if int(label_counts.get(full, 1)) > 1:
            short_u = f"{short} · Area {drank}"
            full_u = f"{short_u}, {dist}"
        else:
            short_u = short
            full_u = full
        unique_labels.append(full_u)
        unique_shorts.append(short_u)
    df["unique_area_label"] = unique_labels
    df["unique_short_name"] = unique_shorts

    df["confidence_tier"] = df["evidence_confidence_level"].apply(confidence_key_from_str)
    df["needs_recharge"] = df["provisional_action_category_MAR"].str.contains("Category A", na=False)
    df["needs_harvesting"] = df["provisional_action_category_SWH"].str.contains("Category A", na=False)
    df["mar_short"] = df["provisional_action_category_MAR"].apply(short_mar_status)
    df["swh_short"] = df["provisional_action_category_SWH"].apply(short_swh_status)

    df, _ = merge_v3_analytics(df, project_root=project_root)

    spatial_v1_csv = project_root / "data" / "processed" / "v3" / "jaldrishti_intervention_spatial_v1.csv"
    if spatial_v1_csv.is_file():
        df_sp = pd.read_csv(spatial_v1_csv)
        sp_cols = [c for c in df_sp.columns if c == "HYBAS_ID" or c not in df.columns]
        df = df.merge(df_sp[sp_cols], on="HYBAS_ID", how="left")

    df["gw_plain_status"] = df["conflict_class"].apply(
        lambda c: GW_PLAIN_MAP.get(str(c), (str(c), PALETTE["slate"], ""))[0]
    )
    df["monitoring_coverage_tier"] = df.apply(classify_monitoring_coverage, axis=1)

    stab = [classify_rank_stability_plain(r) for _, r in df.iterrows()]
    df["stability_plain"] = [s[0] for s in stab]
    df["stability_detail"] = [s[1] for s in stab]

    gdf = gpd.read_file(data_dir / "jaldrishti_scored_watersheds.shp")
    gdf["HYBAS_ID"] = gdf["HYBAS_ID"].astype(int)
    gdf_merged = gdf[["HYBAS_ID", "geometry"]].merge(df, on="HYBAS_ID", how="inner")

    gdf_dist = (
        gdf_merged[gdf_merged["district"] != "Transboundary Area"][["district", "geometry"]]
        .dissolve(by="district", as_index=False)
    )
    gdf_dist["geometry"] = gdf_dist["geometry"].simplify(0.01)

    return df, gdf_merged, gdf_dist


@st.cache_data(show_spinner=False)
def load_runtime_provenance_cached(project_root: Path) -> dict[str, Any]:
    """Load Stage 1 registry & v3 availability plus soil mass balance flag."""
    prov = load_provenance_status(project_root=project_root)
    v3_dir = project_root / "data" / "processed" / "v3"
    prov["v3_gw_available"] = (v3_dir / "jaldrishti_gw_agency_stratified_v3.csv").is_file()
    prov["v3_sk_exp_available"] = (v3_dir / "experimental_sk_covariance_sensitivity_v3.csv").is_file()
    return prov


def build_indicator_detail_table(row: pd.Series, df_all: pd.DataFrame) -> pd.DataFrame:
    """Build 13-indicator breakdown from stored proof ledger columns."""
    records = []
    for p_key, p_cfg in PILLAR_SPEC.items():
        p_w = p_cfg["s2_pillar_weight"]
        for col, direction, label, w_within in p_cfg["indicators"]:
            raw_v = float(row[col]) if pd.notna(row.get(col)) else np.nan
            med_v = float(df_all[col].median()) if col in df_all.columns else np.nan
            norm_s = float(row.get(f"norm_{col}", 0.0))
            contrib = float(row.get(f"contrib_s2_{col}", 0.0))
            max_pts = p_w * w_within * 100.0
            records.append(
                {
                    "Pillar": p_cfg["label"],
                    "Indicator": label,
                    "Stress Direction": "Higher increases priority" if direction == "benefit" else "Lower increases priority",
                    "Watershed Value": round(raw_v, 2) if pd.notna(raw_v) else None,
                    "State Median": round(med_v, 2) if pd.notna(med_v) else None,
                    "Normalized Stress (0–100)": round(norm_s, 1),
                    "Max AHP Points": round(max_pts, 2),
                    "Points Contributed": round(contrib, 2),
                }
            )
    return pd.DataFrame(records)


@st.cache_data(show_spinner=False)
def build_statewide_intervention_table(df_in: pd.DataFrame) -> dict[int, dict[str, Any]]:
    """Evaluate the Version 1 Intervention Priority Engine across all 518 basins cleanly once per session."""
    return {int(row["HYBAS_ID"]): assess_watershed_interventions(row) for _, row in df_in.iterrows()}


RESULTS_COLUMN_DESCRIPTIONS: list[tuple[str, str, str]] = [
    ("HYBAS_ID", "Identification", "WWF HydroATLAS Level 8 unique catchment identifier"),
    ("Catchment Name", "Identification", "Disambiguated catchment label using primary taluka/village"),
    ("District / Taluka", "Identification", "Overlapping Maharashtra administrative district and taluka"),
    ("Area (sq km)", "Identification", "HydroATLAS sub-basin polygon area in square kilometres"),
    ("Village Coverage (%)", "Uncertainty & Coverage", "Share of catchment intersected by Maharashtra SHRUG village polygons"),
    ("Display Rank", "Priority & Consensus", "Deterministic 1..518 priority sequence (Tier 1 first, zero ties)"),
    ("Priority Tier", "Priority & Consensus", "Consensus Tier 1 (High need), Tier 2 (Medium need), or Tier 3 (Lower need)"),
    ("Median Planning Rank", "Priority & Consensus", "Median rank across the 5 complete planning scenarios (S1, S2, S4, S5, S7)"),
    ("Top-20% Scenarios (of 5)", "Priority & Consensus", "Count of complete planning scenarios placing catchment in top 20% (rank <= 104)"),
    ("S1..S7 Scores & Ranks", "MCDA Scenarios", "Individual 0–100 composite scores and 1..518 ranks across scenarios S1–S7 (S6 excludes <50% border basins)"),
    ("Monitoring Coverage", "Groundwater", "Agency well availability tier (Monitoring available / Limited / No monitoring)"),
    ("CGWB Wells & Trend (m/yr)", "Groundwater", "Central Ground Water Board piezometers (2015–2023); + m/yr indicates declining depth to water"),
    ("GSDA Wells & Trend (m/yr)", "Groundwater", "Maharashtra GSDA shallow dug wells (2015–2024); + m/yr indicates declining depth to water"),
    ("Groundwater Conflict Class", "Groundwater", "Agency agreement classification (depleting, conflict, non-depleting, sparse, or unmonitored)"),
    ("Intervention Outcomes (5 types)", "Interventions", "Version 1 Intervention Priority Engine screening eligibility and village-level suitable area %"),
    ("Overall Planning Priority", "Interventions", "Whether eligible interventions remain INDETERMINATE pending on-site field comparison"),
    ("Phase 7 MAR / SWH Category", "Interventions", "Locked Phase 7 Category A/C/D classification and MAR conflict flag"),
    ("Physical & Stress Indicators", "Indicators", "Rainfall, drought frequency, annual runoff, cropland %, slope, topsoil sand/clay/silt, texture proxy"),
    ("Evidence Confidence & Flags", "Uncertainty & Coverage", "Data confidence tier, border coverage caveat (<50%), and MRSAC structure inventory status"),
]


@st.cache_data(show_spinner=False)
def build_results_export_df(df_in: pd.DataFrame, ip_table: dict[int, dict[str, Any]]) -> pd.DataFrame:
    """Assemble full 518-catchment research table preserving every factual indicator and screening result."""
    rows = []
    for _, r in df_in.sort_values("display_rank").iterrows():
        hid = int(r["HYBAS_ID"])
        ip_res = ip_table.get(hid, {})
        by_id = {s["id"]: s for s in ip_res.get("interventions", [])}

        def _elig(sid: str) -> str:
            return str(by_id.get(sid, {}).get("regional_screening_eligibility", ""))

        def _pct(sid: str) -> float:
            val = by_id.get(sid, {}).get("suitable_village_area_pct", 0.0)
            return round(float(val or 0.0), 1)

        rows.append(
            {
                "HYBAS_ID": hid,
                "Catchment Name": str(r.get("unique_short_name", r.get("display_area_name", ""))),
                "District": str(r.get("district", "")),
                "Taluka": str(r.get("taluka", "")),
                "Area (sq km)": round(float(r.get("sub_area_km2", 0.0) or 0.0), 1),
                "Village Coverage (%)": round(float(r.get("village_coverage_pct", 0.0) or 0.0), 1),
                "Display Rank": int(r.get("display_rank", 0) or 0),
                "Priority Tier": str(r.get("tier_key", "")),
                "Need Level": str(r.get("plain_tier_label", "")),
                "Median Planning Rank": int(r.get("rank_median_planning", 0) or 0),
                "Mean Planning Rank": round(float(r.get("rank_mean_planning", 0.0) or 0.0), 1),
                "Top-20% Scenarios (of 5)": int(r.get("top20pct_count_planning", 0) or 0),
                "Rank IQR (Planning)": round(float(r.get("rank_iqr_planning", 0.0) or 0.0), 1),
                "S1 Equal Score": round(float(r.get("score_S1_Equal_Pillars", 0.0) or 0.0), 2),
                "S1 Rank": int(r.get("rank_S1_Equal_Pillars", 0) or 0),
                "S2 AHP Score": round(float(r.get("score_S2_AHP_Expert", 0.0) or 0.0), 2),
                "S2 Rank": int(r.get("rank_S2_AHP_Expert", 0) or 0),
                "S3 Entropy Score": round(float(r.get("score_S3_Shannon_Entropy", 0.0) or 0.0), 2),
                "S3 Rank": int(r.get("rank_S3_Shannon_Entropy", 0) or 0),
                "S4 MAR Score": round(float(r.get("score_S4_Managed_Aquifer_Recharge", 0.0) or 0.0), 2),
                "S4 Rank": int(r.get("rank_S4_Managed_Aquifer_Recharge", 0) or 0),
                "S5 SWH Score": round(float(r.get("score_S5_Surface_Water_Harvesting", 0.0) or 0.0), 2),
                "S5 Rank": int(r.get("rank_S5_Surface_Water_Harvesting", 0) or 0),
                "S6 Ex-Border Score": round(float(r.get("score_S6_Robust_Core_Ex_Border", 0.0)), 2) if pd.notna(r.get("score_S6_Robust_Core_Ex_Border")) else None,
                "S6 Rank": int(r.get("rank_S6_Robust_Core_Ex_Border")) if pd.notna(r.get("rank_S6_Robust_Core_Ex_Border")) else None,
                "S7 Winsorized Score": round(float(r.get("score_S7_Winsorized_AHP", 0.0) or 0.0), 2),
                "S7 Rank": int(r.get("rank_S7_Winsorized_AHP", 0) or 0),
                "Monitoring Coverage": str(r.get("monitoring_coverage_tier", "")),
                "Total Wells": int(r.get("total_monitoring_well_count", 0) or 0),
                "CGWB Wells (2015-2023)": int(r.get("cgwb_monitoring_well_count", 0) or 0),
                "CGWB 5+yr Wells": int(r.get("cgwb_trend_well_count", 0) or 0),
                "CGWB Trend (m/yr)": round(float(r["cgwb_trend_median_m_yr"]), 4) if pd.notna(r.get("cgwb_trend_median_m_yr")) else None,
                "GSDA Wells (2015-2024)": int(r.get("gsda_monitoring_well_count", 0) or 0),
                "GSDA 5+yr Wells": int(r.get("gsda_trend_well_count", 0) or 0),
                "GSDA Trend (m/yr)": round(float(r["gsda_trend_median_m_yr"]), 4) if pd.notna(r.get("gsda_trend_median_m_yr")) else None,
                "Groundwater Conflict Class": str(r.get("conflict_class", "")),
                "Overall Planning Priority": str(ip_res.get("overall_priority_status", "")),
                "Small Check Dams": _elig("check_dam_or_masonry_bund"),
                "Check Dam Area (%)": _pct("check_dam_or_masonry_bund"),
                "Farm Ponds & Bunds": _elig("unlined_farm_pond_or_nala_bund"),
                "Farm Pond Area (%)": _pct("unlined_farm_pond_or_nala_bund"),
                "Percolation Ponds": _elig("percolation_tank_spreading"),
                "Percolation Pond Area (%)": _pct("percolation_tank_spreading"),
                "Slope Trenches & Plugs": _elig("contour_trench_gully_plug"),
                "Slope Trench Area (%)": _pct("contour_trench_gully_plug"),
                "Deep Recharge Shafts": _elig("subsurface_recharge_shaft"),
                "Phase 7 MAR Category": str(r.get("provisional_action_category_MAR", "")),
                "Phase 7 SWH Category": str(r.get("provisional_action_category_SWH", "")),
                "MAR Conflict Flag": bool(r.get("mar_conflict_flag", False)),
                "Baseline Rainfall (mm/yr)": round(float(r["village_rainfall_baseline_mean_mm"]), 1) if pd.notna(r.get("village_rainfall_baseline_mean_mm")) else None,
                "Rainfall CV (%)": round(float(r["village_rainfall_cv_pct"]), 1) if pd.notna(r.get("village_rainfall_cv_pct")) else None,
                "Drought Frequency (%)": round(float(r["village_drought_frequency_pct"]), 1) if pd.notna(r.get("village_drought_frequency_pct")) else None,
                "Annual Runoff (mm/yr)": round(float(r["run_mm_syr"]), 1) if pd.notna(r.get("run_mm_syr")) else None,
                "Cropland (%)": round(float(r["village_cropland_pct"]), 1) if pd.notna(r.get("village_cropland_pct")) else None,
                "Mean Slope (deg)": round(float(r["village_slope_mean_deg"]), 2) if pd.notna(r.get("village_slope_mean_deg")) else None,
                "Topsoil Sand (g/kg)": round(float(r["village_sand_0_5cm_g_kg"]), 1) if pd.notna(r.get("village_sand_0_5cm_g_kg")) else None,
                "Topsoil Clay (g/kg)": round(float(r["village_clay_0_5cm_g_kg"]), 1) if pd.notna(r.get("village_clay_0_5cm_g_kg")) else None,
                "Topsoil Silt (g/kg)": round(float(r["village_silt_0_5cm_g_kg"]), 1) if pd.notna(r.get("village_silt_0_5cm_g_kg")) else None,
                "Texture Infiltration Proxy": round(float(r["village_infiltration_proxy"]), 3) if pd.notna(r.get("village_infiltration_proxy")) else None,
                "Evidence Confidence": str(r.get("confidence_tier", "")),
                "Border Caveat (<50% Map)": bool(r.get("border_edge_caveat_flag", False)),
                "Structure Inventory Status": str(r.get("inventory_status", "")),
            }
        )
    return pd.DataFrame(rows)


__all__ = [
    "GW_PLAIN_MAP",
    "PILLAR_PLAIN_META",
    "RESULTS_COLUMN_DESCRIPTIONS",
    "SCENARIO_DEFINITIONS",
    "build_indicator_detail_table",
    "build_results_export_df",
    "build_statewide_intervention_table",
    "classify_monitoring_coverage",
    "classify_rank_stability_plain",
    "compute_authoritative_ahp_verification",
    "compute_soil_mass_balance_stats",
    "confidence_key_from_str",
    "format_trend_plain",
    "load_dashboard_data",
    "load_runtime_provenance_cached",
    "short_mar_status",
    "short_swh_status",
    "tier_key_from_str",
]
