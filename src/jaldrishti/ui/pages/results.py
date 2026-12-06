"""Page 4 — Results & Downloads: Complete 518-catchment research results table and exports."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from jaldrishti.ui.components import render_page_header
from jaldrishti.ui.data_access import (
    RESULTS_COLUMN_DESCRIPTIONS,
    build_results_export_df,
    build_statewide_intervention_table,
)
from jaldrishti.ui.pdf_export import build_xlsx_workbook
from jaldrishti.ui.theme import PALETTE


_VIEW_COLUMN_GROUPS: dict[str, list[str]] = {
    "Core Priority & Rankings": [
        "Display Rank",
        "HYBAS_ID",
        "Catchment Name",
        "District",
        "Taluka",
        "Area (sq km)",
        "Village Coverage (%)",
        "Priority Tier",
        "Need Level",
        "Median Planning Rank",
        "S2 AHP Score",
        "Top-20% Scenarios (of 5)",
        "Monitoring Coverage",
        "Overall Planning Priority",
        "Evidence Confidence",
    ],
    "Consensus & Scenarios (S1–S7)": [
        "Display Rank",
        "HYBAS_ID",
        "Catchment Name",
        "District",
        "Priority Tier",
        "Median Planning Rank",
        "Mean Planning Rank",
        "Top-20% Scenarios (of 5)",
        "Rank IQR (Planning)",
        "S1 Equal Score",
        "S1 Rank",
        "S2 AHP Score",
        "S2 Rank",
        "S3 Entropy Score",
        "S3 Rank",
        "S4 MAR Score",
        "S4 Rank",
        "S5 SWH Score",
        "S5 Rank",
        "S6 Ex-Border Score",
        "S6 Rank",
        "S7 Winsorized Score",
        "S7 Rank",
    ],
    "Groundwater & Monitoring": [
        "Display Rank",
        "HYBAS_ID",
        "Catchment Name",
        "District",
        "Monitoring Coverage",
        "Total Wells",
        "CGWB Wells (2015-2023)",
        "CGWB 5+yr Wells",
        "CGWB Trend (m/yr)",
        "GSDA Wells (2015-2024)",
        "GSDA 5+yr Wells",
        "GSDA Trend (m/yr)",
        "Groundwater Conflict Class",
        "MAR Conflict Flag",
    ],
    "Intervention Screening Outcomes": [
        "Display Rank",
        "HYBAS_ID",
        "Catchment Name",
        "District",
        "Priority Tier",
        "Overall Planning Priority",
        "Small Check Dams",
        "Check Dam Area (%)",
        "Farm Ponds & Bunds",
        "Farm Pond Area (%)",
        "Percolation Ponds",
        "Percolation Pond Area (%)",
        "Slope Trenches & Plugs",
        "Slope Trench Area (%)",
        "Deep Recharge Shafts",
        "Phase 7 MAR Category",
        "Phase 7 SWH Category",
        "Structure Inventory Status",
    ],
    "Physical Indicators & Uncertainty": [
        "Display Rank",
        "HYBAS_ID",
        "Catchment Name",
        "District",
        "Area (sq km)",
        "Village Coverage (%)",
        "Baseline Rainfall (mm/yr)",
        "Rainfall CV (%)",
        "Drought Frequency (%)",
        "Annual Runoff (mm/yr)",
        "Cropland (%)",
        "Mean Slope (deg)",
        "Topsoil Sand (g/kg)",
        "Topsoil Clay (g/kg)",
        "Topsoil Silt (g/kg)",
        "Texture Infiltration Proxy",
        "Evidence Confidence",
        "Border Caveat (<50% Map)",
    ],
}


def _reset_results_filters() -> None:
    st.session_state["res_search"] = ""
    st.session_state["res_dist"] = "All districts"
    st.session_state["res_tier"] = "All tiers"
    st.session_state["res_cov"] = "All coverage"
    st.session_state["res_conf"] = "All levels"
    st.session_state["res_intv_flt"] = "All"


def render_results_downloads(df: pd.DataFrame, open_action_plan_fn) -> None:
    """Render Page 4 — Structured searchable, sortable table & CSV/Excel portal across all 518 catchments."""
    render_page_header(
        "Results & Downloads",
        "Search, filter, sort, and export the complete Maharashtra dataset (all 518 catchments, MCDA scenarios, groundwater classifications, physical indicators, and intervention screening results).",
    )

    ip_table = build_statewide_intervention_table(df)
    full_df = build_results_export_df(df, ip_table)

    # Filter bar aligned cleanly in a single row
    dists = sorted([d for d in full_df["District"].dropna().unique() if d != "Transboundary Area"])
    cov_opts = ["All coverage", "Monitoring available", "Limited monitoring", "No monitoring"]

    f1, f2, f3, f4 = st.columns([1.4, 1.0, 0.9, 1.0], gap="small")
    with f1:
        q_txt = st.text_input("Search ID, name, district, or taluka", value="", placeholder="e.g. Malshiras, Nashik, 4081078260", key="res_search").strip()
    with f2:
        sel_dist = st.selectbox("District", ["All districts"] + dists, key="res_dist")
    with f3:
        sel_tier = st.selectbox("Priority tier", ["All tiers", "Tier 1", "Tier 2", "Tier 3"], key="res_tier")
    with f4:
        sel_cov = st.selectbox("Groundwater monitoring", cov_opts, key="res_cov")

    v1, v2, v3 = st.columns([1.5, 1.1, 1.0], gap="small")
    with v1:
        sel_view = st.selectbox("Table column view", list(_VIEW_COLUMN_GROUPS.keys()), key="res_view")
    with v2:
        sel_conf = st.selectbox("Evidence confidence", ["All levels", "High", "Medium", "Low"], key="res_conf")
    with v3:
        sel_mar = st.selectbox("Intervention screen filter", ["All", "Small Check Dams = PROVISIONAL", "Percolation Ponds = PROVISIONAL", "Farm Ponds = PROVISIONAL", "Slope Trenches = PROVISIONAL"], key="res_intv_flt")

    sub = full_df.copy()
    if q_txt:
        q_low = q_txt.lower()
        sub = sub[
            sub["Catchment Name"].str.lower().str.contains(q_low, na=False)
            | sub["District"].str.lower().str.contains(q_low, na=False)
            | sub["Taluka"].str.lower().str.contains(q_low, na=False)
            | sub["HYBAS_ID"].astype(str).str.contains(q_low, na=False)
        ]
    if sel_dist != "All districts":
        sub = sub[sub["District"] == sel_dist]
    if sel_tier != "All tiers":
        sub = sub[sub["Priority Tier"] == sel_tier]
    if sel_cov != "All coverage":
        sub = sub[sub["Monitoring Coverage"] == sel_cov]
    if sel_conf != "All levels":
        sub = sub[sub["Evidence Confidence"] == sel_conf]
    if sel_mar == "Small Check Dams = PROVISIONAL":
        sub = sub[sub["Small Check Dams"] == "PROVISIONAL"]
    elif sel_mar == "Percolation Ponds = PROVISIONAL":
        sub = sub[sub["Percolation Ponds"] == "PROVISIONAL"]
    elif sel_mar == "Farm Ponds = PROVISIONAL":
        sub = sub[sub["Farm Ponds & Bunds"] == "PROVISIONAL"]
    elif sel_mar == "Slope Trenches = PROVISIONAL":
        sub = sub[sub["Slope Trenches & Plugs"] == "PROVISIONAL"]

    n_filt = len(sub)
    n_t1 = int((sub["Priority Tier"] == "Tier 1").sum()) if n_filt else 0
    n_t2 = int((sub["Priority Tier"] == "Tier 2").sum()) if n_filt else 0
    n_t3 = int((sub["Priority Tier"] == "Tier 3").sum()) if n_filt else 0

    st.markdown(
        f'<div style="font-size:12.5px;color:{PALETTE["text_secondary"]};margin:4px 0 8px 0;">'
        f'Showing <strong>{n_filt} of {len(full_df)}</strong> catchments &middot; '
        f'Tier 1: <strong>{n_t1}</strong> &middot; Tier 2: <strong>{n_t2}</strong> &middot; Tier 3: <strong>{n_t3}</strong> &middot; '
        f'<em>Click any column header below to sort.</em>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if sub.empty:
        st.info("No catchments match the active filters.")
        st.button("Reset table filters", key="res_reset", on_click=_reset_results_filters)
        return

    view_cols = [c for c in _VIEW_COLUMN_GROUPS[sel_view] if c in sub.columns]
    st.dataframe(sub[view_cols], use_container_width=True, hide_index=True, height=455)

    # Action Plan deep-link + Downloads section
    st.markdown('<div class="jd-sec-head">Export Data &amp; Open Catchment Action Plan</div>', unsafe_allow_html=True)

    desc_df = pd.DataFrame(RESULTS_COLUMN_DESCRIPTIONS, columns=["Column / Group", "Category", "Definition"])

    e1, e2, e3, e4 = st.columns(4, gap="small")
    with e1:
        st.download_button(
            f"Download filtered CSV ({n_filt})",
            data=sub.to_csv(index=False).encode("utf-8"),
            file_name="jaldrishti_filtered_results.csv",
            mime="text/csv",
            use_container_width=True,
            key="res_dl_filt_csv",
        )
    with e2:
        filt_xlsx = build_xlsx_workbook({"Filtered_Results": sub, "Column_Descriptions": desc_df})
        st.download_button(
            f"Download filtered Excel ({n_filt})",
            data=filt_xlsx,
            file_name="jaldrishti_filtered_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            key="res_dl_filt_xlsx",
        )
    with e3:
        st.download_button(
            "Download full 518 CSV",
            data=full_df.to_csv(index=False).encode("utf-8"),
            file_name="jaldrishti_all_518_catchments.csv",
            mime="text/csv",
            use_container_width=True,
            key="res_dl_all_csv",
        )
    with e4:
        full_xlsx = build_xlsx_workbook({"All_518_Catchments": full_df, "Column_Descriptions": desc_df})
        st.download_button(
            "Download full 518 Excel",
            data=full_xlsx,
            file_name="jaldrishti_all_518_catchments.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            key="res_dl_all_xlsx",
        )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    j1, j2 = st.columns([3.5, 1.3], gap="small", vertical_alignment="bottom")
    with j1:
        jump_map = {
            f"#{int(r['Display Rank'])} · {r['Catchment Name']}, {r['District']} (HYBAS {int(r['HYBAS_ID'])})": int(r["HYBAS_ID"])
            for _, r in sub.iterrows()
        }
        sel_jump = st.selectbox("Open detailed Action Plan for a filtered catchment", list(jump_map.keys()), key="res_jump_pick")
    with j2:
        if st.button("Open Action Plan", type="primary", use_container_width=True, key="res_open_plan_btn"):
            open_action_plan_fn(jump_map[sel_jump])

    with st.expander("Column descriptions & methodology notes", expanded=False):
        st.markdown(
            "Every numerical field reflects verified Phase 3–8 exports and Version 1 Intervention Priority Engine calculations. "
            "Catchments lacking groundwater records or soil-texture observations retain blank/`None` entries rather than synthetic zeroes."
        )
        st.dataframe(desc_df, use_container_width=True, hide_index=True)
