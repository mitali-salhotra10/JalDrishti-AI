"""
JalDrishti-AI — Watershed Prioritization & Field Decision-Support System
Maharashtra Pilot · Phase 1 (Macro-Catchment Level 8 HydroATLAS)

Scientifically grounded decision-support and field-planning workbench with
per-catchment mathematical MCDA decomposition, explicit MAR/SWH screening gates,
empirical groundwater reliability metrics, and clean workspace alignment.
"""

from __future__ import annotations

import sys
from pathlib import Path

import folium
import geopandas as gpd
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy.stats import spearmanr
from shapely.geometry import Point
from streamlit_folium import st_folium

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from jaldrishti.dashboard_v3_data import (
    CONFLICT_DISPLAY_MAP,
    compute_soil_mass_balance_stats,
    load_provenance_status,
    merge_v3_analytics,
)
from jaldrishti.explainability_engine import PILLAR_SPEC, build_proof_ledger

DATA_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports" / "dpr_screening_sheets"

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="JalDrishti-AI — Watershed Planning & Decision Support",
    page_icon="https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Drop.svg/32px-Drop.svg.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Visual Tokens & Domain Mappings
# ---------------------------------------------------------------------------
URGENCY = {
    "URGENT":   {"color": "#C0392B", "light": "#FDECEA", "border": "#E74C3C", "dot": "#C0392B"},
    "CRITICAL": {"color": "#D35400", "light": "#FEF0E7", "border": "#E67E22", "dot": "#D35400"},
    "MODERATE": {"color": "#64748B", "light": "#F1F5F9", "border": "#CBD5E1", "dot": "#64748B"},
}

CONFIDENCE = {
    "High":   {"color": "#1E8449", "light": "#EAFAF1", "border": "#27AE60", "dot": "#1E8449"},
    "Medium": {"color": "#1457A8", "light": "#EBF3FB", "border": "#3498DB", "dot": "#1457A8"},
    "Low":    {"color": "#64748B", "light": "#F1F5F9", "border": "#CBD5E1", "dot": "#64748B"},
}

MAP_URGENCY_COLOR = {"URGENT": "#C0392B", "CRITICAL": "#D35400", "MODERATE": "#94A3B8"}
MAP_CONFIDENCE_COLOR = {"High": "#1E8449", "Medium": "#1457A8", "Low": "#94A3B8"}
GW_COLORS = {
    "fast_drop": "#C0392B",
    "slow_drop": "#E07A2F",
    "stable":    "#94A3B8",
    "rising":    "#27AE60",
    "no_data":   "#E2E8F0",
}


def tier_to_urgency(tier_str: str) -> str:
    s = str(tier_str)
    if "Tier 1" in s:
        return "URGENT"
    if "Tier 2" in s:
        return "CRITICAL"
    return "MODERATE"


def map_confidence_tier(conf_str: str) -> str:
    s = str(conf_str)
    if "High" in s:
        return "High"
    if "Moderate" in s:
        return "Medium"
    return "Low"


def short_action_cat(val: str) -> str:
    s = str(val)
    if "Category A" in s:
        return "Cat A (Eligible)"
    if "Category D" in s:
        return "Cat D (Data Gap)"
    if "Non-Tier-1" in s:
        return "Cat C (Non-Tier-1)"
    return "Cat C (Field Check)"


def get_field_action_framework(urgency: str, conf_tier: str) -> tuple[str, str]:
    if urgency == "URGENT":
        if conf_tier == "High":
            return (
                "Priority Field Investigation",
                "High Priority + High Evidence: Ready for pre-construction reconnaissance, geotechnical VES survey, and Gram Sabha alignment.",
            )
        if conf_tier == "Medium":
            return (
                "Targeted Hydrogeological Survey",
                "High Priority + Moderate Evidence: Run VES resistivity profiling and pump recovery tests before committing civil funds.",
            )
        return (
            "Priority Data Validation",
            "High Priority + Low Evidence: Observational baseline gap. Measure local village wells before project approval.",
        )
    if urgency == "CRITICAL":
        if conf_tier in ["High", "Medium"]:
            return (
                "Intervention Feasibility Appraisal",
                "Critical Vulnerability + Supported Evidence: Conduct drainage-line surveys and demand audits for check dam / recharge feasibility.",
            )
        return (
            "Telemetry & Data Improvement",
            "Critical Vulnerability + Low Evidence: Telemetry gap; prioritize groundwater monitoring densification.",
        )
    if conf_tier in ["High", "Medium"]:
        return (
            "Routine Groundwater Monitoring",
            "Moderate Priority + Validated Data: Water table relatively stable; maintain periodic seasonal observation.",
        )
    return (
        "Baseline Network Expansion",
        "Moderate Priority + Low Evidence: Currently unmonitored baseline; incorporate into regional monitoring expansion.",
    )


# ---------------------------------------------------------------------------
# Data Loading & Proof Ledger Integration
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_all_data():
    eval_csv = DATA_DIR / "jaldrishti_phase7_evidence_assessment.csv"
    audit_csv = DATA_DIR / "jaldrishti_consensus_priority_audit.csv"
    infra_csv = DATA_DIR / "jaldrishti_infrastructure_by_catchment.csv"
    v2_csv = DATA_DIR / "jaldrishti_watersheds_with_village_indicators_v2.csv"
    names_csv = DATA_DIR / "jaldrishti_catchment_geographic_names.csv"
    proof_csv = DATA_DIR / "jaldrishti_catchment_proof_ledger.csv"

    df_eval = pd.read_csv(eval_csv)
    df_audit = pd.read_csv(audit_csv)
    df_infra = pd.read_csv(infra_csv)
    df_v2 = pd.read_csv(v2_csv)

    audit_extra_cols = [
        "HYBAS_ID", "village_coverage_pct", "village_coverage_flag",
        "village_sand_0_5cm_g_kg", "village_clay_0_5cm_g_kg",
        "village_soc_0_5cm_dg_kg", "village_infiltration_proxy",
        "rank_S1_Equal_Pillars", "rank_S2_AHP_Expert",
        "score_S3_Shannon_Entropy", "rank_S3_Shannon_Entropy",
        "score_S6_Robust_Core_Ex_Border", "rank_S6_Robust_Core_Ex_Border",
        "rank_S7_Winsorized_AHP", "mean_rank_all_scenarios", "rank_std_all_scenarios",
        "rank_mean_planning", "rank_std_planning", "rank_iqr_planning",
        "top20pct_count_planning", "village_rainfall_cv_pct", "village_natural_veg_pct",
    ]
    df = df_eval.merge(df_audit[audit_extra_cols], on="HYBAS_ID", how="left")

    v2_cols = [
        "HYBAS_ID", "village_count_intersecting", "village_silt_0_5cm_g_kg",
        "village_rainfall_baseline_mean_mm", "village_rainfall_anomaly_2025_pct",
        "village_drought_years_count", "village_drought_frequency_pct",
        "village_slope_mean_deg", "village_elevation_mean_m",
        "village_cropland_pct", "village_built_up_pct", "run_mm_syr",
    ]
    df = df.merge(df_v2[v2_cols], on="HYBAS_ID", how="left")

    infra_cols = [
        "HYBAS_ID", "inventory_status", "inventory_data_policy",
        "inventory_confidence", "monitoring_network_coverage_flag",
    ]
    for c in [
        "structure_count_total", "structure_count_check_dam",
        "structure_count_percolation_tank", "structure_count_farm_pond",
        "designed_storage_capacity_m3",
    ]:
        if c in df_infra.columns:
            infra_cols.append(c)
    df = df.merge(df_infra[infra_cols], on="HYBAS_ID", how="left")

    if proof_csv.exists():
        df_proof = pd.read_csv(proof_csv)
    else:
        df_proof = build_proof_ledger(project_root=BASE_DIR, write_csv=False)
    df = df.merge(df_proof, on="HYBAS_ID", how="left")

    if names_csv.exists():
        df_names = pd.read_csv(names_csv)
        df = df.merge(
            df_names[["HYBAS_ID", "district", "taluka", "display_area_name"]],
            on="HYBAS_ID",
            how="left",
        )
    else:
        df["district"] = "Maharashtra"
        df["taluka"] = "Unclassified"
        df["display_area_name"] = "Area " + df["HYBAS_ID"].astype(str)

    df["urgency"] = df["consensus_priority_tier_revised"].apply(tier_to_urgency)
    df["confidence_tier"] = df["evidence_confidence_level"].apply(map_confidence_tier)
    df["district"] = df["district"].fillna("Maharashtra")
    df["needs_recharge"] = df["provisional_action_category_MAR"].str.contains("Category A", na=False)
    df["needs_harvesting"] = df["provisional_action_category_SWH"].str.contains("Category A", na=False)
    df["mar_short"] = df["provisional_action_category_MAR"].apply(short_action_cat)
    df["swh_short"] = df["provisional_action_category_SWH"].apply(short_action_cat)

    actions = [get_field_action_framework(u, c) for u, c in zip(df["urgency"], df["confidence_tier"])]
    df["field_action_category"] = [a[0] for a in actions]
    df["field_action_description"] = [a[1] for a in actions]

    def classify_stability(row):
        iqr = row.get("rank_iqr_planning", 0)
        std = row.get("rank_std_planning", 0)
        if iqr <= 25 and std <= 20:
            return "Highly Stable Consensus"
        if iqr <= 60 and std <= 45:
            return "Moderately Stable"
        return "Scenario Sensitive"

    df["scenario_stability"] = df.apply(classify_stability, axis=1)
    df, _v3_flags = merge_v3_analytics(df, project_root=BASE_DIR)

    gdf = gpd.read_file(DATA_DIR / "jaldrishti_scored_watersheds.shp")
    gdf["HYBAS_ID"] = gdf["HYBAS_ID"].astype(int)
    gdf_merged = gdf[["HYBAS_ID", "geometry"]].merge(df, on="HYBAS_ID", how="inner")
    return df, gdf_merged


@st.cache_data(show_spinner=False)
def load_runtime_provenance() -> dict:
    """Cached Stage 1 provenance registry + Stage 2 v3 availability status."""
    prov = load_provenance_status(project_root=BASE_DIR)
    v3_dir = DATA_DIR / "v3"
    prov["v3_gw_available"] = (v3_dir / "jaldrishti_gw_agency_stratified_v3.csv").is_file()
    prov["v3_sk_exp_available"] = (v3_dir / "experimental_sk_covariance_sensitivity_v3.csv").is_file()
    return prov


# ---------------------------------------------------------------------------
# Plain-Language & Proof Helpers
# ---------------------------------------------------------------------------
def plain_mar(val: str) -> str:
    if "Category A" in str(val):
        return "Candidate (Cat A) — Subsurface recharge shafts / percolation structures"
    if "Category D" in str(val):
        return "Data Gap (Cat D) — Insufficient monitoring or village coverage (<50%)"
    return "Constrained (Cat C) — Recovering/inconclusive GW trend or non-Tier-1"


def plain_swh(val: str) -> str:
    if "Category A" in str(val):
        return "Candidate (Cat A) — Surface runoff impoundment (check dams / nala bunds)"
    if "Category D" in str(val):
        return "Data Gap (Cat D) — Low village boundary coverage (<50%)"
    return "Constrained (Cat C) — Coarse soil seepage risk or non-Tier-1"


def plain_trend(val) -> str:
    if pd.isna(val):
        return "Inconclusive (<5 observation years)"
    v = float(val)
    if v > 0.05:
        return f"Depleting fast (+{v:.3f} m/yr drawdown)"
    if v > 0.00:
        return f"Depleting slowly (+{v:.3f} m/yr)"
    if v >= -0.05:
        return f"Stable ({v:.3f} m/yr)"
    return f"Recovering / rising ({v:.3f} m/yr)"


def generate_simple_recommendation(row) -> dict:
    trend = row.get("gw_depth_trend_median_m_yr")
    drought_yrs = int(row.get("village_drought_years_count", 0)) if pd.notna(row.get("village_drought_years_count")) else 0
    urgency = str(row.get("urgency", "MODERATE"))
    wells = int(row.get("total_monitoring_well_count", 0)) if pd.notna(row.get("total_monitoring_well_count")) else 0
    cropland = float(row.get("village_cropland_pct", 0)) if pd.notna(row.get("village_cropland_pct")) else 0.0

    problems = []
    if pd.notna(trend) and trend > 0.05:
        problems.append(f"Groundwater is dropping fast (+{trend:.2f} m/yr).")
    elif pd.notna(trend) and trend > 0.0:
        problems.append(f"Groundwater shows gradual depletion (+{trend:.3f} m/yr).")
    elif wells == 0:
        problems.append("Zero active CGWB/GSDA monitoring stations in this basin.")

    if drought_yrs >= 3:
        problems.append(f"{drought_yrs} drought years recorded (2001–2025).")
    if cropland >= 65:
        problems.append(f"{cropland:.0f}% cultivated cropland creates high water demand.")

    problem_text = " ".join(problems) if problems else "Baseline water conditions are stable relative to high-stress basins."

    needs_rec = bool(row.get("needs_recharge", False))
    needs_harv = bool(row.get("needs_harvesting", False))
    if needs_rec and needs_harv:
        suggested_text = "Eligible for BOTH Surface Water Harvesting (check dams) and Managed Aquifer Recharge (recharge shafts/tanks)."
    elif needs_rec:
        suggested_text = "Eligible for Managed Aquifer Recharge (MAR) — explore subsurface recharge shafts or percolation tanks."
    elif needs_harv:
        suggested_text = "Eligible for Surface Water Harvesting (SWH) — evaluate check dams, nala bunds, or farm ponds."
    elif wells == 0:
        suggested_text = "Install observation monitoring wells before recommending capital civil works."
    else:
        suggested_text = "Maintain existing community water structures and continue seasonal monitoring."

    why_text = str(row.get("top_drivers_summary", "Derived from 4-pillar MCDA scoring."))

    conf = str(row.get("confidence_tier", "Low"))
    if urgency == "URGENT" and conf == "High":
        next_step = "Deploy field survey team for geotechnical VES, stream-bed audit, and DPR screening."
    elif urgency == "URGENT" and conf == "Low":
        next_step = "Measure 2–3 local village wells to close the telemetry data gap before committing funds."
    elif needs_harv:
        next_step = "Walk main drainage lines (nalas) to verify hard-rock anchors and existing siltation."
    elif needs_rec:
        next_step = "Conduct double-ring infiltration & VES tests to confirm fractured basalt recharge zone."
    else:
        next_step = "Routine pre-monsoon inspection of local ponds and bunds."

    return {"problem": problem_text, "suggested": suggested_text, "why": why_text, "next_step": next_step}


def generate_field_visit_checklist(row) -> str:
    """Generate a printable Field Visit Checklist adhering strictly to Zero-Fabrication policy."""
    name = row.get("display_area_name", "Watershed")
    district = row.get("district", "Maharashtra")
    taluka = row.get("taluka", "")
    hid = int(row.get("HYBAS_ID", 0))
    urgency = row.get("urgency", "MODERATE")
    conf = row.get("confidence_tier", "Low")
    area_km2 = float(row.get("sub_area_km2", 0))
    wells = int(row.get("total_monitoring_well_count", 0)) if pd.notna(row.get("total_monitoring_well_count")) else 0
    trend = row.get("gw_depth_trend_median_m_yr")
    trend_str = plain_trend(trend)
    inv_status = str(row.get("inventory_status", "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS"))
    inv_policy = str(row.get("inventory_data_policy", "ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE"))

    if inv_status == "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS":
        infra_note = (
            f"*Centralized Digital Inventory Status: **UNAVAILABLE (`{inv_status}`)**. "
            f"Per policy `{inv_policy}`, an unrecorded digital inventory must NEVER be assumed to mean zero "
            f"physical structures exist on the ground. Field teams MUST record all existing structures below.*"
        )
    else:
        total_structs = int(row.get("structure_count_total", 0)) if pd.notna(row.get("structure_count_total")) else 0
        infra_note = f"*Database records indicate {total_structs} mapped structures.*"

    clay_pct = (row.get("village_clay_0_5cm_g_kg", 0) / 10) if pd.notna(row.get("village_clay_0_5cm_g_kg")) else 0
    rain_mm = row.get("village_rainfall_baseline_mean_mm", 0) if pd.notna(row.get("village_rainfall_baseline_mean_mm")) else 0
    rec = generate_simple_recommendation(row)

    c_wells = int(row.get("cgwb_monitoring_well_count", 0)) if pd.notna(row.get("cgwb_monitoring_well_count")) else 0
    g_wells = int(row.get("gsda_monitoring_well_count", 0)) if pd.notna(row.get("gsda_monitoring_well_count")) else 0
    cg_tr_v = row.get("cgwb_trend_median_m_yr")
    gs_tr_v = row.get("gsda_trend_median_m_yr")
    cg_tr_s = f"{float(cg_tr_v):+.4f} m/yr" if pd.notna(cg_tr_v) else "Inconclusive (<5 yrs or 0 wells)"
    gs_tr_s = f"{float(gs_tr_v):+.4f} m/yr" if pd.notna(gs_tr_v) else "Inconclusive (<5 yrs or 0 wells)"
    c_code_chk = str(row.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
    c_lbl_chk = CONFLICT_DISPLAY_MAP.get(c_code_chk, (c_code_chk, "#64748B"))[0]
    mar_conf_line = (
        "\n- **MAR Conflict Alert:** Dual-agency trend conflict flagged (`AGENCY_DEPTH_CONFLICT`) — Category A eligibility preserved pending local VES depth verification."
        if bool(row.get("mar_conflict_flag", False))
        else ""
    )

    return f"""# JalDrishti-AI — Field Visit Checklist & Inspection Sheet
**STATUTORY PLANNING NOTICE:** Preliminary macro-screening instrument only. Not a civil works sanction.

---

### 1. Catchment Identification
- **Watershed / Area Name:** {name} (Catchment ID: `{hid}`)
- **District:** {district} | **Taluka:** {taluka}
- **Drainage Area:** {area_km2:.1f} sq km | **Village Mapping Coverage:** {row.get('village_coverage_pct', 0):.1f}%
- **Priority Tier & Rank:** {urgency} PRIORITY (Median Planning Rank #{int(row.get('rank_median_planning', 0))} / 518)
- **AHP Expert Score:** {float(row.get('score_S2_AHP_Expert', 0.0)):.2f} / 100 (`{row.get('scenario_stability', '')}`)
- **Evidence Confidence:** {conf} ({row.get('gw_reliability_label', '')})
- **Date of Field Visit:** ____________________ | **Surveyor:** ____________________________________

---

### 2. Model Proof & Screening Summary
- **Consensus Rule Verdict:** {row.get('consensus_rule_verdict', '')}
- **Top Mathematical Drivers:** {row.get('top_drivers_summary', '')}
- **MAR Screening:** {plain_mar(row.get('provisional_action_category_MAR', ''))}
- **MAR Gate Trace:** {row.get('mar_gate_trace', '')}{mar_conf_line}
- **SWH Screening:** {plain_swh(row.get('provisional_action_category_SWH', ''))}
- **SWH Gate Trace:** {row.get('swh_gate_trace', '')}
- **Primary Problem:** {rec['problem']}
- **Immediate Field Step:** {rec['next_step']}

---

### 3. Existing Water Structures (On-Site Audit Required)
{infra_note}

| Structure Type | Located in Field? (Yes / No) | Functional Condition (Good / Silted / Broken) | Water Retained (Full / Dry / Partial) |
|---|---|---|---|
| Earthen Check Dam / Nala Bund | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |
| Cement Nala Bund / Bandhara | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |
| Percolation Tank | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |
| Village / Farm Pond | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |
| Borewell Recharge Shaft | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |

---

### 4. Wells & Groundwater Verification
- **Government Observation Wells:** {wells} total mapped ({c_wells} CGWB, {g_wells} GSDA) | **Combined Baseline Trend:** {trend_str}
- **CGWB Observation Wells (2015–2023):** {c_wells} mapped · Station Median β: {cg_tr_s}
- **GSDA Shallow Dugwells (2015–2024):** {g_wells} mapped · Station Median β: {gs_tr_s}
- **Dual-Agency Conflict Classification:** {c_lbl_chk} (`{c_code_chk}`)
- **Measure 2–3 Local Dug/Bore Wells:**
  - Well 1 (Village: ____________): Depth to water: ________ m | Total depth: ________ m
  - Well 2 (Village: ____________): Depth to water: ________ m | Total depth: ________ m
  - Well 3 (Village: ____________): Depth to water: ________ m | Total depth: ________ m

---

### 5. Soil & Terrain Field Verification
- **Model Topsoil Clay:** ~{clay_pct:.1f}% | **Baseline Rainfall:** ~{rain_mm:.0f} mm/yr | **Slope:** {row.get('village_slope_mean_deg', 0):.1f} deg
- **Field Soil Observed:** [ ] Heavy Black Clay (Vertisol)  [ ] Red Gravelly  [ ] Sandy Loam
- **Rock Foundation for Check Dams?** [ ] Yes  [ ] No  [ ] Uncertain

---

### 6. Signatures
- **Field Surveyor:** _________________________  Date: __________
- **Sub-Divisional Engineer:** ________________  Date: __________
- **Gram Panchayat Representative:** __________  Date: __________
"""


# ---------------------------------------------------------------------------
# CSS Styling (Clean, Aligned, Zero Broken Div Wrapping)
# ---------------------------------------------------------------------------
def inject_css():
    st.markdown("""
<style>
html, body, [class*="css"], .stApp {
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    color: #0F172A;
    background-color: #F4F7FB !important;
}
.block-container {
    padding-top: 1.1rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 1440px !important;
}
[data-testid="stHeader"] {
    background: transparent !important;
}
[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid #E2E8F0 !important;
}
[data-testid="stSidebar"] > div:first-child {
    padding: 1.1rem 1rem 1.5rem 1rem;
}

/* Brand Header Bar */
.jd-topbar {
    background: #0A2540;
    border-radius: 10px;
    padding: 0.85rem 1.25rem;
    margin-bottom: 0.75rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    box-shadow: 0 2px 8px rgba(10, 37, 64, 0.14);
}
.jd-topbar-title {
    font-size: 19px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -0.02em;
    display: flex;
    align-items: center;
    gap: 10px;
}
.jd-topbar-sub {
    font-size: 12px;
    color: #CBD5E1;
    font-weight: 400;
    margin-top: 2px;
}
.jd-pilot-pill {
    background: rgba(56, 189, 248, 0.16);
    color: #7DD3FC;
    border: 1px solid rgba(56, 189, 248, 0.35);
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 700;
    white-space: nowrap;
}

/* Primary & Secondary Buttons */
.stButton > button {
    border-radius: 7px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    min-height: 38px !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {
    background: #1457A8 !important;
    border: 1px solid #0F4080 !important;
    color: #FFFFFF !important;
}
.stButton > button[kind="primary"] p {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}
.stButton > button[kind="secondary"],
.stButton > button[data-testid="baseButton-secondary"] {
    background: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    color: #1E293B !important;
}
.stButton > button[kind="secondary"]:hover {
    background: #EFF6FF !important;
    border-color: #1457A8 !important;
}

/* Typography & Section Titles */
.jd-page-title {
    font-size: 22px;
    font-weight: 800;
    color: #0F172A;
    margin: 0.25rem 0 4px 0;
    letter-spacing: -0.02em;
    line-height: 1.25;
}
.jd-page-sub {
    font-size: 13.5px;
    color: #475569;
    margin: 0 0 0.85rem 0;
    line-height: 1.45;
}
.jd-section-hdr {
    font-size: 14px;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.01em;
    margin: 1.05rem 0 2px 0;
}
.jd-section-sub {
    font-size: 12px;
    color: #64748B;
    margin: 0 0 0.65rem 0;
    line-height: 1.4;
}
.jd-card-title {
    font-size: 11.5px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #334155;
    border-bottom: 1px solid #E2E8F0;
    padding-bottom: 0.45rem;
    margin-bottom: 0.45rem;
}
.jd-card-sub {
    font-size: 12px;
    color: #64748B;
    line-height: 1.45;
    margin-bottom: 0.7rem;
}
.jd-kicker {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #64748B;
    margin: 0.75rem 0 0.3rem 0;
}

/* KPI Tiles */
.jd-tile {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 5px solid;
    border-radius: 10px;
    padding: 0.95rem 1.05rem;
    min-height: 142px;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
}
.jd-tile-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
}
.jd-tile-label {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
.jd-tile-tag {
    font-size: 10.5px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    background: #F1F5F9;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
}
.jd-tile-num {
    font-size: 34px;
    font-weight: 800;
    line-height: 1.08;
    margin: 6px 0 2px 0;
    font-variant-numeric: tabular-nums;
}
.jd-tile-subline {
    font-size: 12px;
    font-weight: 700;
    color: #0F172A;
    margin-bottom: 3px;
}
.jd-tile-desc {
    font-size: 11.5px;
    color: #475569;
    line-height: 1.38;
}

/* Priority x Evidence Matrix */
.jd-matrix-wrap {
    width: 100%;
    overflow-x: auto;
}
.jd-matrix-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 6px;
    font-size: 12px;
}
.jd-matrix-table th {
    font-size: 11px;
    font-weight: 700;
    color: #334155;
    text-align: center;
    padding: 6px 8px;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
}
.jd-matrix-table th.jd-row-hdr {
    text-align: left;
    min-width: 128px;
}
.jd-mcell {
    border-radius: 8px;
    border: 1px solid #E2E8F0;
    padding: 8px 6px;
    text-align: center;
    vertical-align: middle;
}
.jd-mcell-num {
    font-size: 20px;
    font-weight: 800;
    line-height: 1.1;
    font-variant-numeric: tabular-nums;
}
.jd-mcell-pct {
    font-size: 10.5px;
    color: #475569;
    margin-top: 2px;
    font-variant-numeric: tabular-nums;
}
.jd-mcell-tag {
    font-size: 10px;
    font-weight: 700;
    margin-top: 3px;
    line-height: 1.2;
}
.jd-mtotal {
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    text-align: center;
    font-weight: 800;
    color: #0F172A;
    padding: 6px;
    font-variant-numeric: tabular-nums;
}

/* Distinct MAR & SWH Cards */
.jd-interv-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 10px;
}
.jd-interv-card {
    border-radius: 10px;
    padding: 12px 13px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border: 1px solid;
    border-top: 4px solid;
}
.jd-interv-mar {
    background: linear-gradient(180deg, #ECFEFF 0%, #F8FAFC 100%);
    border-color: #A5F3FC;
    border-top-color: #0E7490;
}
.jd-interv-swh {
    background: linear-gradient(180deg, #FFFBEB 0%, #FEFDF7 100%);
    border-color: #FDE68A;
    border-top-color: #D97706;
}
.jd-interv-kicker {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
.jd-interv-num-row {
    display: flex;
    align-items: baseline;
    gap: 8px;
    margin: 4px 0 4px 0;
}
.jd-interv-num {
    font-size: 30px;
    font-weight: 800;
    line-height: 1.05;
    font-variant-numeric: tabular-nums;
}
.jd-interv-share {
    font-size: 11.5px;
    font-weight: 600;
    color: #475569;
}
.jd-interv-meta {
    font-size: 11.5px;
    color: #334155;
    line-height: 1.4;
}
.jd-conflict-pill {
    margin-top: 8px;
    padding: 6px 8px;
    border-radius: 6px;
    background: #FFF7ED;
    border: 1px solid #FDBA74;
    font-size: 11px;
    font-weight: 700;
    color: #9A3412;
    line-height: 1.35;
}
.jd-swh-pill {
    margin-top: 8px;
    padding: 6px 8px;
    border-radius: 6px;
    background: #FEF3C7;
    border: 1px solid #FCD34D;
    font-size: 11px;
    font-weight: 700;
    color: #92400E;
    line-height: 1.35;
}
.jd-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 6px;
}
.jd-chip {
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 999px;
    padding: 3px 10px;
    font-size: 11px;
    color: #334155;
    font-variant-numeric: tabular-nums;
}

/* Glossary Grid */
.jd-glossary-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 10px;
    margin: 4px 0;
}
.jd-glossary-card {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 3px solid #1457A8;
    border-radius: 8px;
    padding: 0.65rem 0.8rem;
    font-size: 11.5px;
    line-height: 1.45;
    color: #334155;
}
.jd-glossary-title {
    font-size: 11.5px;
    font-weight: 800;
    color: #0F172A;
    margin-bottom: 3px;
}

/* Badges & Pills */
.jd-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 3px 9px;
    border-radius: 5px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    border: 1px solid;
}
.jd-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
}

/* Proof / Gate Box */
.jd-proof-box {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #1457A8;
    border-radius: 6px;
    padding: 0.65rem 0.85rem;
    margin-bottom: 0.65rem;
    font-size: 12px;
    line-height: 1.5;
}
.jd-planner-digest {
    background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
    border: 1px solid #BFDBFE;
    border-left: 4px solid #1457A8;
    border-radius: 8px;
    padding: 0.7rem 0.9rem;
    margin-bottom: 0.75rem;
    font-size: 12px;
    line-height: 1.5;
    color: #1E293B;
}
.jd-planner-digest-title {
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #1E40AF;
    margin-bottom: 4px;
}

/* Side-by-Side CGWB & GSDA Agency Cards */
.jd-gw-agency-card {
    border: 1px solid #CBD5E1;
    border-top: 4px solid;
    border-radius: 9px;
    padding: 0.8rem 0.9rem;
    margin-bottom: 0.65rem;
    height: 100%;
    font-size: 12px;
    line-height: 1.45;
}
.jd-gw-cgwb {
    background: linear-gradient(180deg, #EFF6FF 0%, #FFFFFF 100%);
    border-color: #BFDBFE;
    border-top-color: #1457A8;
}
.jd-gw-gsda {
    background: linear-gradient(180deg, #F0FDFA 0%, #FFFFFF 100%);
    border-color: #99F6E4;
    border-top-color: #0F766E;
}
.jd-gw-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 6px;
    margin-bottom: 6px;
}
.jd-gw-title {
    font-size: 13px;
    font-weight: 800;
    color: #0F172A;
}
.jd-gw-sub {
    font-size: 11px;
    color: #475569;
}
.jd-gw-tag {
    font-size: 10px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    white-space: nowrap;
}
.jd-gw-kv-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 6px;
    margin: 6px 0;
}
.jd-gw-kv {
    background: rgba(255, 255, 255, 0.85);
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 5px 7px;
}
.jd-gw-kv-lbl {
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #64748B;
}
.jd-gw-kv-val {
    font-size: 12.5px;
    font-weight: 800;
    color: #0F172A;
    font-variant-numeric: tabular-nums;
}

/* Strictly Separate Experimental Diagnostic Layer */
.jd-exp-box {
    background: #FAF5FF;
    border: 1.5px dashed #A855F7;
    border-left: 4px solid #7E22CE;
    border-radius: 8px;
    padding: 0.75rem 0.9rem;
    margin: 0.65rem 0;
    font-size: 12px;
    line-height: 1.5;
    color: #3B0764;
}
.jd-exp-badge {
    display: inline-block;
    background: #7E22CE;
    color: #FFFFFF;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 2px 8px;
    border-radius: 999px;
    margin-bottom: 5px;
}
.jd-sci-note {
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-left: 3px solid #64748B;
    border-radius: 6px;
    padding: 0.55rem 0.8rem;
    margin-top: 0.5rem;
    font-size: 11.5px;
    color: #334155;
    line-height: 1.48;
}
.jd-gate-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 4px 0;
    border-bottom: 1px dashed #E2E8F0;
    font-size: 11.5px;
}
.jd-gate-row:last-child { border-bottom: none; }
.jd-pass { color: #15803D; font-weight: 700; }
.jd-fail { color: #B91C1C; font-weight: 700; }
.jd-warn { color: #B45309; font-weight: 700; }

/* Legend & Notice */
.jd-legend {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 0.6rem 0.9rem;
    margin-top: 0.55rem;
    font-size: 11.5px;
}
.jd-legend-items { display: flex; flex-wrap: wrap; gap: 0.35rem 1.1rem; margin-top: 0.3rem; }
.jd-legend-item { display: inline-flex; align-items: center; gap: 6px; }
.jd-legend-swatch {
    width: 12px; height: 12px; border-radius: 3px;
    border: 1px solid rgba(15, 23, 42, 0.15);
}
.jd-notice {
    background: #FFFBEB;
    border: 1px solid #FDE68A;
    border-left: 4px solid #D97706;
    border-radius: 6px;
    padding: 0.6rem 0.9rem;
    font-size: 11.5px;
    color: #475569;
    line-height: 1.5;
    margin-top: 0.9rem;
}

@media (max-width: 900px) {
    .block-container {
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
    }
    .jd-interv-grid {
        grid-template-columns: 1fr;
    }
    .jd-gw-kv-grid {
        grid-template-columns: 1fr;
    }
    .jd-tile {
        min-height: 124px;
    }
    .jd-tile-num {
        font-size: 28px;
    }
}
@media (max-width: 640px) {
    .jd-topbar {
        padding: 0.75rem 0.9rem;
    }
    .jd-topbar-title {
        font-size: 16px;
    }
    .jd-page-title {
        font-size: 18px;
    }
}
</style>
""", unsafe_allow_html=True)


def chart_theme(fig, title: str = "", height: int = 290):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family='"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif',
            size=11,
            color="#0F172A",
        ),
        title=dict(
            text=title,
            font=dict(size=12.5, color="#0F172A", weight="bold"),
            x=0.0,
            xanchor="left",
        ) if title else None,
        margin=dict(l=10, r=14, t=38 if title else 12, b=14),
        height=height,
        legend=dict(
            font=dict(color="#334155", size=11),
            orientation="h",
            yanchor="bottom",
            y=-0.28,
            xanchor="center",
            x=0.5,
        ),
        xaxis=dict(color="#334155", showgrid=True, gridcolor="#F1F5F9", zeroline=False),
        yaxis=dict(color="#334155", showgrid=True, gridcolor="#F1F5F9", zeroline=False),
    )
    return fig


def badge_html(text: str, palette: dict, key: str) -> str:
    c = palette.get(key, list(palette.values())[-1])
    return (
        f'<span class="jd-badge" style="color:{c["color"]};background:{c["light"]};border-color:{c["border"]};">'
        f'<span class="jd-dot" style="background:{c["dot"]};"></span>{text}</span>'
    )


def render_gate_rows(trace_str: str) -> str:
    parts = [p.strip() for p in str(trace_str).split("|") if p.strip()]
    html = ""
    for p in parts:
        if "(PASS)" in p or "OPTIMAL" in p:
            cls, status = "jd-pass", "PASS"
        elif "(FAIL)" in p or "CONFLICT" in p:
            cls, status = "jd-fail", "FAIL / CONFLICT"
        elif "INCONCLUSIVE" in p:
            cls, status = "jd-warn", "INCONCLUSIVE"
        else:
            cls, status = "jd-pass", "INFO"
        html += f'<div class="jd-gate-row"><span>{p}</span><span class="{cls}">{status}</span></div>'
    return html


def build_indicator_proof_df(row: pd.Series, df_all: pd.DataFrame) -> pd.DataFrame:
    records = []
    for p_key, p_cfg in PILLAR_SPEC.items():
        p_w = p_cfg["s2_pillar_weight"]
        for col, direction, label, w_within in p_cfg["indicators"]:
            raw_v = float(row[col]) if pd.notna(row.get(col)) else np.nan
            med_v = float(df_all[col].median()) if col in df_all.columns else np.nan
            norm_s = float(row.get(f"norm_{col}", 0.0))
            pct_s = float(row.get(f"pct_stress_{col}", 0.0))
            contrib = float(row.get(f"contrib_s2_{col}", 0.0))
            max_pts = p_w * w_within * 100.0
            records.append({
                "Pillar": p_cfg["label"],
                "Indicator": label,
                "Direction": "Higher = More Stress" if direction == "benefit" else "Lower = More Stress",
                "Catchment Value": round(raw_v, 2) if pd.notna(raw_v) else None,
                "State Median": round(med_v, 2) if pd.notna(med_v) else None,
                "Stress Score (0-100)": round(norm_s, 1),
                "Statewide Stress %ile": round(pct_s, 0),
                "AHP Weight (Max Pts)": round(max_pts, 2),
                "Pts Contributed": round(contrib, 2),
            })
    return pd.DataFrame(records)


# ===========================================================================
# MAIN APPLICATION
# ===========================================================================
def main():
    inject_css()

    with st.spinner("Loading Maharashtra watershed data and mathematical proof ledger..."):
        try:
            df, gdf = load_all_data()
            prov_status = load_runtime_provenance()
            soil_mb = compute_soil_mass_balance_stats(df)
        except Exception as exc:
            st.error(f"Data loading error: {exc}")
            st.stop()

    n_total = len(df)
    n_urgent = int((df["urgency"] == "URGENT").sum())
    n_critical = int((df["urgency"] == "CRITICAL").sum())
    n_moderate = int((df["urgency"] == "MODERATE").sum())
    n_monitored = int((df["total_monitoring_well_count"] > 0).sum())
    n_recharge = int(df["needs_recharge"].sum())
    n_harvest = int(df["needs_harvesting"].sum())
    districts = sorted([d for d in df["district"].dropna().unique() if d != "Transboundary Area"])
    n_districts = len(districts)
    name_map = df.set_index("HYBAS_ID")["display_area_name"].to_dict()

    if "field_validation_status" not in st.session_state:
        st.session_state["field_validation_status"] = {}

    NAV = ["Overview", "Priority Map", "District View", "Compare", "All Results & Dossiers"]
    if "nav" not in st.session_state or st.session_state["nav"] not in NAV:
        st.session_state["nav"] = "Overview"

    def navigate_to(page: str):
        st.session_state["nav"] = page
        st.rerun()

    def _reset_sidebar_filters():
        st.session_state["sb_urgency"] = "All areas"
        st.session_state["sb_conf"] = "All confidence levels"
        st.session_state["sb_district"] = "All districts"
        st.session_state["sb_action"] = "All actions"
        st.session_state["sb_cov"] = "All catchments"

    cur = st.session_state["nav"]

    # -------------------------------------------------------------------------
    # SIDEBAR — Strictly Global Filters & Safeguard Status
    # -------------------------------------------------------------------------
    with st.sidebar:
        st.markdown(
            '<div style="border-bottom:1px solid #E2E8F0;padding-bottom:.7rem;margin-bottom:.6rem;">'
            '<div style="font-size:16px;font-weight:800;color:#1457A8;">JalDrishti-AI</div>'
            '<div style="font-size:11px;color:#64748B;">Maharashtra Pilot &middot; Global Filters</div>'
            '</div>',
            unsafe_allow_html=True,
        )

        urgency_sel = st.selectbox(
            "Priority Tier",
            ["All areas", "URGENT (Tier 1)", "CRITICAL (Tier 2)", "MODERATE (Tier 3)"],
            key="sb_urgency",
        )
        conf_sel = st.selectbox(
            "Evidence Confidence",
            ["All confidence levels", "High evidence only", "Medium evidence only", "Low evidence (data gap)"],
            key="sb_conf",
        )
        district_sel = st.selectbox("District", ["All districts"] + districts, key="sb_district")
        action_sel = st.selectbox(
            "Intervention Screening",
            ["All actions", "MAR Eligible (Cat A)", "SWH Eligible (Cat A)", "Both MAR & SWH (Cat A)"],
            key="sb_action",
        )
        cov_sel = st.selectbox(
            "Boundary Coverage",
            ["All catchments", "Full coverage (>= 90%)", "Adequate coverage (>= 50%)"],
            key="sb_cov",
        )

        df_f = df.copy()
        if "URGENT" in urgency_sel:
            df_f = df_f[df_f["urgency"] == "URGENT"]
        elif "CRITICAL" in urgency_sel:
            df_f = df_f[df_f["urgency"] == "CRITICAL"]
        elif "MODERATE" in urgency_sel:
            df_f = df_f[df_f["urgency"] == "MODERATE"]

        if "High" in conf_sel:
            df_f = df_f[df_f["confidence_tier"] == "High"]
        elif "Medium" in conf_sel:
            df_f = df_f[df_f["confidence_tier"] == "Medium"]
        elif "Low" in conf_sel:
            df_f = df_f[df_f["confidence_tier"] == "Low"]

        if district_sel != "All districts":
            df_f = df_f[df_f["district"] == district_sel]

        if action_sel == "MAR Eligible (Cat A)":
            df_f = df_f[df_f["needs_recharge"]]
        elif action_sel == "SWH Eligible (Cat A)":
            df_f = df_f[df_f["needs_harvesting"]]
        elif action_sel == "Both MAR & SWH (Cat A)":
            df_f = df_f[df_f["needs_recharge"] & df_f["needs_harvesting"]]

        if "90%" in cov_sel:
            df_f = df_f[df_f["village_coverage_pct"] >= 90.0]
        elif "50%" in cov_sel:
            df_f = df_f[df_f["village_coverage_pct"] >= 50.0]

        st.markdown(
            f'<div style="margin:.6rem 0;padding:.5rem;background:#F8FAFC;border:1px solid #E2E8F0;'
            f'border-radius:6px;font-size:12px;color:#475569;text-align:center;">'
            f'Active Slice: <strong style="color:#0F172A;">{len(df_f)}</strong> of <strong>{n_total}</strong> catchments'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.button(
            "Reset All Filters",
            use_container_width=True,
            key="sb_reset",
            on_click=_reset_sidebar_filters,
        )

        with st.expander("Zero-Fabrication & MRSAC Status", expanded=False):
            st.markdown(
                "<div style='font-size:11px;line-height:1.55;color:#334155;'>"
                "<strong>Inventory Policy:</strong> <code>INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS</code><br>"
                "<strong>Rule:</strong> <code>ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE</code> — "
                "unrecorded digital layers never mean zero structures on the ground.<br><br>"
                "<strong>Note:</strong> Macro-level screening only; field VES &amp; infiltration tests remain mandatory."
                "</div>",
                unsafe_allow_html=True,
            )

        with st.expander("Data Provenance & v3 Status", expanded=False):
            lock_txt = (
                f"PASS ({prov_status['locked_asset_count']}/4 locked)"
                if prov_status.get("baselines_all_pass")
                else "Registry / Lock Check Unavailable"
            )
            v3_txt = "Active (CGWB + GSDA separated)" if prov_status.get("v3_gw_available") else "Fallback (Phase 7 only)"
            sk_txt = "Active (Experimental HS-1984)" if prov_status.get("v3_sk_exp_available") else "Unavailable"
            st.markdown(
                f"<div style='font-size:11px;line-height:1.55;color:#334155;'>"
                f"<strong>Phase 3/4 SHA-256 Locks:</strong> {lock_txt}<br>"
                f"<strong>Registry Assets:</strong> {prov_status.get('raw_source_count', 0)} raw &middot; "
                f"{prov_status.get('processed_asset_count', 0)} processed<br>"
                f"<strong>Maharashtra CRS:</strong> <code>{prov_status.get('maharashtra_crs', 'EPSG:32643')}</code><br>"
                f"<strong>Stage 2 v3 GW Ledger:</strong> {v3_txt}<br>"
                f"<strong>Seasonal Kendall Sensitivity:</strong> {sk_txt}"
                f"</div>",
                unsafe_allow_html=True,
            )

    # -------------------------------------------------------------------------
    # SINGLE CLEAN TOP HEADER + UNIFIED 5-WORKSPACE NAVIGATION BAR
    # -------------------------------------------------------------------------
    st.markdown(
        f'<div class="jd-topbar">'
        f'<div>'
        f'<div class="jd-topbar-title">'
        f'<span style="width:10px;height:10px;background:#38BDF8;border-radius:50%;display:inline-block;"></span>'
        f'JalDrishti-AI &mdash; Watershed Prioritization &amp; Decision Support'
        f'</div>'
        f'<div class="jd-topbar-sub">Auditable Four-Pillar MCDA &middot; 10-Year CGWB/GSDA Well Telemetry &middot; Decoupled MAR vs SWH Screening</div>'
        f'</div>'
        f'<div class="jd-pilot-pill">Maharashtra Pilot &middot; {n_total} Catchments &middot; {n_districts} Districts</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    nav_cols = st.columns(5)
    for col, page_name in zip(nav_cols, NAV):
        with col:
            if st.button(
                page_name,
                use_container_width=True,
                type="primary" if cur == page_name else "secondary",
                key=f"top_nav_{page_name}",
            ):
                navigate_to(page_name)

    st.markdown(
        '<div style="font-size:11.5px;color:#475569;background:#FFFFFF;border:1px solid #E2E8F0;'
        'border-radius:7px;padding:6px 12px;margin:4px 0 8px 0;">'
        '<strong>Planner Workflow:</strong> '
        '&#9312; Filter &amp; prioritize in <strong>Overview</strong> &rarr; '
        '&#9313; Inspect basin proof, CGWB/GSDA telemetry &amp; checklists on <strong>Priority Map</strong> &rarr; '
        '&#9314; Benchmark candidates in <strong>Compare</strong> &rarr; '
        '&#9315; Export <strong>District View</strong> CSVs or <strong>All Results &amp; Dossiers</strong>.'
        '</div>',
        unsafe_allow_html=True,
    )

    # Compact collapsible statutory bar (preserves full legal notice without crowding screen)
    with st.expander("STATUTORY PLANNING NOTICE & Data Provenance Policy (Click to expand)", expanded=False):
        st.markdown(
            "All priority ranks, scores, and MAR/SWH screening classifications are **macro-scale preliminary outputs** "
            "(HydroATLAS Level 8 catchments, average 594 km²). They do **not** constitute civil works approval or DPR sanction. "
            "MRSAC Jalyukt Shivar GIS layers remain tagged `INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS` "
            "(`ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE`); an unrecorded digital inventory must NEVER be interpreted as zero physical structures."
        )

    # =========================================================================
    # WORKSPACE 1 — OVERVIEW
    # =========================================================================
    if cur == "Overview":
        f_total = len(df_f)
        f_urgent = int((df_f["urgency"] == "URGENT").sum())
        f_crit = int((df_f["urgency"] == "CRITICAL").sum())
        f_mod = int((df_f["urgency"] == "MODERATE").sum())
        f_mon = int((df_f["total_monitoring_well_count"] > 0).sum())
        f_mon_wells = int(df_f["total_monitoring_well_count"].sum())
        n_total_wells = int(df["total_monitoring_well_count"].sum())
        scope_note = f" &middot; Filtered: <strong>{district_sel}</strong>" if district_sel != "All districts" else ""

        st.markdown(
            f'<h1 class="jd-page-title">Statewide Watershed Command Overview</h1>'
            f'<p class="jd-page-sub">Showing <strong>{f_total}</strong> of {n_total} Level 8 basins '
            f'({f_mon} monitored by {f_mon_wells:,} active wells; state baseline: {n_monitored} basins, '
            f'{n_total_wells:,} CGWB/GSDA wells){scope_note}.</p>',
            unsafe_allow_html=True,
        )

        with st.expander("Quick Guide: Understanding AHP, Groundwater Trend, MAR, SWH & Evidence Confidence", expanded=False):
            st.markdown(
                '<div class="jd-glossary-grid">'
                '<div class="jd-glossary-card">'
                '<div class="jd-glossary-title">AHP Priority Score (0–100)</div>'
                'Analytic Hierarchy Process weighted score across Water Stress (35%), Hydro-climatic Variability (25%), '
                'Agricultural Vulnerability (25%), and Terrain Degradation (15%). Higher = more urgent distress.'
                '</div>'
                '<div class="jd-glossary-card">'
                '<div class="jd-glossary-title">Groundwater Trend (Sen &beta;, m/yr)</div>'
                '10-year pre-monsoon depth-to-water trend. Positive (<code>+ m/yr</code>) means the water table is '
                '<strong>dropping deeper</strong> (depleting); negative (<code>- m/yr</code>) means recovery.'
                '</div>'
                '<div class="jd-glossary-card">'
                '<div class="jd-glossary-title">MAR (Managed Aquifer Recharge)</div>'
                'Subsurface structures (percolation tanks, recharge shafts) screened for <strong>Tier 1 basins '
                'with verified GW depletion (&beta; &gt; 0) and &ge;2 monitoring wells</strong>.'
                '</div>'
                '<div class="jd-glossary-card">'
                '<div class="jd-glossary-title">SWH (Surface Water Harvesting)</div>'
                'Surface impoundment (check dams, nala bunds, farm ponds) screened for <strong>Tier 1 basins '
                'with clay-rich soils and runoff</strong> suited to surface storage over deep seepage.'
                '</div>'
                '<div class="jd-glossary-card">'
                '<div class="jd-glossary-title">Evidence Confidence</div>'
                'Data reliability tier combining village coverage (&ge;50% / &ge;90%) and multi-year well telemetry. '
                '<strong>High</strong> supports field DPR survey; <strong>Low</strong> signals a monitoring gap.'
                '</div>'
                '</div>',
                unsafe_allow_html=True,
            )

        # Row 1: 4 Equal-Height KPI Tiles (Dynamic to active filter!)
        def _pct_str(val: int) -> str:
            return f"{(val / f_total * 100):.1f}%" if f_total else "0.0%"

        st.markdown(
            '<div class="jd-section-hdr">1. Priority &amp; Monitoring Snapshot</div>'
            '<div class="jd-section-sub">Consensus urgency tiers across 5 planning MCDA weighting scenarios alongside empirical observation-well coverage.</div>',
            unsafe_allow_html=True,
        )

        tc = st.columns(4, gap="medium")
        tile_specs = [
            ("URGENT (Tier 1)", f_urgent, f"{_pct_str(f_urgent)} of slice", "Top 20% consensus priority", "Ranked in top 20% across &ge;4/5 MCDA scenarios (median rank &le; 104).", URGENCY["URGENT"]),
            ("CRITICAL (Tier 2)", f_crit, f"{_pct_str(f_crit)} of slice", "Elevated stress watch", "High stress in 2–3 scenarios or median rank &le; 180; targeted checks needed.", URGENCY["CRITICAL"]),
            ("MODERATE (Tier 3)", f_mod, f"{_pct_str(f_mod)} of slice", "Lower relative macro stress", "Lower baseline vulnerability; maintain periodic seasonal monitoring.", URGENCY["MODERATE"]),
            ("MONITORED BASINS", f_mon, f"{_pct_str(f_mon)} covered", f"{f_mon_wells:,} active wells", "Catchments with &ge;1 CGWB or GSDA monitoring station (2015–2024).", CONFIDENCE["High"]),
        ]
        for col, (lbl, num, tag, subline, desc, pal) in zip(tc, tile_specs):
            col.markdown(
                f'<div class="jd-tile" style="border-left-color:{pal["color"]};">'
                f'<div class="jd-tile-top">'
                f'<span class="jd-tile-label" style="color:{pal["color"]};">{lbl}</span>'
                f'<span class="jd-tile-tag" style="color:{pal["color"]};">{tag}</span>'
                f'</div>'
                f'<div class="jd-tile-num" style="color:{pal["color"]};">{num}</div>'
                f'<div class="jd-tile-subline">{subline}</div>'
                f'<div class="jd-tile-desc">{desc}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        # Row 2: Balanced Priority-Evidence Matrix + Distinct MAR/SWH Intervention Screening
        st.markdown(
            '<div class="jd-section-hdr">2. Decision Matrix &amp; Decoupled Intervention Eligibility</div>'
            '<div class="jd-section-sub">Pairs urgency with data confidence to guide field readiness, and separates subsurface MAR from surface SWH screening.</div>',
            unsafe_allow_html=True,
        )

        m_left, m_right = st.columns([13, 11], gap="medium")
        matrix_counts = pd.crosstab(df_f["urgency"], df_f["confidence_tier"]).reindex(
            index=["URGENT", "CRITICAL", "MODERATE"],
            columns=["High", "Medium", "Low"],
        ).fillna(0).astype(int)

        with m_left:
            with st.container(border=True):
                st.markdown('<div class="jd-card-title">Priority &times; Evidence Confidence Matrix</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="jd-card-sub">Rows show MCDA urgency tier; columns show evidence reliability '
                    '(village coverage + multi-year well telemetry).</div>',
                    unsafe_allow_html=True,
                )

                cell_styles = {
                    ("URGENT", "High"):     ("#EAFAF1", "#86EFAC", "#166534", "DPR Field Survey"),
                    ("URGENT", "Medium"):   ("#EBF3FB", "#93C5FD", "#1E40AF", "Run VES Check"),
                    ("URGENT", "Low"):      ("#FEF2F2", "#FCA5A5", "#991B1B", "Measure Wells First"),
                    ("CRITICAL", "High"):   ("#FFF7ED", "#FDBA74", "#9A3412", "Feasibility Check"),
                    ("CRITICAL", "Medium"): ("#FFFBEB", "#FDE68A", "#92400E", "Drainage Audit"),
                    ("CRITICAL", "Low"):    ("#FEF2F2", "#FECACA", "#B91C1C", "Telemetry Gap"),
                    ("MODERATE", "High"):   ("#F8FAFC", "#CBD5E1", "#334155", "Routine Monitor"),
                    ("MODERATE", "Medium"): ("#F8FAFC", "#CBD5E1", "#475569", "Periodic Check"),
                    ("MODERATE", "Low"):    ("#F1F5F9", "#CBD5E1", "#64748B", "Expand Network"),
                }
                row_meta = [
                    ("URGENT", "URGENT (Tier 1)", URGENCY["URGENT"]["color"]),
                    ("CRITICAL", "CRITICAL (Tier 2)", URGENCY["CRITICAL"]["color"]),
                    ("MODERATE", "MODERATE (Tier 3)", URGENCY["MODERATE"]["color"]),
                ]

                rows_html = ""
                for rk, rlabel, rcolor in row_meta:
                    row_sum = int(matrix_counts.loc[rk].sum())
                    cells_html = f'<th class="jd-row-hdr"><span style="color:{rcolor};">&#9679;</span> {rlabel}</th>'
                    for ck in ["High", "Medium", "Low"]:
                        cnt = int(matrix_counts.loc[rk, ck])
                        bg, bd, tc_c, tag_txt = cell_styles[(rk, ck)]
                        if cnt == 0:
                            bg, bd, tc_c = "#F8FAFC", "#E2E8F0", "#94A3B8"
                        pct = f"{(cnt / f_total * 100):.1f}%" if f_total else "0.0%"
                        cells_html += (
                            f'<td class="jd-mcell" style="background:{bg};border-color:{bd};">'
                            f'<div class="jd-mcell-num" style="color:{tc_c};">{cnt}</div>'
                            f'<div class="jd-mcell-pct">{pct}</div>'
                            f'<div class="jd-mcell-tag" style="color:{tc_c};">{tag_txt}</div>'
                            f'</td>'
                        )
                    cells_html += f'<td class="jd-mtotal">{row_sum}</td>'
                    rows_html += f'<tr>{cells_html}</tr>'

                col_totals = [int(matrix_counts[ck].sum()) for ck in ["High", "Medium", "Low"]]
                tot_row = (
                    '<tr><th class="jd-row-hdr">Column Total</th>'
                    + "".join(f'<td class="jd-mtotal">{ct}</td>' for ct in col_totals)
                    + f'<td class="jd-mtotal" style="background:#EFF6FF;color:#1457A8;">{f_total}</td></tr>'
                )

                st.markdown(
                    '<div class="jd-matrix-wrap"><table class="jd-matrix-table">'
                    '<thead><tr>'
                    '<th class="jd-row-hdr">Priority Tier</th>'
                    '<th>High Evidence</th>'
                    '<th>Medium Evidence</th>'
                    '<th>Low / Data Gap</th>'
                    '<th>Total</th>'
                    '</tr></thead>'
                    f'<tbody>{rows_html}{tot_row}</tbody>'
                    '</table></div>',
                    unsafe_allow_html=True,
                )

                hh = int(matrix_counts.loc["URGENT", "High"])
                hm = int(matrix_counts.loc["URGENT", "Medium"])
                hl = int(matrix_counts.loc["URGENT", "Low"])
                st.markdown(
                    f'<div style="font-size:11.5px;color:#475569;margin-top:8px;padding-top:6px;'
                    f'border-top:1px dashed #E2E8F0;line-height:1.5;">'
                    f'<strong>Action Rule:</strong> <strong>{hh}</strong> URGENT+High basins qualify for immediate field DPR reconnaissance &middot; '
                    f'<strong>{hm}</strong> need VES resistivity verification &middot; '
                    f'<strong>{hl}</strong> require baseline well measurements before civil sanction.'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        with m_right:
            with st.container(border=True):
                st.markdown('<div class="jd-card-title">Decoupled MAR vs. SWH Screening (Active Slice)</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="jd-card-sub">MAR targets subsurface depletion; SWH targets clay-rich surface runoff. Both are screened independently for Tier 1 basins.</div>',
                    unsafe_allow_html=True,
                )
                f_mar = int(df_f["needs_recharge"].sum())
                f_swh = int(df_f["needs_harvesting"].sum())
                f_both = int((df_f["needs_recharge"] & df_f["needs_harvesting"]).sum())
                f_unmon = int((df_f["total_monitoring_well_count"] == 0).sum())
                n_mar_all = int(df["needs_recharge"].sum())
                f_mar_conf = int(df_f["mar_conflict_flag"].sum()) if "mar_conflict_flag" in df_f.columns else 0
                n_mar_conf_all = int(df["mar_conflict_flag"].sum()) if "mar_conflict_flag" in df.columns else 0

                if f_mar_conf == n_mar_conf_all:
                    conf_pill_txt = (
                        f"&#9888; {f_mar_conf} of {f_mar} Conflict-Flagged (Cat A preserved)"
                        "<div style='font-weight:500;font-size:10.5px;margin-top:2px;color:#7C2D12;'>"
                        "CGWB &amp; GSDA show opposing trend signs; flagged for field check without auto-downgrade."
                        "</div>"
                    )
                else:
                    conf_pill_txt = (
                        f"&#9888; {f_mar_conf} Conflict-Flagged in slice (Statewide: {n_mar_conf_all} of {n_mar_all}) &middot; Cat A preserved"
                        "<div style='font-weight:500;font-size:10.5px;margin-top:2px;color:#7C2D12;'>"
                        "Dual-agency disagreement never triggers automatic MAR downgrade."
                        "</div>"
                    )

                st.markdown(
                    f'<div class="jd-interv-grid">'
                    f'<div class="jd-interv-card jd-interv-mar">'
                    f'<div>'
                    f'<div class="jd-interv-kicker" style="color:#0E7490;">MAR &middot; Subsurface Recharge</div>'
                    f'<div class="jd-interv-num-row">'
                    f'<span class="jd-interv-num" style="color:#155E75;">{f_mar}</span>'
                    f'<span class="jd-interv-share">Cat A ({_pct_str(f_mar)})</span>'
                    f'</div>'
                    f'<div class="jd-interv-meta">'
                    f'<strong>Gate:</strong> Tier 1 + depleting GW (&beta; &gt; 0) + &ge;2 wells<br>'
                    f'<strong>Works:</strong> Percolation tanks, recharge shafts'
                    f'</div>'
                    f'</div>'
                    f'<div class="jd-conflict-pill">{conf_pill_txt}</div>'
                    f'</div>'
                    f'<div class="jd-interv-card jd-interv-swh">'
                    f'<div>'
                    f'<div class="jd-interv-kicker" style="color:#B45309;">SWH &middot; Surface Impoundment</div>'
                    f'<div class="jd-interv-num-row">'
                    f'<span class="jd-interv-num" style="color:#92400E;">{f_swh}</span>'
                    f'<span class="jd-interv-share">Cat A ({_pct_str(f_swh)})</span>'
                    f'</div>'
                    f'<div class="jd-interv-meta">'
                    f'<strong>Gate:</strong> Tier 1 + clay soil retention + surface runoff<br>'
                    f'<strong>Works:</strong> Check dams, nala bunds, farm ponds'
                    f'</div>'
                    f'</div>'
                    f'<div class="jd-swh-pill">Favored by low-permeability Deccan basalt vertisols ({f_both} also MAR-eligible)</div>'
                    f'</div>'
                    f'</div>'
                    f'<div class="jd-chip-row">'
                    f'<span class="jd-chip"><strong>Dual MAR + SWH:</strong> {f_both} basins</span>'
                    f'<span class="jd-chip" style="border-color:#FDBA74;background:#FFF7ED;color:#9A3412;"><strong>MAR Conflict-Flagged:</strong> {f_mar_conf} (Statewide: {n_mar_conf_all})</span>'
                    f'<span class="jd-chip"><strong>Unmonitored (0 wells):</strong> {f_unmon} basins</span>'
                    f'</div>'
                    f'<div style="font-size:11.5px;color:#475569;line-height:1.45;">'
                    f'Why SWH ({f_swh}) exceeds MAR ({f_mar}): High-clay vertisols retain surface water cleanly for check dams, '
                    f'whereas MAR additionally requires verified decadal pumping drawdown (&beta; &gt; 0) and &ge;2 observation wells.'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        # Row 3: Actionable Worklists with Clean Column Widths & Expandable Catchment Details
        st.markdown(
            '<div class="jd-section-hdr">3. Actionable Planning Worklists</div>'
            '<div class="jd-section-sub">Priority-ordered queues for field reconnaissance, groundwater verification, SWH/MAR screening, and telemetry gap closure.</div>',
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            st.markdown('<div class="jd-card-title">Filterable Worklist Queues &amp; Catchment Proof Inspector</div>', unsafe_allow_html=True)
            grp_visit = df_f[(df_f["urgency"] == "URGENT") & (df_f["confidence_tier"] == "High")].sort_values("rank_median_planning")
            grp_gw = df_f[(df_f["gw_depth_trend_median_m_yr"] > 0.05) | ((df_f["urgency"].isin(["URGENT", "CRITICAL"])) & (df_f["total_monitoring_well_count"] == 0))].sort_values("rank_median_planning")
            grp_swh = df_f[df_f["needs_harvesting"]].sort_values("rank_median_planning")
            grp_mar = df_f[df_f["needs_recharge"]].sort_values("rank_median_planning")
            grp_gap = df_f[df_f["confidence_tier"] == "Low"].sort_values("rank_median_planning")

            tabs = st.tabs([
                f"Ready for Field Survey ({len(grp_visit)})",
                f"Depleting / Unmonitored GW ({len(grp_gw)})",
                f"SWH Check Dams ({len(grp_swh)})",
                f"MAR Recharge ({len(grp_mar)})",
                f"Data Gaps ({len(grp_gap)})",
            ])

            def render_worklist_tab(sub_df: pd.DataFrame, tab_key: str):
                if sub_df.empty:
                    st.info("No catchments match this category under current filters.")
                    return

                show_rows = min(len(sub_df), 15)
                src = sub_df.head(show_rows).copy()

                disp = pd.DataFrame({
                    "Rank": src["rank_median_planning"].round(0).astype(int),
                    "Watershed": src["display_area_name"],
                    "District": src["district"],
                    "Catchment ID": src["HYBAS_ID"].astype(int),
                    "AHP Score": src["score_S2_AHP_Expert"].round(1),
                    "GW Trend (m/yr)": src["gw_depth_trend_median_m_yr"],
                    "MAR Screening": src["mar_short"],
                    "SWH Screening": src["swh_short"],
                })
                col_cfg = {
                    "Rank": st.column_config.NumberColumn("Rank", format="#%d", width="small", help="Median consensus priority rank across 5 planning MCDA scenarios (1 = highest stress)."),
                    "Watershed": st.column_config.TextColumn("Watershed / Taluka", width="medium"),
                    "District": st.column_config.TextColumn("District", width="small"),
                    "Catchment ID": st.column_config.NumberColumn("HydroBASINS ID", format="%d", width="small"),
                    "AHP Score": st.column_config.NumberColumn("AHP (0–100)", format="%.1f", width="small", help="Weighted 4-pillar AHP stress score."),
                    "GW Trend (m/yr)": st.column_config.NumberColumn("GW Trend (m/yr)", format="%+.3f", width="small", help="Sen slope beta: + = water level dropping deeper."),
                    "MAR Screening": st.column_config.TextColumn("MAR", width="small"),
                    "SWH Screening": st.column_config.TextColumn("SWH", width="small"),
                    "Primary Drivers": st.column_config.TextColumn("Top Mathematical Drivers", width="large"),
                }

                if tab_key in ("mar", "gw") and "conflict_class" in src.columns:
                    disp["Dual-Agency GW"] = src["conflict_class"].map(
                        lambda c: CONFLICT_DISPLAY_MAP.get(c, (str(c), "#94A3B8"))[0]
                    )
                    col_cfg["Dual-Agency GW"] = st.column_config.TextColumn("Dual-Agency GW (v3)", width="medium")

                if tab_key == "mar" and "mar_conflict_flag" in src.columns:
                    disp["MAR Conflict Flag"] = src["mar_conflict_flag"].map(
                        lambda f: "Flagged (Cat A preserved)" if bool(f) else "No Conflict"
                    )
                    col_cfg["MAR Conflict Flag"] = st.column_config.TextColumn("MAR Conflict Flag", width="small")

                disp["Primary Drivers"] = src["top_drivers_summary"]

                st.caption(f"Showing top {show_rows} of {len(sub_df)} matching catchments (ordered by median consensus rank).")
                st.dataframe(disp, column_config=col_cfg, use_container_width=True, hide_index=True, height=300)

                jc1, jc2 = st.columns([4, 1])
                with jc1:
                    opts = [
                        f"Rank #{int(r['rank_median_planning'])} · {r['display_area_name']} ({r['district']}) — {int(r['HYBAS_ID'])}"
                        for _, r in sub_df.head(30).iterrows()
                    ]
                    picked = st.selectbox("Select catchment to inspect details or open on map:", opts, key=f"jump_sel_{tab_key}")
                with jc2:
                    st.markdown('<div style="height:26px;"></div>', unsafe_allow_html=True)
                    if st.button("Open on Map", type="primary", use_container_width=True, key=f"jump_btn_{tab_key}"):
                        hid = int(picked.split(" — ")[-1])
                        st.session_state["map_sel_id"] = hid
                        st.session_state["prev_active_drawing_id"] = hid
                        navigate_to("Priority Map")

                sel_hid = int(picked.split(" — ")[-1])
                sel_row = sub_df[sub_df["HYBAS_ID"] == sel_hid].iloc[0]
                with st.expander(
                    f"Catchment Proof Preview — {sel_row['display_area_name']} ({sel_row['district']}, ID {sel_hid})",
                    expanded=False,
                ):
                    d1, d2, d3, d4 = st.columns(4)
                    d1.metric(
                        "Consensus Rank",
                        f"#{int(sel_row['rank_median_planning'])} / {n_total}",
                        f"{sel_row.get('scenario_stability', '')}",
                    )
                    d2.metric(
                        "AHP Stress Score",
                        f"{float(sel_row['score_S2_AHP_Expert']):.1f} / 100",
                        f"{int(sel_row.get('top20pct_count_planning', 0))}/5 scenarios Top 20%",
                    )
                    wells_tot = int(sel_row.get("total_monitoring_well_count", 0)) if pd.notna(sel_row.get("total_monitoring_well_count")) else 0
                    cgwb_n = int(sel_row.get("cgwb_monitoring_well_count", 0)) if pd.notna(sel_row.get("cgwb_monitoring_well_count")) else 0
                    gsda_n = int(sel_row.get("gsda_monitoring_well_count", 0)) if pd.notna(sel_row.get("gsda_monitoring_well_count")) else 0
                    d3.metric(
                        "GW Trend (Baseline)",
                        plain_trend(sel_row.get("gw_depth_trend_median_m_yr")),
                        f"{wells_tot} wells ({cgwb_n} CGWB / {gsda_n} GSDA)",
                    )
                    cov_v = float(sel_row.get("village_coverage_pct", 0.0)) if pd.notna(sel_row.get("village_coverage_pct")) else 0.0
                    d4.metric(
                        "Evidence Confidence",
                        str(sel_row.get("confidence_tier", "Low")),
                        f"{cov_v:.1f}% village coverage",
                    )

                    det_l, det_r = st.columns(2)
                    with det_l:
                        st.markdown(f"**MAR Screening:** {plain_mar(sel_row['provisional_action_category_MAR'])}")
                        st.markdown(f"**SWH Screening:** {plain_swh(sel_row['provisional_action_category_SWH'])}")
                        if bool(sel_row.get("mar_conflict_flag", False)):
                            st.warning(
                                f"MAR Conflict Flagged (Cat A eligibility preserved): {sel_row.get('conflict_explanation', '')}"
                            )
                    with det_r:
                        st.markdown(f"**Top Mathematical Drivers:** {sel_row.get('top_drivers_summary', 'N/A')}")
                        st.markdown(
                            f"**Recommended Field Action ({sel_row.get('field_action_category', '')}):** "
                            f"{sel_row.get('field_action_description', '')}"
                        )
                        if prov_status.get("v3_gw_available"):
                            cg_t = sel_row.get("cgwb_trend_median_m_yr")
                            gs_t = sel_row.get("gsda_trend_median_m_yr")
                            cg_txt = f"{float(cg_t):+.3f} m/yr" if pd.notna(cg_t) else "No >=5yr trend"
                            gs_txt = f"{float(gs_t):+.3f} m/yr" if pd.notna(gs_t) else "No >=5yr trend"
                            c_lbl = CONFLICT_DISPLAY_MAP.get(
                                str(sel_row.get("conflict_class", "")),
                                (str(sel_row.get("conflict_class", "N/A")), "#64748B"),
                            )[0]
                            st.caption(f"Dual-Agency v3 Telemetry — CGWB: {cg_txt} | GSDA: {gs_txt} ({c_lbl})")

            with tabs[0]:
                render_worklist_tab(grp_visit, "visit")
            with tabs[1]:
                render_worklist_tab(grp_gw, "gw")
            with tabs[2]:
                render_worklist_tab(grp_swh, "swh")
            with tabs[3]:
                render_worklist_tab(grp_mar, "mar")
            with tabs[4]:
                render_worklist_tab(grp_gap, "gap")

        # Row 4: Priority Distribution & Top Districts
        st.markdown(
            '<div class="jd-section-hdr">4. Statewide Tier Share &amp; District Concentration</div>'
            '<div class="jd-section-sub">Proportional split across urgency tiers and districts holding the highest concentration of Tier 1 urgent catchments.</div>',
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2, gap="medium")
        with c1:
            with st.container(border=True):
                if f_total == 0:
                    st.info("No catchments match the active sidebar filters.")
                else:
                    pie_df = pd.DataFrame({
                        "Tier": ["URGENT (Tier 1)", "CRITICAL (Tier 2)", "MODERATE (Tier 3)"],
                        "Count": [f_urgent, f_crit, f_mod],
                    })
                    fig_pie = px.pie(
                        pie_df, names="Tier", values="Count", hole=0.54,
                        color="Tier",
                        color_discrete_map={
                            "URGENT (Tier 1)": "#C0392B",
                            "CRITICAL (Tier 2)": "#D35400",
                            "MODERATE (Tier 3)": "#94A3B8",
                        },
                    )
                    fig_pie.update_traces(textinfo="percent+value", textposition="inside")
                    chart_theme(fig_pie, f"Priority Distribution (N = {f_total})", height=290)
                    st.plotly_chart(fig_pie, use_container_width=True, theme=None)

        with c2:
            with st.container(border=True):
                d_urg = (
                    df_f[df_f["urgency"] == "URGENT"]
                    .groupby("district")["HYBAS_ID"].count()
                    .sort_values(ascending=False)
                    .head(10)
                    .reset_index()
                    .rename(columns={"HYBAS_ID": "count"})
                )
                if d_urg.empty:
                    st.info("No URGENT basins in current filter slice.")
                else:
                    fig_bar = px.bar(
                        d_urg, x="district", y="count", text="count",
                        color_discrete_sequence=["#C0392B"],
                    )
                    fig_bar.update_traces(textposition="outside", cliponaxis=False)
                    chart_theme(fig_bar, "Top Districts by Urgent (Tier 1) Basins", height=290)
                    fig_bar.update_layout(xaxis_tickangle=-35, xaxis_title="", yaxis_title="Urgent Basins")
                    st.plotly_chart(fig_bar, use_container_width=True, theme=None)

        # Row 5: Environmental Stress vs Groundwater Response Scatter + Dual-Agency Conflict Breakdown
        st.markdown(
            '<div class="jd-section-hdr">5. Hydrogeological Diagnostics &amp; Dual-Agency Conflict Breakdown</div>'
            '<div class="jd-section-sub">Evaluates macro environmental stress against agency-stratified well trends (associative only, non-causal) and separates telemetry gaps from true inter-agency disagreement.</div>',
            unsafe_allow_html=True,
        )

        r5_left, r5_right = st.columns([6, 5], gap="medium")
        with r5_left:
            with st.container(border=True):
                st.markdown('<div class="jd-card-title">Environmental Stress vs. Groundwater Response</div>', unsafe_allow_html=True)
                sc_c1, sc_c2 = st.columns(2)
                with sc_c1:
                    agency_opts = ["Phase 6/7 Baseline Trend (CGWB)"]
                    if prov_status.get("v3_gw_available"):
                        agency_opts = [
                            "GSDA Shallow Dugwells (v3, 2015-2024)",
                            "CGWB Observation Wells (v3, 2015-2023)",
                            "Phase 6/7 Baseline Trend (CGWB)",
                        ]
                    ag_choice = st.selectbox("Groundwater Response Agency:", agency_opts, key="ov_scatter_ag")
                with sc_c2:
                    stress_choice = st.selectbox(
                        "Environmental Stress Axis:",
                        ["S4 MAR Suitability Score (0-100)", "S2 AHP Composite Score (0-100)"],
                        key="ov_scatter_x",
                    )

                y_col = "gw_depth_trend_median_m_yr"
                ag_well_col = "total_monitoring_well_count"
                ag_window_txt = "2015–2024 Combined Phase 6/7 Baseline"
                if "GSDA" in ag_choice and "gsda_trend_median_m_yr" in df_f.columns:
                    y_col = "gsda_trend_median_m_yr"
                    ag_well_col = "gsda_trend_well_count" if "gsda_trend_well_count" in df_f.columns else "gsda_monitoring_well_count"
                    ag_window_txt = "GSDA Shallow Unconfined Dugwells (2015–2024)"
                elif "CGWB Observation" in ag_choice and "cgwb_trend_median_m_yr" in df_f.columns:
                    y_col = "cgwb_trend_median_m_yr"
                    ag_well_col = "cgwb_trend_well_count" if "cgwb_trend_well_count" in df_f.columns else "cgwb_monitoring_well_count"
                    ag_window_txt = "CGWB Observation Wells / Piezometers (2015–2023)"

                x_col = "score_S4_Managed_Aquifer_Recharge" if "S4" in stress_choice else "score_S2_AHP_Expert"
                need_cols = [
                    "HYBAS_ID", "display_area_name", "district", "urgency",
                    x_col, y_col, ag_well_col, "total_monitoring_well_count",
                    "conflict_class", "provisional_action_category_MAR",
                ]
                sc_df = df_f[[c for c in need_cols if c in df_f.columns]].dropna(subset=[x_col, y_col]).copy()
                n_omitted = len(df_f) - len(sc_df)

                st.markdown(
                    f'<div class="jd-card-sub"><strong>Agency Sample:</strong> {ag_window_txt} &middot; '
                    f'<strong>Plotted:</strong> {len(sc_df)} basins &middot; '
                    f'<strong>Excluded (&lt;5 yr trend / unmonitored):</strong> {n_omitted} basins (kept separate, never zero-imputed).</div>',
                    unsafe_allow_html=True,
                )

                if len(sc_df) < 3:
                    st.info("Insufficient monitored catchments in active slice for correlation scatter.")
                else:
                    rho_val, p_val = spearmanr(sc_df[x_col], sc_df[y_col])
                    sc_df["Conflict Status"] = sc_df["conflict_class"].map(
                        lambda c: CONFLICT_DISPLAY_MAP.get(c, (str(c), "#94A3B8"))[0]
                    )
                    sc_df["MAR Cat A"] = sc_df["provisional_action_category_MAR"].str.startswith("Category A")
                    sc_df["MAR Label"] = sc_df["MAR Cat A"].map(lambda b: "MAR Cat A Eligible" if b else "Not MAR Cat A")
                    sc_df["Agency Wells"] = pd.to_numeric(sc_df[ag_well_col], errors="coerce").fillna(0).astype(int)
                    sc_df["Total Wells"] = pd.to_numeric(sc_df["total_monitoring_well_count"], errors="coerce").fillna(0).astype(int)
                    color_map = {lbl: hex_c for lbl, hex_c in CONFLICT_DISPLAY_MAP.values()}
                    fig_scat = px.scatter(
                        sc_df,
                        x=x_col,
                        y=y_col,
                        color="Conflict Status",
                        symbol="MAR Label",
                        color_discrete_map=color_map,
                        custom_data=[
                            "display_area_name", "district", "HYBAS_ID", "urgency",
                            "Agency Wells", "Total Wells", "Conflict Status", "MAR Label",
                        ],
                    )
                    fig_scat.update_traces(
                        hovertemplate=(
                            "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                            "HydroBASINS ID: %{customdata[2]} &middot; Priority: %{customdata[3]}<br>"
                            f"{stress_choice}: %{{x:.2f}}<br>"
                            "Agency Trend &beta;: %{y:+.3f} m/yr (+ = dropping deeper)<br>"
                            "Agency Trend Wells: %{customdata[4]} (Total Mapped: %{customdata[5]})<br>"
                            "Status: %{customdata[6]} &middot; %{customdata[7]}<extra></extra>"
                        )
                    )
                    fig_scat.add_hline(
                        y=0.0, line_dash="dash", line_color="#475569",
                        annotation_text="beta = 0 (Dropping > 0 / Rising <= 0)",
                    )
                    chart_theme(fig_scat, f"Associative Spearman rho = {rho_val:+.4f} (p = {p_val:.3g}, N = {len(sc_df)})", height=325)
                    fig_scat.update_layout(
                        xaxis_title=stress_choice,
                        yaxis_title="Pre-Monsoon Depth Trend beta (m/yr)",
                        legend_title="",
                    )
                    st.plotly_chart(fig_scat, use_container_width=True, theme=None)
                    st.markdown(
                        '<div class="jd-sci-note">'
                        '<strong>Interpretation &amp; Non-Causation Notice:</strong> Correlation (Spearman &rho;) is purely descriptive and '
                        '<strong>does not imply causation</strong>. Observed groundwater decline is <strong>not exclusively driven by macro environmental stress</strong>: '
                        'intensive borewell pumping, cropping shifts, and heterogeneous Deccan basalt confinement can drive drawdown independently of soil/terrain scores, '
                        'while shallow dugwells often reflect short-cycle monsoon recharge recovery.'
                        '</div>',
                        unsafe_allow_html=True,
                    )

        with r5_right:
            with st.container(border=True):
                st.markdown('<div class="jd-card-title">Dual-Agency Groundwater Conflict Classification</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="jd-card-sub">CGWB (2015–2023 Observation Wells) and GSDA (2015–2024 Shallow Dugwells) are stratified separately—never blended into one average.</div>',
                    unsafe_allow_html=True,
                )
                cc_order = [
                    "CONCORDANT_DEPLETING",
                    "AGENCY_DEPTH_CONFLICT",
                    "CONCORDANT_NON_DEPLETING",
                    "SINGLE_WELL_OR_SPARSE",
                    "UNMONITORED_OR_NO_TREND",
                    "UNAVAILABLE_V3_FALLBACK",
                ]
                cc_counts = df_f["conflict_class"].value_counts()
                cc_rows = []
                for code in cc_order:
                    cnt = int(cc_counts.get(code, 0))
                    if cnt == 0 and code == "UNAVAILABLE_V3_FALLBACK":
                        continue
                    if cnt > 0 or code != "UNAVAILABLE_V3_FALLBACK":
                        lbl, hex_c = CONFLICT_DISPLAY_MAP.get(code, (code, "#94A3B8"))
                        cc_rows.append({
                            "Code": code,
                            "Classification": lbl,
                            "Basins": cnt,
                            "Color": hex_c,
                            "LabelTxt": f"{cnt} ({(cnt / f_total * 100):.1f}%)" if f_total else "0 (0.0%)",
                        })
                cc_df = pd.DataFrame(cc_rows)
                if cc_df.empty:
                    st.info("No catchments match active filters for conflict classification.")
                else:
                    fig_cc = px.bar(
                        cc_df,
                        y="Classification",
                        x="Basins",
                        orientation="h",
                        text="LabelTxt",
                        color="Classification",
                        color_discrete_map={r["Classification"]: r["Color"] for _, r in cc_df.iterrows()},
                    )
                    fig_cc.update_traces(textposition="outside", cliponaxis=False)
                    chart_theme(fig_cc, f"Conflict & Monitoring Regimes (Active Slice N = {f_total})", height=285)
                    fig_cc.update_layout(
                        showlegend=False,
                        xaxis_title="Number of Catchments",
                        yaxis_title="",
                        yaxis=dict(autorange="reversed"),
                        margin=dict(l=10, r=60, t=38, b=14),
                    )
                    st.plotly_chart(fig_cc, use_container_width=True, theme=None)

                n_conf_slice = int((df_f["conflict_class"] == "AGENCY_DEPTH_CONFLICT").sum())
                n_sparse_slice = int((df_f["conflict_class"] == "SINGLE_WELL_OR_SPARSE").sum())
                n_unmon_slice = int((df_f["conflict_class"] == "UNMONITORED_OR_NO_TREND").sum())
                st.markdown(
                    f'<div class="jd-sci-note">'
                    f'<strong>Preserving Data Gaps vs. True Disagreement:</strong> '
                    f'<strong>{n_conf_slice}</strong> basins exhibit true opposing agency signs (<code>AGENCY_DEPTH_CONFLICT</code>), whereas '
                    f'<strong>{n_sparse_slice}</strong> are single-well/single-agency sparse and <strong>{n_unmon_slice}</strong> lack &ge;5-year records '
                    f'(<code>UNMONITORED_OR_NO_TREND</code> — missing evidence, never assumed stable).'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        # Row 6: Data Quality, Provenance Integrity & Boundary Coverage
        st.markdown(
            '<div class="jd-section-hdr">6. Data Provenance Locks &amp; Boundary Coverage</div>'
            '<div class="jd-section-sub">Automated verification across protected Phase 3/4 SHA-256 baselines, soil mass conservation, and HydroATLAS village mapping coverage.</div>',
            unsafe_allow_html=True,
        )

        r6_left, r6_right = st.columns([6, 5], gap="medium")
        with r6_left:
            with st.container(border=True):
                st.markdown('<div class="jd-card-title">Data Quality, Telemetry &amp; Provenance Health</div>', unsafe_allow_html=True)
                n_trend_v3 = int(df["has_valid_premonsoon_trend_v3"].sum()) if "has_valid_premonsoon_trend_v3" in df.columns else int(df["gw_depth_trend_median_m_yr"].notna().sum())
                gsda_short_n = int(df["gsda_short_record_well_count"].sum()) if "gsda_short_record_well_count" in df.columns and df["gsda_short_record_well_count"].notna().any() else 0
                gsda_trend_n = int(df["gsda_trend_well_count"].sum()) if "gsda_trend_well_count" in df.columns and df["gsda_trend_well_count"].notna().any() else 0
                max_mb_err = soil_mb.get("max_abs_err_g_kg", np.nan)
                mb_err_txt = f"{max_mb_err:.3f} g/kg" if pd.notna(max_mb_err) else "N/A"
                dq_rows = [
                    {"Check": "Protected Baseline SHA-256 Locks", "Verified Status": "4 / 4 PASS (Immutable)" if prov_status.get("baselines_all_pass") else "Registry Unavailable"},
                    {"Check": "Registered Data Assets (YAML)", "Verified Status": f"{prov_status.get('raw_source_count', 0)} raw · {prov_status.get('processed_asset_count', 0)} processed"},
                    {"Check": "Soil Texture Mass Conservation", "Verified Status": f"{soil_mb.get('pass_count', 0)} / {soil_mb.get('valid_count', 0)} mapped PASS (max err {mb_err_txt})"},
                    {"Check": "CGWB + GSDA Monitoring Wells", "Verified Status": f"{int(df['cgwb_monitoring_well_count'].sum()):,} CGWB (2015-2023) + {int(df['gsda_monitoring_well_count'].sum()):,} GSDA (2015-2024)"},
                    {"Check": "GSDA Short-Record Retention (v3)", "Verified Status": f"{gsda_trend_n:,} >=5yr trend + {gsda_short_n:,} short-record" if prov_status.get("v3_gw_available") else "v3 GW Unavailable (Fallback)"},
                    {"Check": "Valid Pre-Monsoon Trend Basins", "Verified Status": f"{n_trend_v3} / {n_total} ({n_trend_v3 / n_total * 100:.1f}%)"},
                ]
                dq_cfg = {
                    "Check": st.column_config.TextColumn("Verification Check", width="medium"),
                    "Verified Status": st.column_config.TextColumn("Verified Status", width="medium"),
                }
                st.dataframe(pd.DataFrame(dq_rows), column_config=dq_cfg, use_container_width=True, hide_index=True, height=245)

        with r6_right:
            with st.container(border=True):
                st.markdown('<div class="jd-card-title">Village Boundary Coverage Quality (Active Slice)</div>', unsafe_allow_html=True)
                cov_counts = (
                    df_f["village_coverage_flag"]
                    .value_counts()
                    .rename_axis("Coverage Flag")
                    .reset_index(name="Basins")
                )
                if cov_counts.empty:
                    st.info("No catchments in active slice for coverage breakdown.")
                else:
                    fig_cov = px.bar(cov_counts, x="Coverage Flag", y="Basins", text="Basins", color_discrete_sequence=["#256D68"])
                    fig_cov.update_traces(textposition="outside", cliponaxis=False)
                    chart_theme(fig_cov, f"Boundary Coverage Distribution (N = {f_total})", height=215)
                    fig_cov.update_layout(xaxis_title="", yaxis_title="Basins")
                    st.plotly_chart(fig_cov, use_container_width=True, theme=None)
                st.caption(
                    "Border catchments with <50% Maharashtra village coverage are flagged in Confidence Scoring and never disguised as complete observations."
                )

    # =========================================================================
    # WORKSPACE 2 — PRIORITY MAP & CATCHMENT PROOF INSPECTOR
    # =========================================================================
    elif cur == "Priority Map":
        st.markdown(
            '<h1 class="jd-page-title">Priority Map &amp; Per-Catchment Mathematical Proof</h1>'
            '<p class="jd-page-sub">Click any basin on the map (or select from the inspector) to view the exact '
            '4-pillar score breakdown, 13-indicator contributions, MAR/SWH rule gates, and groundwater reliability.</p>',
            unsafe_allow_html=True,
        )

        gdf_f = gdf[gdf["HYBAS_ID"].isin(df_f["HYBAS_ID"])].copy()
        if df_f.empty or gdf_f.empty:
            st.warning(
                "No watersheds match the active sidebar filters. Adjust filters in the left sidebar or reset below to inspect catchments."
            )
            st.button(
                "Reset Active Sidebar Filters",
                type="primary",
                key="pm_empty_reset",
                on_click=_reset_sidebar_filters,
            )
            st.stop()

        avail_ids = sorted(df_f["HYBAS_ID"].unique().tolist())
        urgent_ids = df_f[df_f["urgency"] == "URGENT"]["HYBAS_ID"].tolist()
        default_id = urgent_ids[0] if urgent_ids else avail_ids[0]

        sel_id = st.session_state.get("map_sel_id", default_id)
        if sel_id not in avail_ids:
            sel_id = default_id
            st.session_state["map_sel_id"] = sel_id

        map_col, panel_col = st.columns([11, 13], gap="medium")

        with map_col:
            if "map_layer" not in st.session_state:
                st.session_state["map_layer"] = "urgency"

            lt_cols = st.columns(6)
            layer_opts = [
                ("urgency", "Priority"),
                ("score", "AHP Score"),
                ("conf", "Confidence"),
                ("gw", "GW Trend"),
                ("conflict", "GW Conflict"),
                ("soil", "Soil Type"),
            ]
            for col, (lk, llbl) in zip(lt_cols, layer_opts):
                with col:
                    if st.button(
                        llbl,
                        use_container_width=True,
                        type="primary" if st.session_state["map_layer"] == lk else "secondary",
                        key=f"layer_{lk}",
                    ):
                        st.session_state["map_layer"] = lk
                        st.rerun()

            layer = st.session_state["map_layer"]
            zoom_sel = st.checkbox("Auto-zoom map to selected catchment", value=False, key="map_auto_zoom")

            if gdf_f.empty:
                st.warning("No watersheds match your active sidebar filters.")
            else:
                if zoom_sel and sel_id in gdf_f["HYBAS_ID"].values:
                    b = gdf_f[gdf_f["HYBAS_ID"] == sel_id].geometry.iloc[0].bounds
                    center_lat = (b[1] + b[3]) / 2.0
                    center_lon = (b[0] + b[2]) / 2.0
                    m = folium.Map(location=[center_lat, center_lon], zoom_start=10, tiles="OpenStreetMap")
                else:
                    m = folium.Map(location=[19.2, 76.4], zoom_start=7, tiles="OpenStreetMap")

                cols_needed = [
                    "HYBAS_ID", "display_area_name", "district", "rank_median_planning",
                    "score_S2_AHP_Expert", "urgency", "confidence_tier",
                    "gw_depth_trend_median_m_yr", "total_monitoring_well_count",
                    "conflict_class", "mar_conflict_flag",
                    "village_infiltration_proxy", "village_coverage_pct",
                    "top_drivers_summary", "geometry",
                ]
                gdf_simple = gdf_f[[c for c in cols_needed if c in gdf_f.columns]].copy()
                gdf_simple["geometry"] = gdf_simple["geometry"].simplify(0.008)
                gdf_simple["rank_lbl"] = gdf_simple["rank_median_planning"].apply(lambda x: f"#{int(x)} / 518")
                gdf_simple["score_lbl"] = gdf_simple["score_S2_AHP_Expert"].apply(lambda x: f"{float(x):.1f} / 100")
                gdf_simple["gw_lbl"] = gdf_simple.apply(
                    lambda r: f"{plain_trend(r['gw_depth_trend_median_m_yr'])} ({int(r['total_monitoring_well_count'])} wells)",
                    axis=1,
                )
                gdf_simple["conflict_lbl"] = gdf_simple["conflict_class"].apply(
                    lambda c: CONFLICT_DISPLAY_MAP.get(c, (str(c), "#94A3B8"))[0]
                )
                gdf_simple["cov_lbl"] = gdf_simple["village_coverage_pct"].apply(lambda x: f"{float(x):.1f}%")

                def style_fn(feat):
                    p = feat["properties"]
                    hid = p.get("HYBAS_ID")
                    is_active = hid == sel_id
                    color = "#94A3B8"
                    bc = "#0F172A" if is_active else "#334155"
                    wt = 3.5 if is_active else 0.7
                    op = 0.88 if is_active else 0.65
                    dash = None

                    if layer == "urgency":
                        color = MAP_URGENCY_COLOR.get(p.get("urgency", "MODERATE"), "#94A3B8")
                    elif layer == "score":
                        sc = float(p.get("score_S2_AHP_Expert", 35.0))
                        if sc >= 50:
                            color = "#991B1B"
                        elif sc >= 44:
                            color = "#DC2626"
                        elif sc >= 38:
                            color = "#F59E0B"
                        else:
                            color = "#94A3B8"
                    elif layer == "conf":
                        color = MAP_CONFIDENCE_COLOR.get(p.get("confidence_tier", "Low"), "#94A3B8")
                    elif layer == "gw":
                        t = p.get("gw_depth_trend_median_m_yr")
                        if t is None or pd.isna(t):
                            color, bc, dash, op = GW_COLORS["no_data"], "#94A3B8", "4,3", 0.45
                        elif float(t) > 0.05:
                            color = GW_COLORS["fast_drop"]
                        elif float(t) > 0.00:
                            color = GW_COLORS["slow_drop"]
                        elif float(t) >= -0.05:
                            color = GW_COLORS["stable"]
                        else:
                            color = GW_COLORS["rising"]
                    elif layer == "conflict":
                        cc = str(p.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
                        color = CONFLICT_DISPLAY_MAP.get(cc, ("", "#94A3B8"))[1]
                        if cc in ("UNMONITORED_OR_NO_TREND", "UNAVAILABLE_V3_FALLBACK"):
                            dash, op = "4,3", 0.50
                    else:
                        inf = p.get("village_infiltration_proxy")
                        if inf is None or pd.isna(inf):
                            color, bc, dash, op = "#E2E8F0", "#94A3B8", "4,3", 0.45
                        elif float(inf) > 1.30:
                            color = "#1E8449"
                        elif float(inf) >= 1.00:
                            color = "#7FB3A8"
                        else:
                            color = "#C4B5A5"

                    s = {"fillColor": color, "color": bc, "weight": wt, "fillOpacity": op}
                    if dash and not is_active:
                        s["dashArray"] = dash
                    return s

                fg = folium.FeatureGroup(name="watersheds")
                folium.GeoJson(
                    gdf_simple,
                    tooltip=folium.GeoJsonTooltip(
                        fields=["display_area_name", "district", "rank_lbl", "score_lbl", "urgency", "gw_lbl", "conflict_lbl", "cov_lbl", "top_drivers_summary"],
                        aliases=["Watershed:", "District:", "Consensus Rank:", "AHP Score:", "Urgency:", "GW Telemetry:", "Dual-Agency Status:", "Village Coverage:", "Top Drivers:"],
                        sticky=True,
                    ),
                    style_function=style_fn,
                ).add_to(fg)

                map_state = st_folium(
                    m,
                    feature_group_to_add=fg,
                    use_container_width=True,
                    height=580,
                    returned_objects=["last_object_clicked"],
                    key="watershed_priority_map",
                )

                clicked = map_state.get("last_object_clicked") if map_state else None
                if clicked and isinstance(clicked, dict):
                    clat, clng = clicked.get("lat"), clicked.get("lng")
                    if clat is not None and clng is not None:
                        hit = gdf_f[gdf_f.geometry.contains(Point(clng, clat))]
                        if not hit.empty:
                            hid_int = int(hit.iloc[0]["HYBAS_ID"])
                            if hid_int != st.session_state.get("prev_active_drawing_id"):
                                st.session_state["prev_active_drawing_id"] = hid_int
                                st.session_state["map_sel_id"] = hid_int
                                st.rerun()

                # Dynamic Legend reflecting active filter counts
                if layer == "urgency":
                    legend_items = [
                        ("#C0392B", f"URGENT Tier 1 ({int((gdf_f['urgency']=='URGENT').sum())})"),
                        ("#D35400", f"CRITICAL Tier 2 ({int((gdf_f['urgency']=='CRITICAL').sum())})"),
                        ("#94A3B8", f"MODERATE Tier 3 ({int((gdf_f['urgency']=='MODERATE').sum())})"),
                    ]
                elif layer == "score":
                    legend_items = [
                        ("#991B1B", "Severe AHP Score (>= 50)"),
                        ("#DC2626", "High AHP Score (44 - 50)"),
                        ("#F59E0B", "Moderate AHP Score (38 - 44)"),
                        ("#94A3B8", "Lower AHP Score (< 38)"),
                    ]
                elif layer == "conf":
                    legend_items = [
                        ("#1E8449", f"HIGH ({int((gdf_f['confidence_tier']=='High').sum())})"),
                        ("#1457A8", f"MEDIUM ({int((gdf_f['confidence_tier']=='Medium').sum())})"),
                        ("#94A3B8", f"LOW / Gap ({int((gdf_f['confidence_tier']=='Low').sum())})"),
                    ]
                elif layer == "gw":
                    legend_items = [
                        ("#C0392B", "Dropping fast (> +0.05 m/yr)"),
                        ("#E07A2F", "Dropping slowly (0 to +0.05 m/yr)"),
                        ("#94A3B8", "Stable (-0.05 to 0 m/yr)"),
                        ("#27AE60", "Rising (< -0.05 m/yr)"),
                        ("#E2E8F0", "Inconclusive / Unmonitored"),
                    ]
                elif layer == "conflict":
                    legend_items = [
                        (hex_c, f"{lbl} ({int((gdf_f['conflict_class'] == code).sum())})")
                        for code, (lbl, hex_c) in CONFLICT_DISPLAY_MAP.items()
                        if (gdf_f["conflict_class"] == code).any()
                    ]
                else:
                    legend_items = [
                        ("#1E8449", "Permeable (Perm. Index > 1.30 ratio)"),
                        ("#7FB3A8", "Moderate (1.00 - 1.30 ratio)"),
                        ("#C4B5A5", "Clay Vertisol (< 1.00 ratio)"),
                    ]

                leg_html = '<div class="jd-legend"><strong>Active Map Legend (Filtered View):</strong><div class="jd-legend-items">'
                for col_hex, lbl in legend_items:
                    leg_html += f'<div class="jd-legend-item"><span class="jd-legend-swatch" style="background:{col_hex};"></span>{lbl}</div>'
                leg_html += "</div></div>"
                st.markdown(leg_html, unsafe_allow_html=True)

        # --- RIGHT COLUMN: Structured, Tabbed Proof Inspector inside native st.container ---
        with panel_col:
            with st.container(border=True):
                opts = [f"Rank #{int(df.loc[df['HYBAS_ID']==h, 'rank_median_planning'].iloc[0])} · {name_map.get(h, 'Area')} — {h}" for h in avail_ids]
                curr_idx = avail_ids.index(sel_id)
                sel_label = st.selectbox("Select Catchment to Inspect:", opts, index=curr_idx, key=f"insp_sel_{sel_id}")
                picked_id = int(sel_label.split(" — ")[-1])
                if picked_id != sel_id:
                    st.session_state["map_sel_id"] = picked_id
                    st.session_state["prev_active_drawing_id"] = picked_id
                    st.rerun()

                row = df[df["HYBAS_ID"] == sel_id].iloc[0]
                area_name = str(row.get("display_area_name", f"Area {sel_id}"))
                district_nm = str(row.get("district", "Maharashtra"))
                taluka_nm = str(row.get("taluka", ""))
                urgency_lv = str(row.get("urgency", "MODERATE"))
                conf_lv = str(row.get("confidence_tier", "Low"))
                rank_med = int(row.get("rank_median_planning", 0))
                s2_score = float(row.get("score_S2_AHP_Expert", 0.0))

                cov_badge = ""
                if bool(row.get("border_edge_caveat_flag", False)):
                    cov_badge = badge_html(f"Edge Coverage {row['village_coverage_pct']:.0f}%", {"warn": {"color": "#B45309", "light": "#FEF3C7", "border": "#F59E0B", "dot": "#D97706"}}, "warn")

                st.markdown(
                    f'<div style="border-bottom:1px solid #E2E8F0;padding-bottom:.65rem;margin-bottom:.65rem;">'
                    f'<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">'
                    f'<div>'
                    f'<div style="font-size:18px;font-weight:800;color:#0F172A;">{area_name}</div>'
                    f'<div style="font-size:12px;color:#475569;">Taluka: <strong>{taluka_nm}</strong> &middot; District: <strong>{district_nm}</strong> &middot; ID: <code>{sel_id}</code> &middot; {row["sub_area_km2"]:.0f} km&sup2;</div>'
                    f'</div>'
                    f'<div style="text-align:right;white-space:nowrap;">'
                    f'<div style="font-size:20px;font-weight:900;color:#1457A8;">Rank #{rank_med} <span style="font-size:12px;color:#64748B;">/ 518</span></div>'
                    f'<div style="font-size:11.5px;font-weight:700;color:#334155;">AHP Score: {s2_score:.2f} / 100</div>'
                    f'</div>'
                    f'</div>'
                    f'<div style="margin-top:8px;display:flex;gap:6px;flex-wrap:wrap;">'
                    f'{badge_html(f"{urgency_lv} PRIORITY", URGENCY, urgency_lv)}'
                    f'{badge_html(f"{conf_lv.upper()} EVIDENCE", CONFIDENCE, conf_lv)}'
                    f'{cov_badge}'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                # Plain-English District Planner Digest above Proof Tabs
                c_code_hdr = str(row.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
                _gw_planner_map = {
                    "CONCORDANT_DEPLETING": "Both CGWB and GSDA independently verify pre-monsoon groundwater decline (&beta; &gt; 0).",
                    "AGENCY_DEPTH_CONFLICT": "CGWB &amp; GSDA show opposite trend directions across aquifer depths — field VES &amp; local well check needed.",
                    "CONCORDANT_NON_DEPLETING": "Observed well stations across both agencies do not show net long-term decline.",
                    "SINGLE_WELL_OR_SPARSE": "Only a single agency or single long-record well is available — verify aquifer conditions locally before heavy civil spend.",
                    "UNMONITORED_OR_NO_TREND": "No &ge;5-year continuous monitoring record in this basin — lack of trend data is NOT evidence of stability.",
                    "UNAVAILABLE_V3_FALLBACK": "Showing combined Phase 6/7 baseline well summary (v3 agency split unavailable).",
                }
                gw_digest_line = _gw_planner_map.get(c_code_hdr, "Review Tab 3 for full dual-agency telemetry details.")
                mar_note_hdr = " <strong>[Conflict-Flagged · Cat A preserved]</strong>" if bool(row.get("mar_conflict_flag", False)) else ""
                st.markdown(
                    f'<div class="jd-planner-digest">'
                    f'<div class="jd-planner-digest-title">District Planner Summary &mdash; Plain-English Verdict</div>'
                    f'<div><strong>1. Field Readiness:</strong> {row.get("field_action_category", "")} &mdash; '
                    f'Ranked <strong>#{rank_med} of {n_total}</strong> ({row.get("scenario_stability", "")}; top driver: <em>{row.get("top_driver_1", "N/A")}</em>).</div>'
                    f'<div><strong>2. Screening Fit:</strong> MAR: <strong>{row["mar_short"]}</strong>{mar_note_hdr} &middot; SWH: <strong>{row["swh_short"]}</strong>.</div>'
                    f'<div><strong>3. Groundwater Signal:</strong> {gw_digest_line}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                it1, it2, it3, it4 = st.tabs(["Why Ranked #X", "MAR vs SWH Proof", "GW Evidence & Caveats", "Field Export"])

                # --- TAB 1: Exact Mathematical Rank Proof ---
                with it1:
                    st.markdown(
                        f'<div class="jd-proof-box">'
                        f'<strong>Consensus Rule Proof:</strong> {row.get("consensus_rule_verdict", "")}<br>'
                        f'<strong>Top-20% Scenarios:</strong> {row.get("scenarios_in_top20pct", "")} &middot; '
                        f'<strong>Stability:</strong> {row["scenario_stability"]} '
                        f'(IQR: {row.get("rank_iqr_planning", 0):.0f} | SD: {row.get("rank_std_planning", 0):.1f})'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

                    # 4-Pillar Contribution vs State Median
                    p_labels = [PILLAR_SPEC[k]["label"] for k in PILLAR_SPEC]
                    p_contribs = [float(row.get(f"pillar_contrib_s2_{k.lower()}", 0.0)) for k in PILLAR_SPEC]
                    p_max = [PILLAR_SPEC[k]["s2_pillar_weight"] * 100.0 for k in PILLAR_SPEC]
                    p_meds = [float(df[f"pillar_contrib_s2_{k.lower()}"].median()) for k in PILLAR_SPEC]

                    fig_pil = go.Figure()
                    fig_pil.add_trace(go.Bar(
                        name="This Catchment (pts)",
                        y=p_labels, x=p_contribs, orientation="h",
                        marker_color="#1457A8",
                        text=[f"{v:.1f} / {m:.0f}" for v, m in zip(p_contribs, p_max)],
                        textposition="auto",
                    ))
                    fig_pil.add_trace(go.Bar(
                        name="State Median (pts)",
                        y=p_labels, x=p_meds, orientation="h",
                        marker_color="#CBD5E1",
                        text=[f"{v:.1f}" for v in p_meds],
                        textposition="auto",
                    ))
                    chart_theme(fig_pil, f"4-Pillar Exact Contribution (Sum = {sum(p_contribs):.2f} / 100)", height=235)
                    fig_pil.update_layout(barmode="group", xaxis_title="AHP Points Contributed", yaxis=dict(autorange="reversed"))
                    st.plotly_chart(fig_pil, use_container_width=True, theme=None)

                    # FIXED 0-100 Scenario Score Chart
                    scen_items = [
                        ("S1 Equal", "score_S1_Equal_Pillars", "rank_S1_Equal_Pillars"),
                        ("S2 AHP", "score_S2_AHP_Expert", "rank_S2_AHP_Expert"),
                        ("S3 Entropy", "score_S3_Shannon_Entropy", "rank_S3_Shannon_Entropy"),
                        ("S4 MAR", "score_S4_Managed_Aquifer_Recharge", "rank_S4_Managed_Aquifer_Recharge"),
                        ("S5 SWH", "score_S5_Surface_Water_Harvesting", "rank_S5_Surface_Water_Harvesting"),
                        ("S7 Winsor", "score_S7_Winsorized_AHP", "rank_S7_Winsorized_AHP"),
                    ]
                    s_names = [s[0] for s in scen_items]
                    s_scores = [float(row.get(s[1], 0.0)) for s in scen_items]
                    s_ranks = [int(row.get(s[2], 0)) for s in scen_items]
                    bar_colors = ["#C0392B" if rk <= 104 else "#1457A8" for rk in s_ranks]

                    fig_sc = go.Figure(data=[go.Bar(
                        x=s_names, y=s_scores, marker_color=bar_colors,
                        text=[f"{sc:.1f}<br>(#{rk})" for sc, rk in zip(s_scores, s_ranks)],
                        textposition="outside",
                    )])
                    chart_theme(fig_sc, "Multi-Scenario Scores (0-100 Scale · Red = Top 20% Rank <= 104)", height=235)
                    fig_sc.update_layout(yaxis_range=[0, 100], showlegend=False, yaxis_title="MCDA Score (0-100)")
                    st.plotly_chart(fig_sc, use_container_width=True, theme=None)

                    with st.expander("Full 13-Indicator Mathematical Contribution Table", expanded=False):
                        ind_df = build_indicator_proof_df(row, df)
                        st.dataframe(ind_df, use_container_width=True, hide_index=True, height=320)

                # --- TAB 2: Decoupled MAR vs SWH Screening Gate Proof ---
                with it2:
                    if bool(row.get("mar_conflict_flag", False)):
                        c_b = row.get("cgwb_trend_median_m_yr")
                        g_b = row.get("gsda_trend_median_m_yr")
                        c_s = f"{float(c_b):+.3f} m/yr" if pd.notna(c_b) else "N/A"
                        g_s = f"{float(g_b):+.3f} m/yr" if pd.notna(g_b) else "N/A"
                        st.markdown(
                            f'<div class="jd-proof-box" style="border-left-color:#D97706;background:#FFFBEB;">'
                            f'<strong>MAR Agency / Depth Conflict Flagged (Category A Preserved — Not Auto-Downgraded)</strong><br>'
                            f'<span style="font-size:11.5px;color:#334155;">'
                            f'CGWB ({c_s}) and GSDA shallow dugwells ({g_s}) show opposing signs (<code>AGENCY_DEPTH_CONFLICT</code>). '
                            f'MAR Category A screening eligibility remains intact per Phase 2 governance; verify deep vs. shallow basalt compartments via field VES before siting percolation vs. shaft structures.'
                            f'</span></div>',
                            unsafe_allow_html=True,
                        )

                    gcol1, gcol2 = st.columns(2)
                    with gcol1:
                        st.markdown(
                            f'<div class="jd-proof-box" style="border-left-color:#1457A8;">'
                            f'<strong>Managed Aquifer Recharge (MAR)</strong><br>'
                            f'<span style="font-size:11.5px;color:#334155;">{row.get("mar_gate_summary", "")}</span>'
                            f'<div style="margin-top:6px;">{render_gate_rows(row.get("mar_gate_trace", ""))}</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                        st.caption(row.get("provisional_screening_rationale_MAR", ""))
                    with gcol2:
                        st.markdown(
                            f'<div class="jd-proof-box" style="border-left-color:#D97706;">'
                            f'<strong>Surface Water Harvesting (SWH)</strong><br>'
                            f'<span style="font-size:11.5px;color:#334155;">{row.get("swh_gate_summary", "")}</span>'
                            f'<div style="margin-top:6px;">{render_gate_rows(row.get("swh_gate_trace", ""))}</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                        st.caption(row.get("provisional_screening_rationale_SWH", ""))

                # --- TAB 3: Dual-Agency Groundwater Comparison, CIs & Experimental Sensitivity ---
                with it3:
                    trend_v = row.get("gw_depth_trend_median_m_yr")
                    trend_sd = row.get("gw_depth_trend_std_m_yr")
                    sd_str = f"± {float(trend_sd):.3f} m/yr" if pd.notna(trend_sd) else "N/A"
                    rech_v = row.get("gw_seasonal_recharge_median_m")
                    rech_str = f"+{float(rech_v):.2f} m" if pd.notna(rech_v) else "N/A"

                    c_code = str(row.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
                    c_lbl, c_hex = CONFLICT_DISPLAY_MAP.get(c_code, (c_code, "#64748B"))

                    if prov_status.get("v3_gw_available") and c_code != "UNAVAILABLE_V3_FALLBACK":
                        def _fmt_ci(lo, hi):
                            return f"[{float(lo):+.3f}, {float(hi):+.3f}]" if (pd.notna(lo) and pd.notna(hi)) else "Inconclusive (<5 yrs)"

                        def _fmt_beta(val):
                            return f"{float(val):+.4f} m/yr" if pd.notna(val) else "Inconclusive (<5 yrs)"

                        def _fmt_depth_pair(pre_v, post_v):
                            p1 = f"{float(pre_v):.2f}" if pd.notna(pre_v) else "N/A"
                            p2 = f"{float(post_v):.2f}" if pd.notna(post_v) else "N/A"
                            return f"{p1} / {p2} m"

                        def _fmt_sk_base(tau, p_1982):
                            if pd.isna(p_1982):
                                return "Unavailable (&lt;3 yrs/quarter)"
                            return f"&tau; = {float(tau):+.3f}, unadjusted p(1982) = {float(p_1982):.4f}"

                        st.markdown(
                            f'<div class="jd-proof-box" style="border-left-color:{c_hex};">'
                            f'<strong>Dual-Agency Stratification Status (No Blind Averaging):</strong> '
                            f'<span style="color:{c_hex};font-weight:800;">{c_lbl}</span> '
                            f'(<code>{c_code}</code>)<br>'
                            f'<span style="font-size:11.5px;color:#334155;">{row.get("conflict_explanation", "")}</span><br>'
                            f'<span style="font-size:11px;color:#475569;">Why separated: CGWB monitors <strong>2015–2023 observation piezometers</strong> across deeper zones, '
                            f'whereas GSDA monitors <strong>2015–2024 unconfined dug wells</strong> sensitive to shallow monsoon recharge. They are never pooled into one average.</span>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                        # Side-by-Side CGWB & GSDA Agency Cards (Established Metrics Only)
                        c_cov = int(row.get("cgwb_monitoring_well_count", 0))
                        c_tr = int(row.get("cgwb_trend_well_count", 0)) if pd.notna(row.get("cgwb_trend_well_count")) else 0
                        c_sh = int(row.get("cgwb_short_record_well_count", 0)) if pd.notna(row.get("cgwb_short_record_well_count")) else 0
                        c_rech = row.get("cgwb_seasonal_recharge_median_m")
                        c_rech_s = f"{float(c_rech):+.2f} m" if pd.notna(c_rech) else "N/A"
                        c_b_slope = row.get("cgwb_basin_series_slope_m_yr")
                        c_b_str = f"{float(c_b_slope):+.4f} m/yr" if pd.notna(c_b_slope) else "Inconclusive"
                        c_stat_txt = (
                            f"{c_cov} wells ({c_tr} &ge;5yr, {c_sh} short)"
                            if c_cov > 0 else "0 mapped (Unmonitored)"
                        )

                        g_cov = int(row.get("gsda_monitoring_well_count", 0))
                        g_tr = int(row.get("gsda_trend_well_count", 0)) if pd.notna(row.get("gsda_trend_well_count")) else 0
                        g_sh = int(row.get("gsda_short_record_well_count", 0)) if pd.notna(row.get("gsda_short_record_well_count")) else 0
                        g_depth = row.get("gsda_well_depth_median_m")
                        g_d_txt = f"{float(g_depth):.1f} m" if pd.notna(g_depth) else "N/A"
                        g_rech = row.get("gsda_seasonal_recharge_median_m")
                        g_rech_s = f"{float(g_rech):+.2f} m" if pd.notna(g_rech) else "N/A"
                        g_b_slope = row.get("gsda_basin_series_slope_m_yr")
                        g_b_str = f"{float(g_b_slope):+.4f} m/yr" if pd.notna(g_b_slope) else "Inconclusive"
                        g_2023 = row.get("gsda_trend_2015_2023_mayjun_m_yr")
                        g_2023_note = (
                            f"<br>&bull; Window-matched 2015–2023 slope: <code>{float(g_2023):+.4f} m/yr</code>"
                            if pd.notna(g_2023) else ""
                        )
                        g_stat_txt = (
                            f"{g_cov} wells ({g_tr} &ge;5yr, {g_sh} short)"
                            if g_cov > 0 else "0 mapped (Unmonitored)"
                        )

                        ag1, ag2 = st.columns(2, gap="small")
                        with ag1:
                            st.markdown(
                                f'<div class="jd-gw-agency-card jd-gw-cgwb">'
                                f'<div class="jd-gw-head">'
                                f'<div>'
                                f'<div class="jd-gw-title">CGWB Observation Wells</div>'
                                f'<div class="jd-gw-sub">Observation_Well / Piezometer Network</div>'
                                f'</div>'
                                f'<span class="jd-gw-tag" style="background:#DBEAFE;color:#1E40AF;">2015–2023 (9 yrs)</span>'
                                f'</div>'
                                f'<div class="jd-gw-kv-grid">'
                                f'<div class="jd-gw-kv"><div class="jd-gw-kv-lbl">Stations Mapped</div><div class="jd-gw-kv-val">{c_stat_txt}</div></div>'
                                f'<div class="jd-gw-kv"><div class="jd-gw-kv-lbl">Station Median &beta;</div><div class="jd-gw-kv-val">{_fmt_beta(row.get("cgwb_trend_median_m_yr"))}</div></div>'
                                f'<div class="jd-gw-kv"><div class="jd-gw-kv-lbl">Basin Sen &amp; 95% CI</div><div class="jd-gw-kv-val">{_fmt_ci(row.get("cgwb_sen_ci_low_m_yr"), row.get("cgwb_sen_ci_high_m_yr"))}</div></div>'
                                f'<div class="jd-gw-kv"><div class="jd-gw-kv-lbl">Pre / Post (Rise &Delta;h)</div><div class="jd-gw-kv-val">{_fmt_depth_pair(row.get("cgwb_pre_wl_median_mbgl"), row.get("cgwb_post_wl_median_mbgl"))} ({c_rech_s})</div></div>'
                                f'</div>'
                                f'<div style="font-size:11px;color:#334155;margin-top:4px;">'
                                f'&bull; Basin-series Sen slope: <strong>{c_b_str}</strong><br>'
                                f'&bull; Established SK (1982 unadjusted): {_fmt_sk_base(row.get("cgwb_seasonal_kendall_tau"), row.get("cgwb_seasonal_kendall_p"))}'
                                f'</div>'
                                f'</div>',
                                unsafe_allow_html=True,
                            )
                        with ag2:
                            st.markdown(
                                f'<div class="jd-gw-agency-card jd-gw-gsda">'
                                f'<div class="jd-gw-head">'
                                f'<div>'
                                f'<div class="jd-gw-title">GSDA Shallow Dugwells</div>'
                                f'<div class="jd-gw-sub">Unconfined Village Dug Wells (Med depth: {g_d_txt})</div>'
                                f'</div>'
                                f'<span class="jd-gw-tag" style="background:#CCFBF1;color:#115E59;">2015–2024 (10 yrs)</span>'
                                f'</div>'
                                f'<div class="jd-gw-kv-grid">'
                                f'<div class="jd-gw-kv"><div class="jd-gw-kv-lbl">Stations Mapped</div><div class="jd-gw-kv-val">{g_stat_txt}</div></div>'
                                f'<div class="jd-gw-kv"><div class="jd-gw-kv-lbl">Station Median &beta;</div><div class="jd-gw-kv-val">{_fmt_beta(row.get("gsda_trend_median_m_yr"))}</div></div>'
                                f'<div class="jd-gw-kv"><div class="jd-gw-kv-lbl">Basin Sen &amp; 95% CI</div><div class="jd-gw-kv-val">{_fmt_ci(row.get("gsda_sen_ci_low_m_yr"), row.get("gsda_sen_ci_high_m_yr"))}</div></div>'
                                f'<div class="jd-gw-kv"><div class="jd-gw-kv-lbl">Pre / Post (Rise &Delta;h)</div><div class="jd-gw-kv-val">{_fmt_depth_pair(row.get("gsda_pre_wl_median_mbgl"), row.get("gsda_post_wl_median_mbgl"))} ({g_rech_s})</div></div>'
                                f'</div>'
                                f'<div style="font-size:11px;color:#334155;margin-top:4px;">'
                                f'&bull; Basin-series Sen slope: <strong>{g_b_str}</strong>{g_2023_note}<br>'
                                f'&bull; Established SK (1982 unadjusted): {_fmt_sk_base(row.get("gsda_seasonal_kendall_tau"), row.get("gsda_seasonal_kendall_p"))}'
                                f'</div>'
                                f'</div>',
                                unsafe_allow_html=True,
                            )

                        # Interactive 95% CI Visual Comparison across Agencies
                        ci_items = []
                        for ag_lbl, b_col, lo_col, hi_col, med_col, clr in (
                            ("GSDA Dugwells (2015–2024)", "gsda_basin_series_slope_m_yr", "gsda_sen_ci_low_m_yr", "gsda_sen_ci_high_m_yr", "gsda_trend_median_m_yr", "#0F766E"),
                            ("CGWB Observation (2015–2023)", "cgwb_basin_series_slope_m_yr", "cgwb_sen_ci_low_m_yr", "cgwb_sen_ci_high_m_yr", "cgwb_trend_median_m_yr", "#1457A8"),
                        ):
                            bv, lv, hv, mv = row.get(b_col), row.get(lo_col), row.get(hi_col), row.get(med_col)
                            if pd.notna(bv) and pd.notna(lv) and pd.notna(hv):
                                ci_items.append((ag_lbl, float(bv), float(lv), float(hv), float(mv) if pd.notna(mv) else np.nan, clr))

                        if ci_items:
                            fig_ci = go.Figure()
                            for ag_lbl, bv, lv, hv, mv, clr in ci_items:
                                fig_ci.add_trace(go.Scatter(
                                    x=[bv],
                                    y=[ag_lbl],
                                    mode="markers",
                                    name=f"{ag_lbl} Basin Sen 95% CI",
                                    marker=dict(size=10, color=clr),
                                    error_x=dict(
                                        type="data",
                                        symmetric=False,
                                        array=[max(0.0, hv - bv)],
                                        arrayminus=[max(0.0, bv - lv)],
                                        color=clr,
                                        thickness=2.5,
                                        width=7,
                                    ),
                                    hovertemplate=(
                                        f"<b>{ag_lbl}</b><br>"
                                        f"Basin Sen Slope: {bv:+.4f} m/yr<br>"
                                        f"95% CI: [{lv:+.4f}, {hv:+.4f}] m/yr<extra></extra>"
                                    ),
                                ))
                                if pd.notna(mv):
                                    fig_ci.add_trace(go.Scatter(
                                        x=[mv],
                                        y=[ag_lbl],
                                        mode="markers",
                                        name=f"{ag_lbl} Station Median",
                                        marker=dict(size=9, symbol="diamond", color="#DC2626" if mv > 0 else "#16A34A", line=dict(width=1, color="#0F172A")),
                                        hovertemplate=f"<b>{ag_lbl}</b><br>Station-Slope Median: {mv:+.4f} m/yr<extra></extra>",
                                    ))
                            fig_ci.add_vline(x=0.0, line_dash="dash", line_color="#475569", annotation_text="β = 0 (Decline > 0)")
                            chart_theme(fig_ci, "Pre-Monsoon Depth Trend & 95% Confidence Intervals (+ = Dropping Deeper)", height=195)
                            fig_ci.update_layout(xaxis_title="Sen Slope β (m/yr)", yaxis_title="", showlegend=False, margin=dict(l=10, r=20, t=36, b=28))
                            st.plotly_chart(fig_ci, use_container_width=True, theme=None)
                        else:
                            st.info("Insufficient >=5-year monitoring series in this basin to compute 95% Sen confidence intervals (missing data preserved).")

                        # Strictly Separate EXPERIMENTAL Diagnostic Sensitivity Section
                        def _fmt_exp_row(agency_name: str, p82, p84, vif, shift):
                            if pd.isna(p84):
                                return f"<strong>{agency_name}:</strong> Insufficient quarterly pairing (&lt;3 yrs/season) — unavailable."
                            shift_map = {
                                "LOST_SIGNIFICANCE": "Significance attenuated (p moved >= 0.05)",
                                "GAINED_SIGNIFICANCE": "Gained significance (p moved < 0.05)",
                                "RETAINED_SIGNIFICANT": "Remained significant (p < 0.05)",
                                "RETAINED_NON_SIGNIFICANT": "Remained non-significant (p >= 0.05)",
                            }
                            sh_lbl = shift_map.get(str(shift), str(shift))
                            p82_s = f"{float(p82):.4f}" if pd.notna(p82) else "N/A"
                            return (
                                f"<strong>{agency_name}:</strong> Unadj. p(1982)=<code>{p82_s}</code> &rarr; "
                                f"<strong>HS-1984 p=<code>{float(p84):.4f}</code></strong> &middot; "
                                f"VIF=<code>{float(vif):.2f}</code> &middot; <em>{sh_lbl}</em>"
                            )

                        exp_cgwb = _fmt_exp_row(
                            "CGWB (2015–2023)",
                            row.get("cgwb_seasonal_kendall_p"),
                            row.get("cgwb_sk_p_cov_adjusted_exp"),
                            row.get("cgwb_sk_vif_exp"),
                            row.get("cgwb_sk_sig_shift_exp"),
                        )
                        exp_gsda = _fmt_exp_row(
                            "GSDA (2015–2024)",
                            row.get("gsda_seasonal_kendall_p"),
                            row.get("gsda_sk_p_cov_adjusted_exp"),
                            row.get("gsda_sk_vif_exp"),
                            row.get("gsda_sk_sig_shift_exp"),
                        )
                        st.markdown(
                            f'<div class="jd-exp-box">'
                            f'<div class="jd-exp-badge">EXPERIMENTAL &middot; DIAGNOSTIC SENSITIVITY ONLY (NOT VALIDATED)</div><br>'
                            f'<strong>Hirsch–Slack (1984) Covariance-Adjusted Seasonal Kendall Check:</strong><br>'
                            f'&bull; {exp_cgwb}<br>'
                            f'&bull; {exp_gsda}<br>'
                            f'<span style="font-size:11px;color:#581C87;">'
                            f'Why experimental: Quarterly depths within a year are serially correlated (VIF &gt; 1), so unadjusted 1982 p-values overstate precision. '
                            f'Shown strictly as statistical sensitivity diagnostics; never treated as validated findings or used to modify MAR/SWH eligibility.'
                            f'</span>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                    else:
                        st.markdown(
                            f'<div class="jd-proof-box">'
                            f'<strong>Empirical Well Reliability:</strong> {row.get("gw_reliability_label", "")}<br>'
                            f'<strong>Stations Mapped:</strong> {int(row["total_monitoring_well_count"])} total '
                            f'(CGWB: {int(row["cgwb_monitoring_well_count"])}, GSDA: {int(row["gsda_monitoring_well_count"])}, '
                            f'with >=5yr trend: {int(row.get("wells_with_trend_count", 0))})<br>'
                            f'<strong>Theil-Sen Trend (2015-2024):</strong> {plain_trend(trend_v)} (Spread SD: {sd_str})<br>'
                            f'<strong>Median Seasonal Rise (Delta h):</strong> {rech_str}'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                    st.markdown(
                        f'<div class="jd-proof-box" style="border-left-color:#D97706;background:#FFFBEB;">'
                        f'<strong>Data Provenance, Missing-Data Policy &amp; Boundary Caveats</strong><br>'
                        f'&bull; <strong>Established Phase 6/7 Baseline Trend / Rise:</strong> {plain_trend(trend_v)} (Station SD: {sd_str}; Seasonal Delta h: {rech_str})<br>'
                        f'&bull; <strong>Boundary Coverage:</strong> {row.get("border_caveat_detail", "")}<br>'
                        f'&bull; <strong>Imputed Indicators:</strong> {row.get("imputed_indicators_note", "None")}<br>'
                        f'&bull; <strong>Structure Inventory:</strong> <code>{row.get("inventory_status", "")}</code> '
                        f'(<code>{row.get("inventory_data_policy", "")}</code>)'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

                # --- TAB 4: Field Action & Exports ---
                with it4:
                    simple_rec = generate_simple_recommendation(row)
                    st.markdown(
                        f'<div class="jd-proof-box">'
                        f'<strong>Problem:</strong> {simple_rec["problem"]}<br>'
                        f'<strong>Suggested Option:</strong> {simple_rec["suggested"]}<br>'
                        f'<strong>Immediate Field Step:</strong> {simple_rec["next_step"]}'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

                    v_opts = ["Not Visited", "Reconnaissance Complete", "Hydrogeology Surveyed", "Assessment Complete"]
                    curr_v = st.session_state["field_validation_status"].get(sel_id, "Not Visited")
                    new_v = st.selectbox("Session Validation Status:", v_opts, index=v_opts.index(curr_v), key=f"v_stat_{sel_id}")
                    if new_v != curr_v:
                        st.session_state["field_validation_status"][sel_id] = new_v

                    b1, b2 = st.columns(2)
                    with b1:
                        st.download_button(
                            "Download Field Visit Checklist",
                            data=generate_field_visit_checklist(row),
                            file_name=f"Field_Checklist_{sel_id}.md",
                            mime="text/markdown",
                            use_container_width=True,
                            key=f"dl_chk_{sel_id}",
                        )
                    with b2:
                        if st.button("Compare This Catchment", use_container_width=True, type="primary", key=f"go_cmp_{sel_id}"):
                            st.session_state["cmp_preset_ids"] = [sel_id]
                            if "cmp_multi" in st.session_state:
                                del st.session_state["cmp_multi"]
                            navigate_to("Compare")

                    mar_p = REPORTS_DIR / "mar_category_a" / f"DPR_MAR_HYBAS_{sel_id}.md"
                    swh_p = REPORTS_DIR / "swh_category_a" / f"DPR_SWH_HYBAS_{sel_id}.md"
                    d_col1, d_col2 = st.columns(2)
                    with d_col1:
                        if mar_p.exists():
                            st.download_button("Download MAR Screening Dossier", mar_p.read_text(encoding="utf-8"), file_name=mar_p.name, mime="text/markdown", use_container_width=True, key=f"dl_mar_{sel_id}")
                    with d_col2:
                        if swh_p.exists():
                            st.download_button("Download SWH Screening Dossier", swh_p.read_text(encoding="utf-8"), file_name=swh_p.name, mime="text/markdown", use_container_width=True, key=f"dl_swh_{sel_id}")
                    if not mar_p.exists() and not swh_p.exists():
                        st.info(
                            "Compiled DPR Screening Dossiers are generated specifically for Tier 1 Category A candidates (12 MAR, 75 SWH). "
                            "Download the catchment-specific Field Visit Checklist above for all basins."
                        )

    # =========================================================================
    # WORKSPACE 3 — DISTRICT VIEW
    # =========================================================================
    elif cur == "District View":
        st.markdown(
            '<h1 class="jd-page-title">District Decision Dossiers &amp; Field Planning</h1>'
            '<p class="jd-page-sub">District-level priority breakdown, monitoring coverage, and downloadable planning CSV.</p>',
            unsafe_allow_html=True,
        )

        presel = st.session_state.get("dist_presel", districts[0] if districts else "Nashik")
        def_idx = districts.index(presel) if presel in districts else 0
        sel_dist = st.selectbox("Select District:", districts, index=def_idx, key="dist_sel")
        df_dist = df[df["district"] == sel_dist].copy().sort_values("rank_median_planning")
        if df_dist.empty:
            st.info(f"No catchments found for district '{sel_dist}'.")
        else:
            dk1, dk2, dk3, dk4, dk5 = st.columns(5)
            kpis = [
                (len(df_dist), "Total Catchments", f"In {sel_dist}", "#0F172A"),
                (int((df_dist["urgency"] == "URGENT").sum()), "URGENT (Tier 1)", "Immediate reconnaissance", "#C0392B"),
                (int((df_dist["confidence_tier"] == "High").sum()), "High Evidence", ">=3 wells & 10yr trend", "#1E8449"),
                (int(df_dist["needs_recharge"].sum()), "MAR Eligible", "Subsurface recharge", "#1457A8"),
                (int(df_dist["needs_harvesting"].sum()), "SWH Eligible", "Check dams / bunds", "#D97706"),
            ]
            for col, (num, lbl, desc, color) in zip([dk1, dk2, dk3, dk4, dk5], kpis):
                col.markdown(
                    f'<div class="jd-tile" style="border-left-color:{color};min-height:98px;">'
                    f'<div class="jd-tile-label" style="color:{color};">{lbl}</div>'
                    f'<div class="jd-tile-num" style="color:{color};font-size:28px;">{num}</div>'
                    f'<div class="jd-tile-desc">{desc}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            st.markdown('<div style="height:.7rem;"></div>', unsafe_allow_html=True)

            cc1, cc2 = st.columns(2)
            with cc1:
                with st.container(border=True):
                    urg_counts = df_dist["urgency"].value_counts().reindex(["URGENT", "CRITICAL", "MODERATE"]).fillna(0)
                    fig_dp = px.pie(
                        names=["URGENT", "CRITICAL", "MODERATE"],
                        values=urg_counts.values,
                        hole=0.52,
                        color_discrete_sequence=["#C0392B", "#D35400", "#94A3B8"],
                    )
                    chart_theme(fig_dp, f"Priority Tier Mix — {sel_dist}", height=260)
                    st.plotly_chart(fig_dp, use_container_width=True, theme=None)

            with cc2:
                with st.container(border=True):
                    tv = df_dist["gw_depth_trend_median_m_yr"].dropna()
                    if not tv.empty:
                        def cat_t(v):
                            v = float(v)
                            if v > 0.05: return "Dropping fast"
                            if v > 0.00: return "Dropping slowly"
                            if v >= -0.05: return "Stable"
                            return "Rising"

                        tc_df = tv.apply(cat_t).value_counts().reset_index()
                        tc_df.columns = ["Trend", "Count"]
                        fig_dt = px.bar(
                            tc_df, x="Trend", y="Count", color="Trend",
                            color_discrete_map={"Dropping fast": "#C0392B", "Dropping slowly": "#E07A2F", "Stable": "#94A3B8", "Rising": "#27AE60"},
                        )
                        chart_theme(fig_dt, f"Groundwater Trend (2015-2024) — {sel_dist}", height=260)
                        fig_dt.update_layout(showlegend=False, xaxis_title="", yaxis_title="Basins")
                        st.plotly_chart(fig_dt, use_container_width=True, theme=None)
                    else:
                        st.info("No continuous 5-year groundwater telemetry in this district.")

            with st.container(border=True):
                st.markdown(f'<div class="jd-card-title">Ranked Catchments &amp; Drivers — {sel_dist}</div>', unsafe_allow_html=True)
                tbl = pd.DataFrame({
                    "Rank": df_dist["rank_median_planning"].round(0).astype(int),
                    "Area": df_dist["display_area_name"],
                    "Taluka": df_dist["taluka"],
                    "Priority": df_dist["urgency"],
                    "Confidence": df_dist["confidence_tier"],
                    "AHP Score": df_dist["score_S2_AHP_Expert"].round(1),
                    "MAR": df_dist["mar_short"],
                    "SWH": df_dist["swh_short"],
                    "Dual-Agency GW": df_dist["conflict_class"].map(lambda c: CONFLICT_DISPLAY_MAP.get(c, (str(c), "#94A3B8"))[0]),
                    "GW Trend (m/yr)": df_dist["gw_depth_trend_median_m_yr"],
                    "Wells": df_dist["total_monitoring_well_count"].fillna(0).astype(int),
                    "Top Mathematical Drivers": df_dist["top_drivers_summary"],
                })
                dist_cfg = {
                    "Rank": st.column_config.NumberColumn("Rank", format="#%d", width="small"),
                    "AHP Score": st.column_config.NumberColumn("AHP (0-100)", format="%.1f", width="small"),
                    "GW Trend (m/yr)": st.column_config.NumberColumn("GW Trend (m/yr)", format="%+.3f", width="small"),
                    "Wells": st.column_config.NumberColumn("Wells", format="%d", width="small"),
                    "Dual-Agency GW": st.column_config.TextColumn("Dual-Agency GW (v3)", width="medium"),
                    "Top Mathematical Drivers": st.column_config.TextColumn("Top Mathematical Drivers", width="large"),
                }
                st.dataframe(tbl, column_config=dist_cfg, use_container_width=True, hide_index=True, height=380)

                dj1, dj2 = st.columns([4, 1])
                with dj1:
                    d_opts = [
                        f"Rank #{int(r['rank_median_planning'])} · {r['display_area_name']} ({r['taluka']}) — {int(r['HYBAS_ID'])}"
                        for _, r in df_dist.iterrows()
                    ]
                    d_picked = st.selectbox("Open catchment from this district in Proof Inspector:", d_opts, key="dist_jump_sel")
                with dj2:
                    st.markdown('<div style="height:26px;"></div>', unsafe_allow_html=True)
                    if st.button("Open on Map", type="primary", use_container_width=True, key="dist_jump_btn"):
                        hid = int(d_picked.split(" — ")[-1])
                        st.session_state["map_sel_id"] = hid
                        st.session_state["prev_active_drawing_id"] = hid
                        navigate_to("Priority Map")

            st.download_button(
                f"Download {sel_dist} District Dossier (CSV)",
                data=df_dist.to_csv(index=False).encode("utf-8"),
                file_name=f"jaldrishti_{sel_dist.lower().replace(' ', '_')}_dossier.csv",
                mime="text/csv",
                key="dist_dl",
            )

    # =========================================================================
    # WORKSPACE 4 — COMPARE CATCHMENTS (Dedicated Side-by-Side Proof Matrix)
    # =========================================================================
    elif cur == "Compare":
        st.markdown(
            '<h1 class="jd-page-title">Compare Catchments Side-by-Side</h1>'
            '<p class="jd-page-sub">Benchmark 2 to 4 catchments across 4-pillar scores, scenario stability, soil permeability, and separate CGWB/GSDA telemetry.</p>',
            unsafe_allow_html=True,
        )

        all_opts = [f"Rank #{int(r['rank_median_planning'])} · {r['display_area_name']} ({r['district']}) — {int(r['HYBAS_ID'])}" for _, r in df.sort_values("rank_median_planning").iterrows()]
        id_to_lbl = {int(o.split(" — ")[-1]): o for o in all_opts}

        preset_ids = st.session_state.get("cmp_preset_ids", [])
        default_cmp = [id_to_lbl[h] for h in preset_ids if h in id_to_lbl]
        for fallback_hid in [4081044860, 4081084990, 4081059070]:
            if len(default_cmp) < 3 and fallback_hid in id_to_lbl and id_to_lbl[fallback_hid] not in default_cmp:
                default_cmp.append(id_to_lbl[fallback_hid])

        selected_lbls = st.multiselect(
            "Select 2 to 4 Catchments to Compare:",
            options=all_opts,
            default=default_cmp,
            max_selections=4,
            key="cmp_multi",
        )

        if len(selected_lbls) < 2:
            st.info("Select at least 2 catchments above to compare their mathematical scores and field suitability.")
        else:
            sel_ids = [int(s.split(" — ")[-1]) for s in selected_lbls]
            comp_df = df[df["HYBAS_ID"].isin(sel_ids)].copy().sort_values("rank_median_planning")

            # Verdict Card
            top_row = comp_df.iloc[0]
            st.markdown(
                f'<div class="jd-proof-box" style="border-left-color:#1E8449;background:#F0FDF4;">'
                f'<strong>Highest Priority in Selection:</strong> {top_row["display_area_name"]} ({top_row["district"]}) '
                f'at <strong>Rank #{int(top_row["rank_median_planning"])} / 518</strong> '
                f'(AHP Score: {top_row["score_S2_AHP_Expert"]:.2f} / 100) &mdash; {top_row.get("consensus_rule_verdict", "")}'
                f'</div>',
                unsafe_allow_html=True,
            )

            # Visual Charts Row (FIXED 0-100 SCALE!)
            ch1, ch2 = st.columns(2)
            with ch1:
                with st.container(border=True):
                    fig_p = go.Figure()
                    pillar_labels = [PILLAR_SPEC[k]["label"] for k in PILLAR_SPEC]
                    for _, r in comp_df.iterrows():
                        vals = [float(r.get(f"pillar_score_{k.lower()}", 0.0)) for k in PILLAR_SPEC]
                        fig_p.add_trace(go.Bar(name=r["display_area_name"], x=pillar_labels, y=vals, text=[f"{v:.1f}" for v in vals], textposition="outside", cliponaxis=False))
                    chart_theme(fig_p, "4-Pillar Sub-Scores Comparison (0-100 Scale)", height=310)
                    fig_p.update_layout(barmode="group", yaxis_range=[0, 108], yaxis_title="Pillar Stress Score (0-100)")
                    st.plotly_chart(fig_p, use_container_width=True, theme=None)

            with ch2:
                with st.container(border=True):
                    fig_s = go.Figure()
                    scen_cols = [
                        ("S1 Equal", "score_S1_Equal_Pillars"),
                        ("S2 AHP", "score_S2_AHP_Expert"),
                        ("S4 MAR", "score_S4_Managed_Aquifer_Recharge"),
                        ("S5 SWH", "score_S5_Surface_Water_Harvesting"),
                        ("S7 Winsor", "score_S7_Winsorized_AHP"),
                    ]
                    for _, r in comp_df.iterrows():
                        vals = [float(r.get(c, 0.0)) for _, c in scen_cols]
                        fig_s.add_trace(go.Bar(name=r["display_area_name"], x=[x[0] for x in scen_cols], y=vals, text=[f"{v:.1f}" for v in vals], textposition="outside", cliponaxis=False))
                    chart_theme(fig_s, "MCDA Scenario Scores Comparison (0-100 Scale)", height=310)
                    fig_s.update_layout(barmode="group", yaxis_range=[0, 108], yaxis_title="Scenario Score (0-100)")
                    st.plotly_chart(fig_s, use_container_width=True, theme=None)

            def _cmp_cgwb(r):
                w = int(r.get("cgwb_monitoring_well_count", 0)) if pd.notna(r.get("cgwb_monitoring_well_count")) else 0
                v = r.get("cgwb_trend_median_m_yr")
                if prov_status.get("v3_gw_available"):
                    return f"{plain_trend(v)} ({w} wells)" if pd.notna(v) else f"Inconclusive (<5yr trend; {w} wells)"
                return f"{plain_trend(r['gw_depth_trend_median_m_yr'])} (Phase 7 fallback)"

            def _cmp_gsda(r):
                w = int(r.get("gsda_monitoring_well_count", 0)) if pd.notna(r.get("gsda_monitoring_well_count")) else 0
                v = r.get("gsda_trend_median_m_yr")
                if prov_status.get("v3_gw_available"):
                    return f"{plain_trend(v)} ({w} wells)" if pd.notna(v) else f"Inconclusive (<5yr trend; {w} wells)"
                return "Unavailable (v3 absent)"

            def _cmp_ci(lo, hi):
                return f"[{float(lo):+.3f}, {float(hi):+.3f}] m/yr" if (pd.notna(lo) and pd.notna(hi)) else "Inconclusive (<5 yrs)"

            # Clean Non-Clipped Comparison Table
            with st.container(border=True):
                st.markdown('<div class="jd-card-title">Comparative Proof &amp; Physical Indicator Matrix</div>', unsafe_allow_html=True)
                metrics_rows = [
                    ("Catchment ID", lambda r: str(int(r["HYBAS_ID"]))),
                    ("District", lambda r: str(r["district"])),
                    ("Drainage Area (km2)", lambda r: f"{r['sub_area_km2']:.1f}"),
                    ("Median Planning Rank", lambda r: f"#{int(r['rank_median_planning'])} / 518"),
                    ("AHP Score (0-100)", lambda r: f"{r['score_S2_AHP_Expert']:.2f}"),
                    ("Priority Urgency", lambda r: str(r["urgency"])),
                    ("Evidence Confidence", lambda r: str(r["confidence_tier"])),
                    ("Scenario Stability", lambda r: f"{r['scenario_stability']} (IQR {r.get('rank_iqr_planning', 0):.0f})"),
                    ("Recommended Action", lambda r: str(r.get("field_action_category", ""))),
                    ("MAR Screening", lambda r: f"{r['mar_short']} (Conflict Flagged)" if bool(r.get("mar_conflict_flag", False)) else str(r["mar_short"])),
                    ("SWH Screening", lambda r: str(r["swh_short"])),
                    ("Dual-Agency GW Status (v3)", lambda r: CONFLICT_DISPLAY_MAP.get(str(r.get("conflict_class", "")), (str(r.get("conflict_class", "N/A")), "#94A3B8"))[0]),
                    ("CGWB Trend (2015-2023)", _cmp_cgwb),
                    ("CGWB Basin Sen 95% CI", lambda r: _cmp_ci(r.get("cgwb_sen_ci_low_m_yr"), r.get("cgwb_sen_ci_high_m_yr"))),
                    ("GSDA Trend (2015-2024)", _cmp_gsda),
                    ("GSDA Basin Sen 95% CI", lambda r: _cmp_ci(r.get("gsda_sen_ci_low_m_yr"), r.get("gsda_sen_ci_high_m_yr"))),
                    ("Well Reliability", lambda r: str(r.get("gw_reliability_label", ""))),
                    ("Village Coverage (%)", lambda r: f"{r['village_coverage_pct']:.1f}%"),
                    ("Topsoil Clay (%)", lambda r: f"{r['village_clay_0_5cm_g_kg']/10:.1f}%"),
                    ("Soil Permeability Index (ratio)", lambda r: f"{r['village_infiltration_proxy']:.2f}"),
                    ("Annual Rainfall (mm)", lambda r: f"{r['village_rainfall_baseline_mean_mm']:.0f}"),
                    ("Cropland Share (%)", lambda r: f"{r['village_cropland_pct']:.1f}%"),
                    ("Top Driver #1", lambda r: str(r.get("top_driver_1", ""))),
                ]
                table_data = []
                for m_name, fn in metrics_rows:
                    row_dict = {"Indicator": m_name}
                    for _, r in comp_df.iterrows():
                        col_lbl = f"{r['display_area_name']} (#{int(r['rank_median_planning'])})"
                        row_dict[col_lbl] = fn(r)
                    table_data.append(row_dict)
                st.dataframe(pd.DataFrame(table_data), use_container_width=True, hide_index=True, height=620)

                cj1, cj2 = st.columns([4, 1])
                with cj1:
                    cmp_back = st.selectbox(
                        "Inspect full proof & DPR dossiers for a compared catchment on Priority Map:",
                        [id_to_lbl[h] for h in sel_ids if h in id_to_lbl],
                        key="cmp_jump_sel",
                    )
                with cj2:
                    st.markdown('<div style="height:26px;"></div>', unsafe_allow_html=True)
                    if st.button("Open on Map", type="primary", use_container_width=True, key="cmp_jump_btn"):
                        hid = int(cmp_back.split(" — ")[-1])
                        st.session_state["map_sel_id"] = hid
                        st.session_state["prev_active_drawing_id"] = hid
                        navigate_to("Priority Map")

    # =========================================================================
    # WORKSPACE 5 — ALL RESULTS & FIELD DOSSIERS
    # =========================================================================
    elif cur == "All Results & Dossiers":
        st.markdown(
            '<h1 class="jd-page-title">Master Decision Catalog &amp; DPR Field Dossiers</h1>'
            '<p class="jd-page-sub">Searchable catalog of all 518 catchments with exact MCDA scores, '
            'MAR/SWH screening verdicts, and downloadable pre-construction field dossiers.</p>',
            unsafe_allow_html=True,
        )

        if "res_preset" not in st.session_state:
            st.session_state["res_preset"] = "filtered"

        pq = st.columns(6)
        presets = [
            ("filtered", f"Sidebar Slice ({len(df_f)})"),
            ("all", f"All Basins ({n_total})"),
            ("urgent", f"URGENT ({n_urgent})"),
            ("recharge", f"MAR Cat A ({n_recharge})"),
            ("harvest", f"SWH Cat A ({n_harvest})"),
            ("low_conf", f"Data Gaps ({int((df['confidence_tier']=='Low').sum())})"),
        ]
        for col, (pk, plbl) in zip(pq, presets):
            with col:
                if st.button(
                    plbl, use_container_width=True,
                    type="primary" if st.session_state["res_preset"] == pk else "secondary",
                    key=f"res_pr_{pk}",
                ):
                    st.session_state["res_preset"] = pk
                    st.rerun()

        active_p = st.session_state["res_preset"]
        if active_p == "all":
            df_res = df.copy()
        elif active_p == "urgent":
            df_res = df[df["urgency"] == "URGENT"].copy()
        elif active_p == "recharge":
            df_res = df[df["needs_recharge"]].copy()
        elif active_p == "harvest":
            df_res = df[df["needs_harvesting"]].copy()
        elif active_p == "low_conf":
            df_res = df[df["confidence_tier"] == "Low"].copy()
        else:
            df_res = df_f.copy()

        sc1, sc2 = st.columns([3, 1])
        with sc1:
            q = st.text_input(
                "Search by Area Name, District, Taluka, or HYBAS_ID:",
                placeholder="e.g. Nashik, Igatpuri, Solapur, 4081044860...",
                key="res_search",
            )
            if q.strip():
                ql = q.strip().lower()
                mask = (
                    df_res["HYBAS_ID"].astype(str).str.contains(ql)
                    | df_res["display_area_name"].str.lower().str.contains(ql, na=False)
                    | df_res["district"].str.lower().str.contains(ql, na=False)
                    | df_res["taluka"].str.lower().str.contains(ql, na=False)
                )
                df_res = df_res[mask]
        with sc2:
            st.markdown('<div style="height:26px;"></div>', unsafe_allow_html=True)
            st.download_button(
                "Download Filtered CSV",
                data=df_res.to_csv(index=False).encode("utf-8"),
                file_name="jaldrishti_filtered_results.csv",
                mime="text/csv",
                use_container_width=True,
                key="res_dl",
            )

        rk = st.columns(4)
        rk[0].metric("Displayed Basins", f"{len(df_res)} of {n_total}")
        rk[1].metric("URGENT Basins", int((df_res["urgency"] == "URGENT").sum()))
        rk[2].metric("High Evidence", int((df_res["confidence_tier"] == "High").sum()))
        rk[3].metric("Depleting GW (beta > 0)", int((df_res["gw_depth_trend_median_m_yr"] > 0).sum()))

        if df_res.empty:
            st.warning("No catchments match your active search/filter.")
        else:
            df_sorted = df_res.sort_values("rank_median_planning").copy()
            tbl = pd.DataFrame({
                "Rank": df_sorted["rank_median_planning"].round(0).astype(int),
                "Watershed": df_sorted["display_area_name"],
                "District": df_sorted["district"],
                "Catchment ID": df_sorted["HYBAS_ID"].astype(int),
                "AHP Score": df_sorted["score_S2_AHP_Expert"],
                "Priority": df_sorted["urgency"],
                "Confidence": df_sorted["confidence_tier"],
                "MAR": df_sorted["mar_short"],
                "SWH": df_sorted["swh_short"],
                "GW Conflict (v3)": df_sorted["conflict_class"].map(lambda c: CONFLICT_DISPLAY_MAP.get(c, (str(c), "#94A3B8"))[0]),
                "GW Trend (m/yr)": df_sorted["gw_depth_trend_median_m_yr"],
                "Coverage %": df_sorted["village_coverage_pct"],
                "Top Mathematical Drivers": df_sorted["top_drivers_summary"],
            })
            st.dataframe(
                tbl,
                use_container_width=True,
                hide_index=True,
                height=440,
                column_config={
                    "Rank": st.column_config.NumberColumn(format="#%d", width="small"),
                    "Catchment ID": st.column_config.NumberColumn(format="%d", width="small"),
                    "AHP Score": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f"),
                    "GW Conflict (v3)": st.column_config.TextColumn(width="medium"),
                    "Coverage %": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.0f%%"),
                    "GW Trend (m/yr)": st.column_config.NumberColumn(format="%+.3f"),
                    "Top Mathematical Drivers": st.column_config.TextColumn(width="large"),
                },
            )

            rj1, rj2 = st.columns([4, 1])
            with rj1:
                res_opts = [
                    f"Rank #{int(r['rank_median_planning'])} · {r['display_area_name']} ({r['district']}) — {int(r['HYBAS_ID'])}"
                    for _, r in df_sorted.head(50).iterrows()
                ]
                res_picked = st.selectbox(
                    "Open a basin from search results in Proof Inspector & DPR Exports:",
                    res_opts,
                    key="res_jump_sel",
                )
            with rj2:
                st.markdown('<div style="height:26px;"></div>', unsafe_allow_html=True)
                if st.button("Open on Map", type="primary", use_container_width=True, key="res_jump_btn"):
                    hid = int(res_picked.split(" — ")[-1])
                    st.session_state["map_sel_id"] = hid
                    st.session_state["prev_active_drawing_id"] = hid
                    navigate_to("Priority Map")

            with st.expander("Advanced 6-Scenario Ranks & 4-Pillar Scores Table", expanded=False):
                adv = df_sorted[[
                    "display_area_name", "HYBAS_ID",
                    "pillar_score_climate_stress", "pillar_score_agricultural_demand",
                    "pillar_score_topographic_runoff", "pillar_score_soil_infiltration_storage",
                    "rank_S1_Equal_Pillars", "rank_S2_AHP_Expert", "rank_S3_Shannon_Entropy",
                    "rank_S4_Managed_Aquifer_Recharge", "rank_S5_Surface_Water_Harvesting",
                    "rank_S7_Winsorized_AHP", "rank_iqr_planning"
                ]].copy()
                adv.columns = [
                    "Watershed", "Catchment ID",
                    "Climate (0-100)", "Ag Demand (0-100)", "Runoff (0-100)", "Soil (0-100)",
                    "S1 Rank", "S2 Rank", "S3 Rank", "S4 Rank", "S5 Rank", "S7 Rank", "Rank IQR"
                ]
                st.dataframe(adv, use_container_width=True, hide_index=True, height=340)

        with st.container(border=True):
            st.markdown('<div class="jd-card-title">Preliminary DPR Field Screening Dossiers (87 Candidate Sheets)</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div style="font-size:12.5px;color:#475569;margin-bottom:.6rem;">'
                f'Standardized screening dossiers compiled for <strong>{n_recharge} MAR Category A</strong> and '
                f'<strong>{n_harvest} SWH Category A</strong> catchments. Zero fabricated budgets or coordinates.'
                f'</div>',
                unsafe_allow_html=True,
            )
            fd1, fd2 = st.columns(2)
            with fd1:
                idx_p = REPORTS_DIR / "dpr_screening_master_index.csv"
                if idx_p.exists():
                    st.download_button(
                        "Download Candidate Screening Master Index (CSV)",
                        idx_p.read_text(encoding="utf-8"),
                        file_name="dpr_screening_master_index.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="fd1_dl",
                    )
            with fd2:
                tmpl_p = REPORTS_DIR / "DPR_SCREENING_TEMPLATE.md"
                if tmpl_p.exists():
                    st.download_button(
                        "Download Field Hydrogeological Survey Template",
                        tmpl_p.read_text(encoding="utf-8"),
                        file_name="DPR_SCREENING_TEMPLATE.md",
                        mime="text/markdown",
                        use_container_width=True,
                        key="fd2_dl",
                    )

        with st.expander("Data Provenance Registry & Protected Baseline SHA-256 Locks", expanded=False):
            if prov_status.get("registry_available") and prov_status.get("baseline_results"):
                lock_df = pd.DataFrame([
                    {
                        "Asset ID": r["id"],
                        "Protected File": r["path"],
                        "Status": r["status"],
                        "SHA-256 Digest": r.get("actual_sha256", "MISSING"),
                    }
                    for r in prov_status["baseline_results"]
                ])
                st.dataframe(lock_df, use_container_width=True, hide_index=True)
            else:
                st.info("Provenance registry file not present; baseline SHA-256 lock table unavailable.")

    # Bottom Compact Statutory Footer
    st.markdown(
        '<div class="jd-notice">'
        '<strong>STATUTORY PLANNING NOTICE:</strong> All rankings, MCDA scores, and MAR/SWH categories are macro-scale '
        'preliminary screening indicators only. Site-specific VES surveys, infiltration testing, and local structure audits '
        '(<code>INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS</code> · <code>ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE</code>) '
        'are mandatory prior to civil sanction.'
        '</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
