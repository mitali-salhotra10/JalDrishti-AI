"""Page 1 — Home: Clean statewide overview and workflow router."""

from __future__ import annotations

from html import escape

import geopandas as gpd
import pandas as pd
import streamlit as st

from jaldrishti.ui.components import (
    render_inline_legend,
    render_kpi_card,
    render_page_header,
    render_watershed_map,
    tier_badge_html,
)
from jaldrishti.ui.theme import PALETTE, TIER_STYLES


def render_overview(
    df: pd.DataFrame,
    gdf: gpd.GeoDataFrame,
    gdf_dist: gpd.GeoDataFrame,
    open_action_plan_fn,
    go_page_fn=None,
) -> None:
    """Render statewide Home summary: coverage, priority distribution, map, key findings, and navigation."""
    render_page_header(
        "Understand where water needs attention.",
        "Statewide water-stress prioritization across 518 Maharashtra catchments — inspect monitoring gaps, compare catchments, or open a full Catchment Action Plan.",
    )

    n_total = len(df)
    n_tier1 = int((df["tier_key"] == "Tier 1").sum())
    n_mar = int(df["needs_recharge"].sum())
    n_swh = int(df["needs_harvesting"].sum())
    n_unmonitored = int((df["total_monitoring_well_count"] == 0).sum())
    n_conflict = int((df["conflict_class"] == "AGENCY_DEPTH_CONFLICT").sum())

    # 1. Statewide coverage & screening summary (4 genuinely related cards)
    k1, k2, k3, k4 = st.columns(4, gap="small")
    render_kpi_card(
        k1,
        "Catchments studied",
        f"{n_total}",
        accent=PALETTE["forest"],
        tooltip="518 river basins studied across the Maharashtra pilot.",
    )
    render_kpi_card(
        k2,
        "High-need catchments (Tier 1)",
        f"{n_tier1}",
        accent=PALETTE["red"],
        tooltip="76 catchments ranked consistently in the top priority tier across MCDA scenarios.",
    )
    render_kpi_card(
        k3,
        "Groundwater recharge focus",
        f"{n_mar}",
        accent=PALETTE["cgwb_blue"],
        tooltip="12 high-need catchments passing regional recharge screening (MAR Category A; verify locally).",
    )
    render_kpi_card(
        k4,
        "Rainwater conservation focus",
        f"{n_swh}",
        accent=PALETTE["amber"],
        tooltip="75 high-need catchments suited for regional surface harvesting screening (SWH Category A; verify locally).",
    )

    st.markdown('<div style="height:0.65rem;"></div>', unsafe_allow_html=True)

    # Sequential 1..518 order without rank ties or gaps
    top_tier1 = df[df["tier_key"] == "Tier 1"].sort_values("display_rank")
    default_id = int(top_tier1["HYBAS_ID"].iloc[0]) if not top_tier1.empty else int(df["HYBAS_ID"].iloc[0])
    ov_sel_id = int(st.session_state.get("ov_sel_id", st.session_state.get("ws_selected_id", default_id)))
    if ov_sel_id not in df["HYBAS_ID"].values:
        ov_sel_id = default_id
    st.session_state["ov_sel_id"] = ov_sel_id

    # 2. Balanced two-column statewide view: Map (left) + Selected Catchment & Key Findings (right)
    map_col, rail_col = st.columns([13.2, 8.8], gap="large")

    with map_col:
        st.markdown('<div class="jd-sec-head" style="margin-top:0;">Maharashtra Priority Map</div>', unsafe_allow_html=True)
        clicked_id = render_watershed_map(
            gdf,
            color_mode="priority",
            selected_id=ov_sel_id,
            gdf_districts=gdf_dist,
            show_districts=False,
            auto_zoom=False,
            height=435,
            map_key="overview_priority_map",
        )
        if clicked_id is not None and clicked_id != ov_sel_id:
            st.session_state["ov_sel_id"] = clicked_id
            st.session_state["ws_selected_id"] = clicked_id
            st.rerun()

        tier_counts = df["tier_key"].value_counts()
        render_inline_legend(
            [
                (TIER_STYLES["Tier 1"]["color"], f"High need · Tier 1 ({int(tier_counts.get('Tier 1', 0))})"),
                (TIER_STYLES["Tier 2"]["color"], f"Medium need · Tier 2 ({int(tier_counts.get('Tier 2', 0))})"),
                (TIER_STYLES["Tier 3"]["color"], f"Lower need · Tier 3 ({int(tier_counts.get('Tier 3', 0))})"),
            ]
        )

    with rail_col:
        sel_row = df[df["HYBAS_ID"] == ov_sel_id].iloc[0]
        sel_label = str(sel_row.get("unique_area_label", sel_row["display_area_name"]))
        sel_rank = int(sel_row.get("display_rank", sel_row["rank_median_planning"]))
        st.markdown('<div class="jd-sec-head" style="margin-top:0;">Selected Catchment</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="jd-selected-box">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px;">'
            f'<span style="font-size:15.5px;font-weight:700;color:{PALETTE["text_primary"]};">{escape(sel_label)}</span>'
            f'{tier_badge_html(str(sel_row["tier_key"]))}'
            f'</div>'
            f'<div style="font-size:12.5px;color:{PALETTE["text_secondary"]};">'
            f'Rank #{sel_rank} of {n_total} &middot; {escape(str(sel_row["district"]))} District &middot; '
            f'{float(sel_row.get("sub_area_km2", 0.0) or 0.0):.0f} sq km'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Catchment Action Plan", type="primary", use_container_width=True, key="ov_open_selected"):
            open_action_plan_fn(ov_sel_id)

        st.markdown(
            f'<div class="jd-gap-notice">'
            f'<strong>Important findings across Maharashtra:</strong><br>'
            f'&bull; <strong>{n_unmonitored} catchments</strong> have zero groundwater measuring wells.<br>'
            f'&bull; <strong>{n_conflict} catchments</strong> show deep borewells and shallow dug wells moving in opposite directions.<br>'
            f'&bull; Screening identifies field-check candidates only — comparative yields remain indeterminate until local inspection.'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.markdown('<div class="jd-sec-head" style="margin-top:0.5rem;">Highest-Priority Catchments</div>', unsafe_allow_html=True)
        for _, r in top_tier1.head(5).iterrows():
            hid = int(r["HYBAS_ID"])
            drank = int(r.get("display_rank", r["rank_median_planning"]))
            short_lbl = str(r.get("unique_short_name", r["display_area_name"]))
            dist_raw = str(r["district"])
            is_selected_row = hid == ov_sel_id
            row_bg = f'background:{PALETTE["sage_soft"]};padding:5px 8px;border-radius:6px;border-bottom:none;' if is_selected_row else ""
            c_txt, c_act = st.columns([3.3, 1.1], vertical_alignment="center")
            with c_txt:
                st.markdown(
                    f'<div class="jd-list-row" style="{row_bg}">'
                    f'<span style="font-size:13px;font-weight:600;color:{PALETTE["text_primary"]};">'
                    f'#{drank} {escape(short_lbl)}</span> '
                    f'<span style="font-size:12px;color:{PALETTE["text_secondary"]};">&middot; {escape(dist_raw)}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            with c_act:
                if is_selected_row:
                    st.markdown('<div class="jd-selected-pill">Selected</div>', unsafe_allow_html=True)
                elif st.button("Action Plan", key=f"ov_top_{hid}", use_container_width=True):
                    open_action_plan_fn(hid)

    # 3. Clean navigation shortcuts to detailed workflows (optional when callback passed)
    if go_page_fn is not None:
        st.markdown('<div class="jd-sec-head">Detailed Planning &amp; Evidence Workflows</div>', unsafe_allow_html=True)
        nav1, nav2, nav3, nav4 = st.columns(4, gap="small")
        with nav1:
            if st.button("Explore Catchments", use_container_width=True, key="home_go_explore"):
                go_page_fn("Explore Catchments")
        with nav2:
            if st.button("Groundwater Assessment", use_container_width=True, key="home_go_gw"):
                go_page_fn("Groundwater Assessment")
        with nav3:
            if st.button("Results & Downloads", use_container_width=True, key="home_go_results"):
                go_page_fn("Results & Downloads")
        with nav4:
            if st.button("Catchment Action Plans", use_container_width=True, key="home_go_plans"):
                go_page_fn("Catchment Action Plans")

    st.markdown(
        '<div class="jd-disclaimer-bar">'
        'Regional screening supports planning and field prioritisation across the Maharashtra pilot. Nothing displayed here constitutes final civil engineering sanction.'
        '</div>',
        unsafe_allow_html=True,
    )
