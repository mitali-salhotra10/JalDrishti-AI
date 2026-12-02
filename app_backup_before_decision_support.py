"""
JalDrishti — Water Conservation Command Dashboard
Maharashtra Pilot · Phase 1

Built for District Collectors and State Water Department Commanders.
Plain language. Zero jargon. Clear priorities. Actionable decisions.
"""

import os
import io
import urllib.parse
from pathlib import Path

import geopandas as gpd
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import folium
from streamlit_folium import st_folium

# ---------------------------------------------------------------------------
# App Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="JalDrishti — Maharashtra Water Conservation",
    page_icon="https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Drop.svg/32px-Drop.svg.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR  = Path(__file__).resolve().parent
DATA_DIR  = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports" / "dpr_screening_sheets"

# ---------------------------------------------------------------------------
# Urgency / Status System
# ---------------------------------------------------------------------------
URGENCY = {
    "URGENT":    {"color": "#C0392B", "light": "#FDECEA", "border": "#E74C3C", "dot": "#C0392B"},
    "CRITICAL":  {"color": "#D35400", "light": "#FEF0E7", "border": "#E67E22", "dot": "#D35400"},
    "MODERATE":  {"color": "#7D6608", "light": "#FEFDE7", "border": "#D4AC0D", "dot": "#D4AC0D"},
    "MONITORED": {"color": "#1E8449", "light": "#EAFAF1", "border": "#27AE60", "dot": "#27AE60"},
}

MAP_TIER_TO_URGENCY = {
    "Consensus Tier 1": "URGENT",
    "Consensus Tier 2": "CRITICAL",
    "Consensus Tier 3": "MODERATE",
}

MAP_URGENCY_COLOR = {
    "URGENT":   "#C0392B",
    "CRITICAL": "#D35400",
    "MODERATE": "#9AA5B1",
}

GW_COLORS = {
    "fast_drop": "#C0392B",
    "slow_drop": "#E07A2F",
    "stable":    "#9AA5B1",
    "rising":    "#27AE60",
    "no_data":   "#DCE3EC",
}

def tier_to_urgency(tier_str: str) -> str:
    for k, v in MAP_TIER_TO_URGENCY.items():
        if k in str(tier_str):
            return v
    return "MODERATE"


# ---------------------------------------------------------------------------
# Data Loading — cached
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_all_data():
    df_eval  = pd.read_csv(DATA_DIR / "jaldrishti_phase7_evidence_assessment.csv")
    df_audit = pd.read_csv(DATA_DIR / "jaldrishti_consensus_priority_audit.csv")
    df_infra = pd.read_csv(DATA_DIR / "jaldrishti_infrastructure_by_catchment.csv")
    df_v2    = pd.read_csv(DATA_DIR / "jaldrishti_watersheds_with_village_indicators_v2.csv")
    names_csv = DATA_DIR / "jaldrishti_catchment_geographic_names.csv"

    df = df_eval.merge(
        df_audit[[
            "HYBAS_ID", "village_coverage_pct", "village_coverage_flag",
            "village_sand_0_5cm_g_kg", "village_clay_0_5cm_g_kg",
            "village_soc_0_5cm_dg_kg", "village_infiltration_proxy"
        ]], on="HYBAS_ID", how="left"
    )
    df = df.merge(
        df_v2[[
            "HYBAS_ID", "village_count_intersecting", "village_silt_0_5cm_g_kg",
            "village_rainfall_baseline_mean_mm", "village_drought_years_count",
            "village_drought_frequency_pct", "village_slope_mean_deg",
            "village_elevation_mean_m", "village_cropland_pct"
        ]], on="HYBAS_ID", how="left"
    )
    df = df.merge(
        df_infra[["HYBAS_ID", "inventory_status", "inventory_data_policy", "inventory_confidence"]],
        on="HYBAS_ID", how="left"
    )
    if names_csv.exists():
        df_names = pd.read_csv(names_csv)
        df = df.merge(
            df_names[["HYBAS_ID", "district", "taluka", "display_area_name"]],
            on="HYBAS_ID", how="left"
        )
    else:
        df["district"] = "Maharashtra"
        df["taluka"]   = "Unclassified"
        df["display_area_name"] = "Area " + df["HYBAS_ID"].astype(str)

    df["urgency"]         = df["consensus_priority_tier_revised"].apply(tier_to_urgency)
    df["district"]        = df["district"].fillna("Maharashtra")
    df["needs_recharge"]  = df["provisional_action_category_MAR"].str.contains("Category A", na=False)
    df["needs_harvesting"]= df["provisional_action_category_SWH"].str.contains("Category A", na=False)

    # Spatial
    gdf = gpd.read_file(DATA_DIR / "jaldrishti_scored_watersheds.shp")
    gdf["HYBAS_ID"]  = gdf["HYBAS_ID"].astype(int)
    gdf_merged = gdf[["HYBAS_ID", "geometry"]].merge(df, on="HYBAS_ID", how="inner")

    return df, gdf_merged


# ---------------------------------------------------------------------------
# Plain-language label helpers
# ---------------------------------------------------------------------------
def plain_mar(val: str) -> str:
    if "Category A" in str(val): return "Recommended — build recharge wells"
    if "Category C" in str(val): return "Needs field verification"
    return "Insufficient data"

def plain_swh(val: str) -> str:
    if "Category A" in str(val): return "Recommended — build check dams"
    if "Category C" in str(val): return "Needs field verification"
    return "Insufficient data"

def plain_trend(val) -> str:
    if pd.isna(val):   return "No monitoring data"
    if val > 0.05:     return f"Dropping fast (+{val:.3f} m/yr)"
    if val > 0.00:     return f"Dropping slowly (+{val:.3f} m/yr)"
    if val >= -0.05:   return f"Stable ({val:.3f} m/yr)"
    return f"Rising ({abs(val):.3f} m/yr)"

def plain_wells(n: int) -> str:
    n = int(n)
    if n >= 5: return f"{n} stations — well monitored"
    if n >= 1: return f"{n} station(s) — limited data"
    return "No monitoring stations"


# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
def inject_css():
    st.markdown("""
<style>
html, body, [class*="css"], .stApp {
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    color: #1A2332 !important;
    background-color: #F2F5F9 !important;
}
.block-container {
    padding-top: 0 !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 100% !important;
}
header[data-testid="stHeader"] {
    display: none !important;
}
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] span,
[data-testid="stMarkdownContainer"] div {
    color: inherit;
}

[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid #DCE3EC !important;
    padding-top: 0 !important;
}
[data-testid="stSidebar"] .block-container {
    padding: 0 !important;
}
[data-testid="stSidebar"] > div:first-child {
    padding: 1.25rem 1rem 1rem 1rem;
}

.stButton > button {
    border-radius: 5px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    height: 38px !important;
    cursor: pointer !important;
    transition: background .15s, border-color .15s !important;
    letter-spacing: .01em !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {
    background: #1457A8 !important;
    border: 1.5px solid #0F4080 !important;
    color: #FFFFFF !important;
    box-shadow: 0 1px 3px rgba(20,87,168,.25) !important;
}
.stButton > button[kind="primary"] p,
.stButton > button[data-testid="baseButton-primary"] p {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}
.stButton > button[kind="primary"]:hover {
    background: #0F4080 !important;
}
.stButton > button[kind="secondary"],
.stButton > button[data-testid="baseButton-secondary"] {
    background: #FFFFFF !important;
    border: 1.5px solid #C8D3DE !important;
    color: #1A2332 !important;
}
.stButton > button[kind="secondary"] p {
    color: #1A2332 !important;
}
.stButton > button[kind="secondary"]:hover {
    background: #EEF4FA !important;
    border-color: #1457A8 !important;
}

.jd-page-title {
    font-size: 22px;
    font-weight: 800;
    color: #0D1F36;
    margin: 0 0 2px 0;
    letter-spacing: -.025em;
    line-height: 1.25;
}
.jd-page-sub {
    font-size: 13px;
    color: #5E7490;
    margin: 0 0 1.25rem 0;
    line-height: 1.5;
}
.jd-divider {
    border: none;
    border-top: 1px solid #DCE3EC;
    margin: 0 0 1.25rem 0;
}

.jd-tile {
    background: #FFFFFF;
    border-radius: 8px;
    padding: 1.1rem 1.1rem 1rem 1.25rem;
    border-left: 4px solid;
    box-shadow: 0 1px 4px rgba(26,35,50,.05);
    min-height: 108px;
}
.jd-tile-label {
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: .07em;
    text-transform: uppercase;
}
.jd-tile-num {
    font-size: 42px;
    font-weight: 900;
    line-height: 1;
    letter-spacing: -.03em;
    margin-top: 4px;
}
.jd-tile-desc {
    font-size: 11.5px;
    color: #5E7490;
    margin-top: 6px;
    line-height: 1.4;
}
.jd-tile-tag {
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: .06em;
    text-transform: uppercase;
    padding: 2px 7px;
    border-radius: 20px;
    background: rgba(0,0,0,.05);
}

.jd-card {
    background: #FFFFFF;
    border: 1px solid #DCE3EC;
    border-radius: 8px;
    padding: 1rem 1.1rem;
    box-shadow: 0 1px 3px rgba(26,35,50,.03);
    margin-bottom: .85rem;
}
.jd-card-title {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .06em;
    color: #5E7490;
    border-bottom: 1px solid #F0F4F8;
    padding-bottom: .4rem;
    margin-bottom: .75rem;
}

.jd-finding {
    border-radius: 6px;
    padding: .8rem .95rem;
    font-size: 12.5px;
    line-height: 1.6;
    color: #1A2332;
}
.jd-finding strong { display: block; font-size: 13px; margin-bottom: 3px; }

.jd-dlist {
    display: table;
    width: 100%;
    border-collapse: collapse;
}
.jd-drow {
    display: table-row;
    font-size: 13px;
}
.jd-drow > span {
    display: table-cell;
    padding: .38rem .5rem;
    border-bottom: 1px solid #F0F4F8;
    vertical-align: middle;
}
.jd-drow:last-child > span { border-bottom: none; }
.jd-drow .rk { color: #8A9BB0; font-weight: 700; width: 24px; }
.jd-drow .nm { font-weight: 600; }
.jd-drow .ct { font-weight: 700; text-align: right; }
.jd-drow:hover { background: #F7FAFE; }

.jd-detail-block { margin-bottom: .85rem; }
.jd-detail-label {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: .07em;
    text-transform: uppercase;
    color: #8A9BB0;
    margin-bottom: 2px;
}
.jd-detail-val { font-size: 14px; font-weight: 700; color: #0D1F36; }
.jd-detail-hint { font-size: 11.5px; color: #5E7490; margin-top: 2px; line-height: 1.4; }

.jd-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: .05em;
    text-transform: uppercase;
    border-width: 1.5px;
    border-style: solid;
}

.jd-dot {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    margin-right: 5px;
    vertical-align: middle;
}

.jd-legend {
    background: #FFFFFF;
    border: 1px solid #DCE3EC;
    border-radius: 6px;
    padding: .6rem .9rem;
    margin-top: .6rem;
    font-size: 11.5px;
    color: #1A2332;
}
.jd-legend-title {
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .07em;
    color: #8A9BB0;
    margin-bottom: .4rem;
}
.jd-legend-items { display: flex; flex-wrap: wrap; gap: .4rem 1.2rem; }
.jd-legend-item { display: inline-flex; align-items: center; gap: 5px; }
.jd-legend-swatch {
    width: 13px; height: 13px;
    border-radius: 3px;
    border: 1px solid rgba(0,0,0,.1);
    flex-shrink: 0;
}

.jd-notice {
    background: #FFFCF0;
    border-left: 3px solid #C8A82D;
    border: 1px solid #EDD87E;
    border-left-width: 3px;
    border-left-color: #C8A82D;
    border-radius: 5px;
    padding: .55rem .9rem;
    font-size: 11.5px;
    color: #5E7490;
    line-height: 1.55;
    margin-top: .85rem;
}

.jd-kicker {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: .08em;
    text-transform: uppercase;
    color: #8A9BB0;
    margin: .9rem 0 .3rem 0;
}

.jd-phase-box {
    border: 1px solid #DCE3EC;
    border-radius: 7px;
    padding: .7rem .9rem;
    font-size: 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: .5rem;
}
.jd-phase-active {
    background: #E8F2FC;
    color: #1457A8;
    border-color: #B3D1EE;
    font-weight: 700;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 11px;
}
.jd-phase-soon {
    background: #F4F7FA;
    color: #8A9BB0;
    border-color: #DCE3EC;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 11px;
}

[data-testid="stDataFrame"] {
    border-radius: 7px !important;
    border: 1px solid #DCE3EC !important;
    overflow: hidden;
}

.jd-sidebar-brand {
    border-bottom: 1px solid #F0F4F8;
    padding-bottom: .9rem;
    margin-bottom: .9rem;
}
.jd-sidebar-name {
    font-size: 15px;
    font-weight: 900;
    color: #1457A8;
    letter-spacing: -.025em;
}
.jd-sidebar-tag {
    font-size: 10.5px;
    color: #8A9BB0;
    margin-top: 2px;
}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Chart theme helper
# ---------------------------------------------------------------------------
def chart_theme(fig, title: str = "", height: int = 300):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family='"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif',
            size=11,
            color="#1A2332"
        ),
        title=dict(
            text=title,
            font=dict(size=12, color="#0D1F36", weight="bold"),
            x=0.0, xanchor="left", pad=dict(l=0)
        ) if title else None,
        margin=dict(l=10, r=10, t=38 if title else 10, b=10),
        height=height,
        legend=dict(
            font=dict(color="#1A2332", size=11),
            orientation="h",
            yanchor="bottom", y=-0.28,
            xanchor="center", x=0.5
        ),
        xaxis=dict(
            color="#1A2332", showgrid=True,
            gridcolor="#F0F4F8", zeroline=False,
            tickfont=dict(color="#5E7490")
        ),
        yaxis=dict(
            color="#1A2332", showgrid=True,
            gridcolor="#F0F4F8", zeroline=False,
            tickfont=dict(color="#5E7490")
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# Urgency badge HTML
# ---------------------------------------------------------------------------
def urgency_badge(level: str) -> str:
    u = URGENCY.get(level, URGENCY["MODERATE"])
    return (
        f'<span class="jd-badge" '
        f'style="color:{u["color"]};background:{u["light"]};border-color:{u["border"]};">'
        f'<span class="jd-dot" style="background:{u["dot"]};"></span>'
        f'{level}</span>'
    )


# ===========================================================================
# MAIN APPLICATION
# ===========================================================================
def main():
    inject_css()

    # Load data
    with st.spinner("Loading Maharashtra water data..."):
        try:
            df, gdf = load_all_data()
        except Exception as exc:
            st.error(f"Data loading error: {exc}")
            st.stop()

    n_total     = len(df)
    n_urgent    = int((df["urgency"] == "URGENT").sum())
    n_critical  = int((df["urgency"] == "CRITICAL").sum())
    n_moderate  = int((df["urgency"] == "MODERATE").sum())
    n_monitored = int((df["total_monitoring_well_count"] > 0).sum())
    n_recharge  = int(df["needs_recharge"].sum())
    n_harvest   = int(df["needs_harvesting"].sum())
    districts   = sorted([d for d in df["district"].dropna().unique()
                          if d != "Transboundary Area"])
    name_map    = df.set_index("HYBAS_ID")["display_area_name"].to_dict()

    dist_urgent = (
        df[df["urgency"] == "URGENT"]
        .groupby("district")["HYBAS_ID"].count()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={"HYBAS_ID": "count"})
    )

    # -------------------------------------------------------------------------
    # Navigation state
    # -------------------------------------------------------------------------
    NAV = ["Overview", "Priority Map", "District View", "All Results"]
    if "nav" not in st.session_state:
        st.session_state["nav"] = "Overview"

    raw_q = st.query_params.get("page", "")
    if raw_q:
        qv = urllib.parse.unquote_plus(raw_q).strip()
        if qv in NAV:
            st.session_state["nav"] = qv

    # Renamed from 'go' to 'navigate_to' to avoid shadowing plotly.graph_objects as go!
    def navigate_to(page: str):
        st.session_state["nav"] = page
        st.query_params["page"] = page
        st.rerun()

    cur = st.session_state["nav"]

    # -------------------------------------------------------------------------
    # SIDEBAR — filters only
    # -------------------------------------------------------------------------
    with st.sidebar:
        st.markdown("""
<div class="jd-sidebar-brand">
  <div class="jd-sidebar-name">JalDrishti</div>
  <div class="jd-sidebar-tag">Maharashtra Water Conservation &middot; Phase 1</div>
</div>
""", unsafe_allow_html=True)

        st.markdown('<div class="jd-kicker">Filters</div>', unsafe_allow_html=True)

        urgency_sel = st.selectbox(
            "Priority level",
            ["All areas", "URGENT only", "CRITICAL only", "MODERATE only"],
            key="sb_urgency"
        )
        district_sel = st.selectbox(
            "District",
            ["All districts"] + districts,
            key="sb_district"
        )
        action_sel = st.selectbox(
            "Recommended action",
            ["All actions", "Needs groundwater recharge wells", "Needs surface water check dams"],
            key="sb_action"
        )

        df_f = df.copy()
        if "URGENT" in urgency_sel:    df_f = df_f[df_f["urgency"] == "URGENT"]
        elif "CRITICAL" in urgency_sel: df_f = df_f[df_f["urgency"] == "CRITICAL"]
        elif "MODERATE" in urgency_sel: df_f = df_f[df_f["urgency"] == "MODERATE"]
        if district_sel != "All districts":
            df_f = df_f[df_f["district"] == district_sel]
        if "recharge" in action_sel:
            df_f = df_f[df_f["needs_recharge"]]
        elif "check dams" in action_sel:
            df_f = df_f[df_f["needs_harvesting"]]

        st.markdown(
            f'<div style="margin-top:.7rem;padding:.45rem .6rem;'
            f'background:#F4F7FA;border:1px solid #DCE3EC;border-radius:5px;'
            f'font-size:12px;color:#5E7490;text-align:center;">'
            f'Showing <strong style="color:#0D1F36;">{len(df_f)}</strong> '
            f'of <strong>518</strong> areas</div>',
            unsafe_allow_html=True
        )

        st.markdown('<div class="jd-kicker" style="margin-top:1rem;">Actions</div>', unsafe_allow_html=True)
        if st.button("Reset all filters", use_container_width=True):
            for k in ["sb_urgency", "sb_district", "sb_action"]:
                if k in st.session_state:
                    del st.session_state[k]
            navigate_to("Overview")

        st.markdown('<div class="jd-kicker" style="margin-top:1rem;">Glossary</div>', unsafe_allow_html=True)
        with st.expander("What do these terms mean?", expanded=False):
            st.markdown("""
<div style="font-size:11.5px;line-height:1.65;color:#334155;">
<b>URGENT</b> — Needs immediate intervention. Water stress confirmed across all planning models.<br><br>
<b>CRITICAL</b> — Needs attention soon. High stress under key conditions.<br><br>
<b>MODERATE</b> — Monitor and plan. Lower relative stress.<br><br>
<b>Groundwater recharge</b> — Building wells/shafts to push rainwater underground into aquifers.<br><br>
<b>Surface water check dams</b> — Building check dams / nala bunds to store surface runoff.<br><br>
<b>Watershed / water area</b> — A natural zone where all rainwater drains toward one common point.
</div>
""", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # TOP NAVIGATION BAR (4 tabs)
    # -------------------------------------------------------------------------
    nc = st.columns(4)
    for col, name in zip(nc, NAV):
        with col:
            is_active = cur == name
            if st.button(
                name,
                use_container_width=True,
                type="primary" if is_active else "secondary",
                key=f"nav_{name}"
            ):
                navigate_to(name)
    st.markdown('<hr class="jd-divider">', unsafe_allow_html=True)

    # =========================================================================
    # PAGE 1 — OVERVIEW
    # =========================================================================
    if cur == "Overview":
        st.markdown(
            '<h1 class="jd-page-title">Maharashtra water conservation — command view</h1>'
            '<p class="jd-page-sub">518 watershed areas analysed across Maharashtra &middot; '
            'Phase 1 of a national rollout</p>',
            unsafe_allow_html=True
        )

        # --- STATUS TILES ---
        tc = st.columns(4)
        tile_data = [
            ("URGENT",    n_urgent,    "Water areas needing<br>immediate intervention"),
            ("CRITICAL",  n_critical,  "Areas needing<br>attention soon"),
            ("MODERATE",  n_moderate,  "Areas to monitor<br>and plan ahead"),
            ("MONITORED", n_monitored, "Areas with active<br>government monitoring"),
        ]
        for col, (level, num, desc) in zip(tc, tile_data):
            u = URGENCY[level]
            tag = "PHASE 1" if level == "MONITORED" else f"of {n_total}"
            col.markdown(
                f'<div class="jd-tile" style="border-left-color:{u["color"]};">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">'
                f'<span class="jd-tile-label" style="color:{u["color"]};margin-bottom:0;">{level}</span>'
                f'<span class="jd-tile-tag" style="color:{u["color"]};">{tag}</span>'
                f'</div>'
                f'<div class="jd-tile-num" style="color:{u["color"]};">{num}</div>'
                f'<div class="jd-tile-desc">{desc}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

        st.markdown('<div style="height:1rem;"></div>', unsafe_allow_html=True)

        # --- NATIONAL CONTEXT + TOP DISTRICTS ---
        left, right = st.columns([5, 5])

        with left:
            st.markdown(f"""
<div class="jd-card">
  <div class="jd-card-title">National rollout — phase status</div>
  <div style="font-size:13px;color:#1A2332;line-height:1.6;margin-bottom:.85rem;">
    JalDrishti maps where India needs water conservation most urgently — using satellite imagery,
    soil data, and 10 years of groundwater records. We start with Maharashtra, then expand state by state.
  </div>
  <div class="jd-phase-box" style="margin-bottom:.5rem;">
    <span style="font-size:13px;color:#0D1F36;font-weight:600;">Maharashtra</span>
    <span class="jd-phase-active">Live — Phase 1</span>
  </div>
  <div class="jd-phase-box" style="margin-bottom:.5rem;">
    <span style="font-size:13px;color:#8A9BB0;">Other states</span>
    <span class="jd-phase-soon">Coming soon</span>
  </div>
  <div style="margin-top:.85rem;font-size:12px;color:#5E7490;line-height:1.5;">
    <strong style="color:#0D1F36;">518 watersheds</strong> mapped across
    <strong style="color:#0D1F36;">35 districts</strong> &middot;
    <strong style="color:#0D1F36;">44,468 villages</strong> covered
  </div>
</div>
""", unsafe_allow_html=True)

        with right:
            top = dist_urgent.head(9)
            rows_html = '<div class="jd-dlist">'
            for i, row in top.iterrows():
                rows_html += (
                    f'<div class="jd-drow">'
                    f'<span class="rk">{i + 1}</span>'
                    f'<span class="nm">{row["district"]}</span>'
                    f'<span class="ct" style="color:#C0392B;">{int(row["count"])} urgent</span>'
                    f'</div>'
                )
            rows_html += '</div>'
            st.markdown(f"""
<div class="jd-card">
  <div class="jd-card-title">Districts with most urgent areas</div>
  {rows_html}
</div>
""", unsafe_allow_html=True)

        # --- ACTION BUTTONS ---
        st.markdown('<div style="height:.5rem;"></div>', unsafe_allow_html=True)
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("View Priority Map", use_container_width=True, type="primary", key="ov_map"):
                navigate_to("Priority Map")
        with b2:
            if st.button("Explore by District", use_container_width=True, type="secondary", key="ov_dist"):
                navigate_to("District View")
        with b3:
            csv_bytes = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Full Results (CSV)",
                data=csv_bytes,
                file_name="jaldrishti_maharashtra_results.csv",
                mime="text/csv",
                use_container_width=True,
                key="ov_dl"
            )

        st.markdown('<div style="height:.85rem;"></div>', unsafe_allow_html=True)

        # --- KEY FINDINGS ---
        with st.container(border=True):
            st.markdown('<div class="jd-card-title">Key findings from Maharashtra analysis</div>', unsafe_allow_html=True)
            fc = st.columns(2)
            findings = [
                ("#FEF9E7","#B7770D","#EAD98A",
                 "76 areas consistently high priority",
                 f"These {n_urgent} areas ranked as top priority in every single planning scenario tested — "
                 "confirming serious water stress regardless of which factors you weigh more."),
                ("#EAF4FB","#1457A8","#B3D1EE",
                 "Two different solutions needed",
                 f"{n_harvest} urgent areas need surface water check dams (clay soils hold water above ground), "
                 f"while only {n_recharge} need underground recharge wells — different terrain needs different solutions."),
                ("#EAFAF1","#1E8449","#A9DBBA",
                 "44,468 villages covered",
                 "Every analysis was anchored to real village boundaries from the 2011 Census, using local "
                 "soil and rainfall data, not just satellite averages."),
                ("#FDECEA","#C0392B","#F5B7B1",
                 f"Data gaps in 59 unmonitored areas",
                 "59 watersheds have zero government monitoring wells. These may also be urgent but cannot "
                 "be confirmed without ground measurement stations being installed first."),
            ]
            for i, (bg, tc2, bc, title, body) in enumerate(findings):
                with fc[i % 2]:
                    st.markdown(
                        f'<div class="jd-finding" style="background:{bg};border:1px solid {bc};'
                        f'border-left:3px solid {tc2};margin-bottom:.6rem;">'
                        f'<strong style="color:{tc2};">{title}</strong>{body}</div>',
                        unsafe_allow_html=True
                    )

        # --- OVERVIEW CHARTS ---
        st.markdown('<div style="height:.25rem;"></div>', unsafe_allow_html=True)
        cc1, cc2 = st.columns(2)
        with cc1:
            pie_df = pd.DataFrame({
                "Status": ["URGENT", "CRITICAL", "MODERATE"],
                "Count":  [n_urgent, n_critical, n_moderate]
            })
            fig_pie = px.pie(
                pie_df, names="Status", values="Count", hole=0.52,
                color="Status",
                color_discrete_map={
                    "URGENT":   "#C0392B",
                    "CRITICAL": "#D35400",
                    "MODERATE": "#C8D3DE"
                }
            )
            chart_theme(fig_pie, "How 518 water areas are classified", height=280)
            st.plotly_chart(fig_pie, use_container_width=True, theme=None)

        with cc2:
            d10 = dist_urgent.head(10)
            fig_bar = px.bar(
                d10, x="district", y="count",
                color_discrete_sequence=["#C0392B"],
                labels={"district": "District", "count": "Urgent areas"}
            )
            chart_theme(fig_bar, "Districts with most urgent water areas", height=280)
            fig_bar.update_layout(xaxis_tickangle=-40, xaxis_title="", yaxis_title="Urgent areas")
            st.plotly_chart(fig_bar, use_container_width=True, theme=None)

        st.markdown("""
<div class="jd-notice">
  <strong>Notice:</strong> All priority classifications are macro-scale preliminary screening outcomes from
  geospatial models and government well data. They do <strong>not</strong> constitute administrative
  approval, engineering designs, or civil construction authorisations. Local site surveys and
  environmental appraisals are legally required before fund sanction.
</div>
""", unsafe_allow_html=True)

        with st.expander("Technical model background", expanded=False):
            st.markdown("""
<div style="font-size:12px;line-height:1.65;color:#334155;">
<p><strong>How priorities are calculated:</strong> Each watershed is scored across 5 pillars —
Groundwater Depletion (GW), Agricultural Vulnerability (AG), Biophysical Runoff/Slope (BP),
Climatic Aridity (CL), and Social Marginality (SO) — under 7 different weighting scenarios
ranging from equal weights to expert-validated AHP (Saaty 1980).</p>
<p><strong>Stability test:</strong> Spearman rank correlation between the Expert AHP model and
Winsorized AHP is &rho; = 0.9984, confirming rankings are stable and not sensitive to outlier noise.</p>
<p><strong>Groundwater data:</strong> 6,026 active CGWB and GSDA observation wells across 459
monitored basins, 2015&ndash;2024. Trend computed using Theil-Sen median slope estimator.</p>
</div>
""", unsafe_allow_html=True)

    # =========================================================================
    # PAGE 2 — PRIORITY MAP
    # =========================================================================
    elif cur == "Priority Map":
        st.markdown(
            '<h1 class="jd-page-title">Priority Map &mdash; Maharashtra</h1>'
            '<p class="jd-page-sub">Move your cursor or click on any area on the map to inspect its priority, '
            'water trend, and recommended actions.</p>',
            unsafe_allow_html=True
        )

        gdf_f = gdf[gdf["HYBAS_ID"].isin(df_f["HYBAS_ID"])].copy()

        map_col, panel_col = st.columns([14, 10])

        with map_col:
            lt1, lt2, lt3 = st.columns(3)
            if "map_layer" not in st.session_state:
                st.session_state["map_layer"] = "urgency"

            with lt1:
                if st.button(
                    "Priority",
                    use_container_width=True,
                    type="primary" if st.session_state["map_layer"] == "urgency" else "secondary",
                    key="layer_u"
                ):
                    st.session_state["map_layer"] = "urgency"
                    st.rerun()
            with lt2:
                if st.button(
                    "Groundwater",
                    use_container_width=True,
                    type="primary" if st.session_state["map_layer"] == "gw" else "secondary",
                    key="layer_g"
                ):
                    st.session_state["map_layer"] = "gw"
                    st.rerun()
            with lt3:
                if st.button(
                    "Soil Infiltration",
                    use_container_width=True,
                    type="primary" if st.session_state["map_layer"] == "soil" else "secondary",
                    key="layer_s"
                ):
                    st.session_state["map_layer"] = "soil"
                    st.rerun()

            layer = st.session_state["map_layer"]

            layer_desc = {
                "urgency": "Red = URGENT (immediate action) | Orange = CRITICAL | Grey = MODERATE",
                "gw":      "Red = groundwater level dropping fast | Green = rising/stable | Light grey = no data",
                "soil":    "Dark green = rain soaks in well (good for recharge wells) | Light = clay soil (better for check dams)",
            }
            st.markdown(
                f'<div style="font-size:11.5px;color:#8A9BB0;margin:5px 0 8px 0;">'
                f'<strong style="color:#5E7490;">Layer guide:</strong> {layer_desc[layer]}</div>',
                unsafe_allow_html=True
            )

            # Build Folium map with OpenStreetMap tiles (clean, completely free, no API key watermark)
            m = folium.Map(
                location=[19.2, 76.4],
                zoom_start=7,
                tiles="OpenStreetMap"
            )

            current_sel_id = st.session_state.get("map_sel_id", None)

            if gdf_f.empty:
                st.warning("No areas match your current filters. Try resetting filters in the sidebar.")
            else:
                cols_needed = [
                    "HYBAS_ID", "display_area_name", "district", "taluka",
                    "sub_area_km2", "urgency", "needs_recharge", "needs_harvesting",
                    "gw_depth_trend_median_m_yr", "total_monitoring_well_count",
                    "village_infiltration_proxy", "village_slope_mean_deg",
                    "village_count_intersecting", "geometry"
                ]
                gdf_simple = gdf_f[[c for c in cols_needed if c in gdf_f.columns]].copy()
                gdf_simple["geometry"] = gdf_simple["geometry"].simplify(0.008)

                def style_fn(feat):
                    p     = feat["properties"]
                    hid   = p.get("HYBAS_ID")
                    is_active = (current_sel_id is not None and hid == current_sel_id)
                    color = "#9AA5B1"
                    bc    = "#0A2540" if is_active else "#334155"
                    wt    = 3.2 if is_active else 0.6
                    op    = 0.9 if is_active else 0.65
                    dash  = None

                    if layer == "urgency":
                        u = p.get("urgency", "MODERATE")
                        color = MAP_URGENCY_COLOR.get(u, "#9AA5B1")

                    elif layer == "gw":
                        t = p.get("gw_depth_trend_median_m_yr")
                        if t is None or pd.isna(t):
                            color = GW_COLORS["no_data"]; bc = "#94A3B8"; dash = "4,3"; op = 0.4
                        elif float(t) > 0.05:   color = GW_COLORS["fast_drop"]
                        elif float(t) > 0.00:   color = GW_COLORS["slow_drop"]
                        elif float(t) >= -0.05: color = GW_COLORS["stable"]
                        else:                   color = GW_COLORS["rising"]

                    elif layer == "soil":
                        inf = p.get("village_infiltration_proxy")
                        if inf is None or pd.isna(inf):
                            color = "#DCE3EC"; bc = "#94A3B8"; dash = "4,3"; op = 0.4
                        elif float(inf) > 1.30: color = "#1E8449"
                        elif float(inf) >= 1.00: color = "#7FB3A8"
                        else:                    color = "#C4B5A5"

                    s = {"fillColor": color, "color": bc, "weight": wt, "fillOpacity": op}
                    if dash and not is_active:
                        s["dashArray"] = dash
                    return s

                folium.GeoJson(
                    gdf_simple,
                    tooltip=folium.GeoJsonTooltip(
                        fields=["display_area_name", "district", "urgency",
                                "needs_recharge", "needs_harvesting"],
                        aliases=["Area:", "District:", "Priority:",
                                 "Recharge wells:", "Check dams:"],
                        sticky=True
                    ),
                    style_function=style_fn
                ).add_to(m)

            # Enable return_on_hover=True so cursor hover immediately sends last_active_drawing
            map_state = st_folium(
                m,
                use_container_width=True,
                height=530,
                returned_objects=["last_active_drawing"],
                return_on_hover=True,
                key="watershed_priority_map"
            )

            # Sync hover / click from map cursor
            active_drawing = map_state.get("last_active_drawing") if map_state else None
            if active_drawing and isinstance(active_drawing, dict):
                props = active_drawing.get("properties", {})
                hid = props.get("HYBAS_ID")
                if hid:
                    try:
                        hid_int = int(hid)
                        if hid_int != st.session_state.get("prev_active_drawing_id"):
                            st.session_state["prev_active_drawing_id"] = hid_int
                            st.session_state["map_sel_id"] = hid_int
                    except Exception:
                        pass

            # Map legend
            if layer == "urgency":
                legend_items = [
                    ("#C0392B", "URGENT — immediate action needed"),
                    ("#D35400", "CRITICAL — needs attention soon"),
                    ("#9AA5B1", "MODERATE — monitor and plan"),
                ]
            elif layer == "gw":
                legend_items = [
                    ("#C0392B", "Dropping fast (more than 5 cm/yr)"),
                    ("#E07A2F", "Dropping slowly"),
                    ("#9AA5B1", "Stable"),
                    ("#27AE60", "Rising / recovering"),
                    ("#DCE3EC", "No monitoring data"),
                ]
            else:
                legend_items = [
                    ("#1E8449", "Rain soaks in well — good for recharge wells"),
                    ("#7FB3A8", "Medium soil permeability"),
                    ("#C4B5A5", "Clay soil — better suited for check dams"),
                    ("#DCE3EC", "No data"),
                ]

            leg_html = (
                '<div class="jd-legend"><div class="jd-legend-title">Map Legend</div>'
                '<div class="jd-legend-items">'
            )
            for col_hex, lbl in legend_items:
                dash_style = "border:1.5px dashed #94A3B8;" if col_hex == "#DCE3EC" else ""
                leg_html += (
                    f'<div class="jd-legend-item">'
                    f'<span class="jd-legend-swatch" style="background:{col_hex};{dash_style}"></span>'
                    f'{lbl}</div>'
                )
            leg_html += "</div></div>"
            st.markdown(leg_html, unsafe_allow_html=True)

        # --- RIGHT PANEL: Catchment Inspector ---
        with panel_col:
            avail_ids = sorted(df["HYBAS_ID"].unique().tolist())
            opts = [f"{name_map.get(h, 'Area')} — {h}" for h in avail_ids]

            urgent_ids = df[df["urgency"] == "URGENT"]["HYBAS_ID"].tolist()
            default_id = urgent_ids[0] if urgent_ids else avail_ids[0]

            sel_id = st.session_state.get("map_sel_id", default_id)
            if sel_id not in avail_ids:
                sel_id = default_id
                st.session_state["map_sel_id"] = sel_id

            curr_idx = avail_ids.index(sel_id)

            # Dropdown dynamically keyed to sel_id so it always mirrors cursor hover & click!
            sel_label = st.selectbox(
                "Select an area to inspect:",
                opts,
                index=curr_idx,
                key=f"insp_sel_{sel_id}"
            )
            picked_id = int(sel_label.split(" — ")[-1])
            if picked_id != sel_id:
                st.session_state["map_sel_id"] = picked_id
                st.session_state["prev_active_drawing_id"] = picked_id
                st.rerun()

            row = df[df["HYBAS_ID"] == sel_id].iloc[0]

            area_name    = str(row.get("display_area_name", f"Area {sel_id}"))
            district_nm  = str(row.get("district", "Maharashtra"))
            taluka_nm    = str(row.get("taluka", ""))
            urgency_lv   = str(row.get("urgency", "MODERATE"))
            u            = URGENCY[urgency_lv]

            st.markdown(
                f'<div style="background:#FFFFFF;border:1px solid #DCE3EC;border-radius:8px;padding:1rem 1.1rem;box-shadow:0 1px 3px rgba(26,35,50,.03);margin-bottom:.85rem;">'
                f'<div class="jd-card-title">Area Inspector</div>'
                f'<div style="border-bottom:1px solid #F0F4F8;padding-bottom:.8rem;margin-bottom:.8rem;">'
                f'<div style="font-size:17px;font-weight:800;color:#0D1F36;line-height:1.3;">{area_name}</div>'
                f'<div style="font-size:12px;color:#8A9BB0;margin-top:3px;">'
                f'{taluka_nm}, {district_nm} &nbsp;&middot;&nbsp; '
                f'{row["sub_area_km2"]:.0f} km&sup2;</div>'
                f'<div style="margin-top:9px;">'
                f'<span class="jd-badge" style="color:{u["color"]};background:{u["light"]};'
                f'border-color:{u["border"]};font-size:12px;padding:4px 12px;">'
                f'<span class="jd-dot" style="background:{u["dot"]};width:8px;height:8px;"></span>'
                f'{urgency_lv} PRIORITY</span></div>'
                f'</div>',
                unsafe_allow_html=True
            )

            trend_v = row.get("gw_depth_trend_median_m_yr")
            wells_n = int(row.get("total_monitoring_well_count", 0))
            mar_v   = str(row.get("provisional_action_category_MAR", ""))
            swh_v   = str(row.get("provisional_action_category_SWH", ""))
            vill_n  = int(row.get("village_count_intersecting", 0))

            facts = [
                ("Groundwater level trend",
                 plain_trend(trend_v),
                 "Is the water table rising or dropping over the past 10 years?"),
                ("Government monitoring",
                 plain_wells(wells_n),
                 f"Active CGWB + GSDA observation wells inside this watershed"),
                ("Underground recharge wells",
                 plain_mar(mar_v),
                 "Build shafts/dugwells to push rainwater into underground aquifers"),
                ("Surface water check dams",
                 plain_swh(swh_v),
                 "Build check dams / nala bunds to store monsoon surface runoff"),
                ("Villages inside this area",
                 f"{vill_n} villages",
                 f"Rural settlements falling within this watershed boundary"),
            ]
            for label, val, hint in facts:
                st.markdown(
                    f'<div class="jd-detail-block">'
                    f'<div class="jd-detail-label">{label}</div>'
                    f'<div class="jd-detail-val">{val}</div>'
                    f'<div class="jd-detail-hint">{hint}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            if st.button("Compare with district", use_container_width=True, type="primary", key="to_dist"):
                st.session_state["dist_presel"] = district_nm
                navigate_to("District View")

            with st.expander("Show technical details", expanded=False):
                st.markdown(
                    f'<div style="font-size:11.5px;line-height:1.75;color:#334155;">'
                    f'<b>Area ID (HYBAS_ID):</b> {sel_id}<br>'
                    f'<b>Drainage area:</b> {row["sub_area_km2"]:.1f} km&sup2;<br>'
                    f'<b>State planning rank:</b> #{int(row["rank_median_planning"])} of 518<br>'
                    f'<b>Priority score:</b> {row["preliminary_screening_score"]:.4f}<br>'
                    f'<b>Water table trend:</b> {trend_v:.4f} m/yr<br>'
                    f'<b>Seasonal fluctuation:</b> {row["gw_seasonal_recharge_median_m"]:.2f} m<br>'
                    f'<b>Topsoil clay:</b> {row.get("village_clay_0_5cm_g_kg", 0):.1f} g/kg '
                    f'({row.get("village_clay_0_5cm_g_kg", 0) / 10:.1f}%)<br>'
                    f'<b>Soil infiltration rate:</b> {row.get("village_infiltration_proxy", 0):.2f} cm/hr<br>'
                    f'<b>Mean slope:</b> {row.get("village_slope_mean_deg", 0):.2f}&deg;<br>'
                    f'<b>Annual rainfall:</b> {row.get("village_rainfall_baseline_mean_mm", 0):.0f} mm/yr<br>'
                    f'<b>Cropland:</b> {row.get("village_cropland_pct", 0):.1f}%<br>'
                    f'<b>CGWB wells:</b> {int(row["cgwb_monitoring_well_count"])} &nbsp;'
                    f'<b>GSDA wells:</b> {int(row["gsda_monitoring_well_count"])}<br>'
                    f'<b>Evidence confidence:</b> {row["evidence_confidence_level"]}'
                    f'</div>',
                    unsafe_allow_html=True
                )

                # Scenario bar chart — go.Figure is now completely unshadowed and working!
                scen_names = ["Equal weight", "Expert model", "Recharge focus",
                              "Check dam focus", "Robust model"]
                scen_vals  = [
                    float(row["score_S1_Equal_Pillars"]),
                    float(row["score_S2_AHP_Expert"]),
                    float(row["score_S4_Managed_Aquifer_Recharge"]),
                    float(row["score_S5_Surface_Water_Harvesting"]),
                    float(row["score_S7_Winsorized_AHP"]),
                ]
                fig_sc = go.Figure(data=[go.Bar(
                    x=scen_names, y=scen_vals,
                    marker_color=["#1457A8", "#1E8449", "#1457A8", "#C8A82D", "#334155"]
                )])
                chart_theme(fig_sc, "Priority score under each planning scenario", height=200)
                fig_sc.update_layout(yaxis_range=[0, 1], showlegend=False)
                st.plotly_chart(fig_sc, use_container_width=True, theme=None)

                if "Category A" in mar_v:
                    p = REPORTS_DIR / "mar_category_a" / f"DPR_MAR_HYBAS_{sel_id}.md"
                    if p.exists():
                        st.download_button(
                            "Download Recharge Screening Dossier",
                            p.read_text(encoding="utf-8"),
                            file_name=p.name, mime="text/markdown", key="dl_mar"
                        )
                if "Category A" in swh_v:
                    p = REPORTS_DIR / "swh_category_a" / f"DPR_SWH_HYBAS_{sel_id}.md"
                    if p.exists():
                        st.download_button(
                            "Download Check Dam Screening Dossier",
                            p.read_text(encoding="utf-8"),
                            file_name=p.name, mime="text/markdown", key="dl_swh"
                        )

            st.markdown('</div>', unsafe_allow_html=True)

    # =========================================================================
    # PAGE 3 — DISTRICT VIEW
    # =========================================================================
    elif cur == "District View":
        st.markdown(
            '<h1 class="jd-page-title">District View</h1>'
            '<p class="jd-page-sub">Select a district to see all its water areas ranked by urgency.</p>',
            unsafe_allow_html=True
        )

        presel  = st.session_state.get("dist_presel", districts[0] if districts else "Nashik")
        def_idx = districts.index(presel) if presel in districts else 0

        sel_dist = st.selectbox("Select a district:", districts, index=def_idx, key="dist_sel")
        df_dist  = df[df["district"] == sel_dist].copy().sort_values("rank_median_planning")

        # District KPI strip
        dk1, dk2, dk3, dk4 = st.columns(4)
        d_urgent = int((df_dist["urgency"] == "URGENT").sum())
        d_crit   = int((df_dist["urgency"] == "CRITICAL").sum())
        d_rech   = int(df_dist["needs_recharge"].sum())
        d_harv   = int(df_dist["needs_harvesting"].sum())

        kpi_data = [
            (len(df_dist), "Total water areas", f"Watersheds in {sel_dist}", "#1A2332"),
            (d_urgent,     "URGENT",            "Need immediate action",     "#C0392B"),
            (d_rech,       "Recharge wells",    "Recommended to build",      "#1457A8"),
            (d_harv,       "Check dams",         "Recommended to build",      "#1E8449"),
        ]
        for col, (num, label, desc, color) in zip([dk1, dk2, dk3, dk4], kpi_data):
            col.markdown(
                f'<div class="jd-card" style="text-align:center;padding:.85rem 1rem;">'
                f'<div style="font-size:36px;font-weight:900;color:{color};line-height:1;">{num}</div>'
                f'<div style="font-size:10px;font-weight:700;text-transform:uppercase;'
                f'letter-spacing:.06em;color:{color};margin-top:4px;">{label}</div>'
                f'<div style="font-size:11px;color:#8A9BB0;margin-top:3px;">{desc}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

        st.markdown('<div style="height:.5rem;"></div>', unsafe_allow_html=True)

        cc1, cc2 = st.columns(2)
        with cc1:
            urg_counts = (
                df_dist["urgency"]
                .value_counts()
                .reindex(["URGENT", "CRITICAL", "MODERATE"])
                .fillna(0)
            )
            fig_dp = px.pie(
                names=["URGENT", "CRITICAL", "MODERATE"],
                values=urg_counts.values,
                hole=0.52,
                color_discrete_sequence=["#C0392B", "#D35400", "#C8D3DE"]
            )
            chart_theme(fig_dp, f"Priority breakdown — {sel_dist}", height=250)
            st.plotly_chart(fig_dp, use_container_width=True, theme=None)

        with cc2:
            trend_valid = df_dist["gw_depth_trend_median_m_yr"].dropna()

            def cat_trend(v):
                v = float(v)
                if v > 0.05:    return "Dropping fast"
                if v > 0.00:    return "Dropping slowly"
                if v >= -0.05:  return "Stable"
                return "Rising"

            if not trend_valid.empty:
                trend_cats = trend_valid.apply(cat_trend).value_counts().reset_index()
                trend_cats.columns = ["Trend", "Count"]
                color_map = {
                    "Dropping fast":   "#C0392B",
                    "Dropping slowly": "#E07A2F",
                    "Stable":          "#9AA5B1",
                    "Rising":          "#27AE60"
                }
                fig_dt = px.bar(
                    trend_cats, x="Trend", y="Count",
                    color="Trend", color_discrete_map=color_map,
                    labels={"Trend": "", "Count": "No. of areas"}
                )
                chart_theme(fig_dt, f"Groundwater trend — {sel_dist}", height=250)
                fig_dt.update_layout(showlegend=False, xaxis_title="")
                st.plotly_chart(fig_dt, use_container_width=True, theme=None)
            else:
                st.info("No groundwater trend data available for this district.")

        with st.container(border=True):
            st.markdown(
                f'<div class="jd-card-title">All water areas in {sel_dist} — ranked by priority</div>',
                unsafe_allow_html=True
            )

            tbl = df_dist[[
                "rank_median_planning", "display_area_name", "taluka",
                "urgency", "needs_recharge", "needs_harvesting",
                "gw_depth_trend_median_m_yr", "total_monitoring_well_count",
                "village_count_intersecting"
            ]].copy()

            tbl["urgency"] = tbl["urgency"].map(lambda u: u)
            tbl["needs_recharge"]   = tbl["needs_recharge"].map(lambda x: "Yes" if x else "—")
            tbl["needs_harvesting"] = tbl["needs_harvesting"].map(lambda x: "Yes" if x else "—")
            tbl["gw_depth_trend_median_m_yr"] = tbl["gw_depth_trend_median_m_yr"].map(
                lambda x: (
                    f"+{x:.3f} m/yr (dropping)" if pd.notna(x) and x > 0
                    else (f"{x:.3f} m/yr (rising)" if pd.notna(x) else "No data")
                )
            )

            tbl.columns = [
                "Rank", "Area Name", "Taluka",
                "Priority", "Recharge Wells", "Check Dams",
                "Groundwater Trend", "Monitoring Stations", "Villages"
            ]
            st.dataframe(tbl.set_index("Rank"), use_container_width=True, height=400)

        dist_csv = df_dist.to_csv(index=False).encode("utf-8")
        st.download_button(
            f"Download {sel_dist} data (CSV)",
            data=dist_csv,
            file_name=f"jaldrishti_{sel_dist.lower().replace(' ', '_')}.csv",
            mime="text/csv",
            key="dist_dl"
        )

    # =========================================================================
    # PAGE 4 — ALL RESULTS
    # =========================================================================
    elif cur == "All Results":
        st.markdown(
            '<h1 class="jd-page-title">All Results &amp; Field Documents</h1>'
            '<p class="jd-page-sub">Complete list of 518 water areas ranked by priority. '
            'Search, filter, and download field screening documents.</p>',
            unsafe_allow_html=True
        )

        st.markdown('<div class="jd-kicker">Quick view</div>', unsafe_allow_html=True)
        pq = st.columns(5)
        preset = None
        preset_labels = [
            (f"All ({n_total})", "all"),
            (f"URGENT ({n_urgent})", "urgent"),
            (f"CRITICAL ({n_critical})", "critical"),
            (f"Recharge ({n_recharge})", "recharge"),
            (f"Check Dams ({n_harvest})", "harvest"),
        ]
        for col, (label, key) in zip(pq, preset_labels):
            with col:
                if st.button(label, use_container_width=True, key=f"pr_{key}"):
                    preset = key

        df_res = df_f.copy()
        if preset == "all":      df_res = df.copy()
        elif preset == "urgent":  df_res = df[df["urgency"] == "URGENT"].copy()
        elif preset == "critical":df_res = df[df["urgency"] == "CRITICAL"].copy()
        elif preset == "recharge":df_res = df[df["needs_recharge"]].copy()
        elif preset == "harvest": df_res = df[df["needs_harvesting"]].copy()

        rk = st.columns(4)
        rk[0].metric("Showing", f"{len(df_res)} of 518")
        rk[1].metric("URGENT", int((df_res["urgency"] == "URGENT").sum()))
        rk[2].metric("Monitored", int((df_res["total_monitoring_well_count"] > 0).sum()))
        rk[3].metric("Groundwater dropping", int((df_res["gw_depth_trend_median_m_yr"] > 0).sum()))

        st.markdown('<div style="height:.5rem;"></div>', unsafe_allow_html=True)

        sc1, sc2 = st.columns([3, 1])
        with sc1:
            q = st.text_input(
                "Search by area name, district, taluka, or area ID:",
                placeholder="e.g. Nashik, Aurangabad, Igatpuri...",
                key="res_search"
            )
            if q.strip():
                ql = q.strip().lower()
                mask = (
                    df_res["HYBAS_ID"].astype(str).str.contains(ql) |
                    df_res["display_area_name"].str.lower().str.contains(ql, na=False) |
                    df_res["district"].str.lower().str.contains(ql, na=False) |
                    df_res["taluka"].str.lower().str.contains(ql, na=False)
                )
                df_res = df_res[mask]

        with sc2:
            csv_b = df_res.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download results (CSV)",
                data=csv_b,
                file_name="jaldrishti_results.csv",
                mime="text/csv",
                use_container_width=True,
                key="res_dl"
            )

        if df_res.empty:
            st.warning("No areas match the current filters. Reset filters in the sidebar.")
        else:
            df_sorted = df_res.sort_values("rank_median_planning").copy()

            tbl = df_sorted[[
                "rank_median_planning", "display_area_name", "district", "taluka",
                "urgency", "needs_recharge", "needs_harvesting",
                "total_monitoring_well_count", "gw_depth_trend_median_m_yr"
            ]].copy()
            tbl["needs_recharge"]   = tbl["needs_recharge"].map(lambda x: "Yes" if x else "—")
            tbl["needs_harvesting"] = tbl["needs_harvesting"].map(lambda x: "Yes" if x else "—")
            tbl["gw_depth_trend_median_m_yr"] = tbl["gw_depth_trend_median_m_yr"].map(
                lambda x: (
                    f"+{x:.3f} (dropping)" if pd.notna(x) and x > 0
                    else (f"{x:.3f} (rising)" if pd.notna(x) else "No data")
                )
            )
            tbl.columns = [
                "Rank", "Area Name", "District", "Taluka",
                "Priority", "Recharge Wells", "Check Dams",
                "Monitoring Stations", "Groundwater Trend (m/yr)"
            ]
            st.dataframe(tbl.set_index("Rank"), use_container_width=True, height=460)

            with st.expander("Show technical / scientific indicators", expanded=False):
                tech = df_sorted[[
                    "display_area_name", "HYBAS_ID", "preliminary_screening_score",
                    "score_S1_Equal_Pillars", "score_S2_AHP_Expert",
                    "score_S4_Managed_Aquifer_Recharge", "score_S5_Surface_Water_Harvesting",
                    "score_S7_Winsorized_AHP", "village_clay_0_5cm_g_kg",
                    "village_infiltration_proxy", "village_slope_mean_deg",
                    "village_rainfall_baseline_mean_mm", "village_drought_frequency_pct"
                ]].copy()
                tech.columns = [
                    "Area Name", "Area ID", "Priority Score",
                    "Score S1 (Equal)", "Score S2 (Expert AHP)",
                    "Score S4 (Recharge)", "Score S5 (Harvesting)",
                    "Score S7 (Robust)", "Topsoil Clay (g/kg)",
                    "Infiltration Rate (cm/hr)", "Slope (deg)",
                    "Annual Rainfall (mm)", "Drought Frequency (%)"
                ]
                st.dataframe(tech.set_index("Area Name"), use_container_width=True, height=320)

        # Field Dossiers section
        st.markdown('<div style="height:.6rem;"></div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(
                '<div class="jd-card-title" style="margin-bottom:.6rem;">Field Screening Dossiers</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                f'<div style="font-size:12.5px;line-height:1.6;color:#5E7490;margin-bottom:.75rem;">'
                f'Preliminary field screening documents prepared for all '
                f'<strong style="color:#0D1F36;">{n_recharge} groundwater recharge candidates</strong> and '
                f'<strong style="color:#0D1F36;">{n_harvest} surface water check dam candidates</strong>. '
                f'These provide baseline data for field reconnaissance. '
                f'<em>Not construction approvals.</em></div>',
                unsafe_allow_html=True
            )
            fd1, fd2 = st.columns(2)
            with fd1:
                idx_p = REPORTS_DIR / "dpr_screening_master_index.csv"
                if idx_p.exists():
                    st.download_button(
                        "Download Screening Index (CSV)",
                        idx_p.read_text(encoding="utf-8"),
                        file_name="dpr_screening_master_index.csv",
                        mime="text/csv",
                        use_container_width=True,
                        key="fd1_dl"
                    )
            with fd2:
                tmpl_p = REPORTS_DIR / "DPR_SCREENING_TEMPLATE.md"
                if tmpl_p.exists():
                    st.download_button(
                        "Download Field Survey Template",
                        tmpl_p.read_text(encoding="utf-8"),
                        file_name="DPR_SCREENING_TEMPLATE.md",
                        mime="text/markdown",
                        use_container_width=True,
                        key="fd2_dl"
                    )

        st.markdown("""
<div class="jd-notice">
  <strong>Statutory notice:</strong> All priority classifications are macro-scale preliminary
  screening outcomes from geospatial models. They do <strong>not</strong> constitute administrative
  approval, engineering designs, or civil construction authorisations. Local site surveys and
  environmental appraisals are legally required before fund sanction.
</div>
""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
