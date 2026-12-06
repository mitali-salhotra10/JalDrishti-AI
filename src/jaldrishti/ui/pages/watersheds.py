"""Page 2 — Explore Catchments: Search, inspect stress drivers, compare catchments, and jump to Action Plans."""

from __future__ import annotations

from html import escape

import geopandas as gpd
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from jaldrishti.intervention_priority import assess_watershed_interventions
from jaldrishti.ui.components import (
    confidence_badge_html,
    render_inline_legend,
    render_notice_box,
    render_page_header,
    render_watershed_map,
    tier_badge_html,
)
from jaldrishti.ui.data_access import (
    PILLAR_PLAIN_META,
    SCENARIO_DEFINITIONS,
    build_indicator_detail_table,
)
from jaldrishti.ui.theme import PALETTE, TIER_STYLES, style_plotly


_PLAIN_DRIVER_LABELS: dict[str, str] = {
    "Climate_Stress": "Rainfall & drought",
    "Agricultural_Demand": "Farming demand",
    "Topographic_Runoff": "Slope runoff",
    "Soil_Infiltration_Storage": "Soil storage",
}

_PLAIN_GW_SHORT: dict[str, str] = {
    "CONCORDANT_DEPLETING": "Declining in both networks",
    "AGENCY_DEPTH_CONFLICT": "Mixed deep/shallow trends",
    "CONCORDANT_NON_DEPLETING": "Steady or rising",
    "SINGLE_WELL_OR_SPARSE": "Limited well data",
    "UNMONITORED_OR_NO_TREND": "No 5+ yr trend record",
    "UNAVAILABLE_V3_FALLBACK": "Summary only",
}


def _plain_stability_sentence(row: pd.Series) -> str:
    iqr = float(row.get("rank_iqr_planning", 0.0) or 0.0)
    std = float(row.get("rank_std_planning", 0.0) or 0.0)
    top20_cnt = int(row.get("top20pct_count_planning", 0) or 0)
    if iqr <= 25.0 and std <= 20.0:
        return f"Consistent priority: in the top 20% across {top20_cnt} of 5 MCDA scenarios."
    if iqr <= 60.0 and std <= 45.0:
        return f"Moderately consistent: in the top 20% across {top20_cnt} of 5 MCDA scenarios."
    return f"Weighting-sensitive: in the top 20% across {top20_cnt} of 5 MCDA scenarios."


def _reset_watershed_filters() -> None:
    st.session_state["ws_search"] = ""
    st.session_state["ws_district"] = "All districts"
    st.session_state["ws_tier"] = "All levels"


def _sync_selection(hid: int) -> None:
    st.session_state["ws_selected_id"] = int(hid)
    st.session_state["ov_sel_id"] = int(hid)


def _render_discovery_card(row: pd.Series, df_all: pd.DataFrame, open_action_plan_fn) -> None:
    hid = int(row["HYBAS_ID"])
    area_lbl = str(row.get("unique_area_label", row["display_area_name"]))
    district = str(row["district"])
    taluka = str(row.get("taluka", ""))
    drank = int(row.get("display_rank", row["rank_median_planning"]) or 0)
    tier_k = str(row.get("tier_key", "Tier 3"))
    conf_k = str(row.get("confidence_tier", "Low"))
    area_km2 = float(row.get("sub_area_km2", 0.0) or 0.0)
    cov_pct = float(row.get("village_coverage_pct", 0.0) or 0.0)
    c_cls = str(row.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
    gw_txt = _PLAIN_GW_SHORT.get(c_cls, c_cls)
    tot_w = int(row.get("total_monitoring_well_count", 0) or 0)
    ip_res = assess_watershed_interventions(row)
    elig_n = int(ip_res.get("provisional_eligible_count", 0))

    st.markdown(
        f'<div class="jd-card" style="margin-bottom:0.7rem;">'
        f'<div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:8px;">'
        f'<div>'
        f'<div style="font-size:18px;font-weight:700;color:{PALETTE["text_primary"]};">{escape(area_lbl)}</div>'
        f'<div style="font-size:12.5px;color:{PALETTE["text_secondary"]};margin-top:2px;">'
        f'ID <code>{hid}</code> &middot; {escape(district)} District &middot; Taluka: {escape(taluka or "N/A")} &middot; {area_km2:.0f} sq km'
        f'</div>'
        f'</div>'
        f'<div style="text-align:right;">'
        f'<div style="font-size:18px;font-weight:700;color:{PALETTE["forest"]};">#{drank} <span style="font-size:12px;color:{PALETTE["text_secondary"]};">of {len(df_all)}</span></div>'
        f'<div style="font-size:11.5px;color:{PALETTE["text_secondary"]};">AHP Score {float(row["score_S2_AHP_Expert"]):.1f}/100</div>'
        f'</div>'
        f'</div>'
        f'<div style="margin:8px 0 8px 0;display:flex;flex-wrap:wrap;gap:6px;">{tier_badge_html(tier_k)} {confidence_badge_html(conf_k)}</div>'
        f'<div class="jd-kv-row"><span class="jd-kv-label">Village map coverage</span><span class="jd-kv-val">{cov_pct:.1f}% ({int(row.get("village_count_intersecting", 0) or 0)} polygons)</span></div>'
        f'<div class="jd-kv-row"><span class="jd-kv-label">Groundwater evidence</span><span class="jd-kv-val">{escape(gw_txt)} ({tot_w} mapped wells)</span></div>'
        f'<div class="jd-kv-row"><span class="jd-kv-label">Provisional interventions</span><span class="jd-kv-val">{elig_n} of 5 structure types passed regional screening</span></div>'
        f'<div class="jd-kv-row"><span class="jd-kv-label">Primary stress drivers</span><span class="jd-kv-val">{escape(str(row.get("top_drivers_summary", "N/A")))}</span></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if st.button("Open Catchment Action Plan", type="primary", use_container_width=True, key=f"ws_open_plan_{hid}"):
        open_action_plan_fn(hid)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(
            '<div class="jd-block-kicker" style="margin-bottom:2px;">Stress Drivers Profile</div>'
            '<div style="font-size:13px;font-weight:600;color:#1E2D26;margin-bottom:4px;">Contribution of four planning pillars</div>',
            unsafe_allow_html=True,
        )
        p_labels = [_PLAIN_DRIVER_LABELS.get(m["key"], m["label"]) for m in PILLAR_PLAIN_META]
        p_vals = [float(row.get(m["contrib_col"], 0.0) or 0.0) for m in PILLAR_PLAIN_META]
        p_max = [m["max_pts"] for m in PILLAR_PLAIN_META]

        fig_pil = go.Figure()
        fig_pil.add_trace(go.Bar(y=p_labels, x=p_max, orientation="h", marker_color="#EEF2EC", hoverinfo="skip", showlegend=False))
        fig_pil.add_trace(
            go.Bar(
                y=p_labels,
                x=p_vals,
                orientation="h",
                marker_color=PALETTE["forest"],
                text=[f"{v:.0f}/{m:.0f}" for v, m in zip(p_vals, p_max)],
                textposition="outside",
                cliponaxis=False,
                showlegend=False,
            )
        )
        style_plotly(fig_pil, title="", height=175)
        fig_pil.update_layout(
            barmode="overlay",
            xaxis=dict(title="AHP points (grey = maximum)", range=[0, 48]),
            yaxis=dict(autorange="reversed", automargin=True),
            margin=dict(l=8, r=36, t=4, b=30),
        )
        st.plotly_chart(fig_pil, use_container_width=True, theme=None)
        st.caption(_plain_stability_sentence(row))


def render_watersheds(
    df: pd.DataFrame,
    gdf: gpd.GeoDataFrame,
    gdf_dist: gpd.GeoDataFrame,
    open_action_plan_fn,
) -> None:
    """Render Page 2 — Catchment discovery, search/filtering, comparison, and routing to Action Plans."""
    render_page_header(
        "Explore Catchments",
        "Search, filter, inspect stress drivers, and compare up to three Maharashtra catchments before opening a full Catchment Action Plan.",
    )

    dists = sorted([d for d in df["district"].dropna().unique() if d != "Transboundary Area"])
    f1, f2, f3, f4 = st.columns([2.1, 1.3, 1.2, 0.7], vertical_alignment="bottom")
    with f1:
        q_txt = st.text_input(
            "Search catchment, taluka, district, or ID",
            value="",
            placeholder="e.g. Dindori, Malshiras, Raigad, 4081078260",
            key="ws_search",
        ).strip()
    with f2:
        sel_dist = st.selectbox("District", ["All districts"] + dists, key="ws_district")
    with f3:
        sel_tier = st.selectbox("Priority tier", ["All levels", "High need", "Medium need", "Lower need"], key="ws_tier")
    with f4:
        st.button("Reset", on_click=_reset_watershed_filters, use_container_width=True, key="ws_reset_btn")

    tier_map = {"High need": "Tier 1", "Medium need": "Tier 2", "Lower need": "Tier 3"}
    df_f = df.copy()
    if q_txt:
        q_l = q_txt.lower()
        df_f = df_f[
            df_f["unique_area_label"].str.lower().str.contains(q_l, na=False)
            | df_f["display_area_name"].str.lower().str.contains(q_l, na=False)
            | df_f["district"].str.lower().str.contains(q_l, na=False)
            | df_f["taluka"].str.lower().str.contains(q_l, na=False)
            | df_f["HYBAS_ID"].astype(str).str.contains(q_l, na=False)
        ]
    if sel_dist != "All districts":
        df_f = df_f[df_f["district"] == sel_dist]
    if sel_tier != "All levels":
        df_f = df_f[df_f["tier_key"] == tier_map[sel_tier]]

    st.markdown(
        f'<div style="font-size:12.5px;color:{PALETTE["text_secondary"]};margin:2px 0 8px 0;">'
        f'Showing <strong>{len(df_f)} of {len(df)}</strong> catchments.'
        f'</div>',
        unsafe_allow_html=True,
    )

    if df_f.empty:
        render_notice_box(
            "No catchments match your active filter",
            "Try clearing your search text or selecting All districts / All levels.",
            tone="amber",
        )
        st.button("Show all 518 catchments", type="primary", on_click=_reset_watershed_filters, key="ws_empty_clear")
        return

    df_f_sorted = df_f.sort_values("display_rank")
    avail_ids = df_f_sorted["HYBAS_ID"].astype(int).tolist()
    cur_sel = int(st.session_state.get("ws_selected_id", avail_ids[0]))
    if cur_sel not in avail_ids:
        cur_sel = avail_ids[0]
        _sync_selection(cur_sel)

    opt_labels = [f"#{int(r['display_rank'])} · {r['unique_area_label']}" for _, r in df_f_sorted.iterrows()]
    id_to_opt = {int(r["HYBAS_ID"]): lbl for (_, r), lbl in zip(df_f_sorted.iterrows(), opt_labels)}
    opt_to_id = {lbl: int(r["HYBAS_ID"]) for (_, r), lbl in zip(df_f_sorted.iterrows(), opt_labels)}
    if st.session_state.get("ws_picker") not in opt_to_id or st.session_state.get("_ws_synced_id") != cur_sel:
        st.session_state["ws_picker"] = id_to_opt[cur_sel]
        st.session_state["_ws_synced_id"] = cur_sel
    picked_lbl = st.selectbox("Selected catchment", opt_labels, key="ws_picker")
    picked_id = int(opt_to_id[picked_lbl])
    if picked_id != cur_sel:
        st.session_state["_ws_synced_id"] = picked_id
        _sync_selection(picked_id)
        st.rerun()

    # Discovery Band: Map (left) + Selected Summary & Direct Action Plan Link (right)
    left_col, right_col = st.columns([10.5, 11.5], gap="large")
    with left_col:
        opt_c1, opt_c2 = st.columns(2)
        with opt_c1:
            show_dist = st.checkbox("District borders", value=True, key="ws_show_dist")
        with opt_c2:
            zoom_sel = st.checkbox("Zoom to catchment", value=False, key="ws_auto_zoom")

        gdf_sub = gdf[gdf["HYBAS_ID"].isin(avail_ids)].copy()
        clicked_id = render_watershed_map(
            gdf_sub,
            color_mode="priority",
            selected_id=cur_sel,
            gdf_districts=gdf_dist,
            show_districts=show_dist,
            auto_zoom=zoom_sel,
            height=445,
            map_key="watersheds_main_map",
        )
        if clicked_id is not None and clicked_id != cur_sel:
            _sync_selection(clicked_id)
            st.rerun()

        tier_counts = df_f["tier_key"].value_counts()
        legend_items = [
            (TIER_STYLES["Tier 1"]["color"], f"High need ({int(tier_counts.get('Tier 1', 0))})"),
            (TIER_STYLES["Tier 2"]["color"], f"Medium need ({int(tier_counts.get('Tier 2', 0))})"),
            (TIER_STYLES["Tier 3"]["color"], f"Lower need ({int(tier_counts.get('Tier 3', 0))})"),
        ]
        if show_dist:
            legend_items.append(("#24352D", "District borders"))
        render_inline_legend(legend_items)

    with right_col:
        sel_row = df[df["HYBAS_ID"] == cur_sel].iloc[0]
        _render_discovery_card(sel_row, df_all=df, open_action_plan_fn=open_action_plan_fn)

    # Compact Catchment Comparison Table + Action Plan Links
    st.markdown('<div class="jd-sec-head">Compare up to three catchments side by side</div>', unsafe_allow_html=True)
    all_sorted = df.sort_values("display_rank")
    all_cmp_opts = [f"#{int(r['display_rank'])} · {r['unique_area_label']}" for _, r in all_sorted.iterrows()]
    id_to_lbl = {int(r["HYBAS_ID"]): lbl for (_, r), lbl in zip(all_sorted.iterrows(), all_cmp_opts)}
    lbl_to_id = {lbl: int(r["HYBAS_ID"]) for (_, r), lbl in zip(all_sorted.iterrows(), all_cmp_opts)}

    default_cmp = [id_to_lbl[cur_sel]]
    for fallback_id in (4081066790, 4081044290, 4081079470):
        if len(default_cmp) < 3 and fallback_id in id_to_lbl and id_to_lbl[fallback_id] not in default_cmp:
            default_cmp.append(id_to_lbl[fallback_id])

    cmp_picks = st.multiselect(
        "Pick up to 3 catchments to compare",
        options=all_cmp_opts,
        default=default_cmp,
        max_selections=3,
        key="ws_compare_multi",
    )

    if len(cmp_picks) < 2:
        st.info("Pick at least 2 catchments above to compare them side by side.")
    else:
        cmp_ids = [int(lbl_to_id[lbl]) for lbl in cmp_picks]
        cmp_df = df[df["HYBAS_ID"].isin(cmp_ids)].copy().sort_values("display_rank")
        cmp_rows = []
        for _, r in cmp_df.iterrows():
            c_cls = str(r.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
            r_ip = assess_watershed_interventions(r)
            cmp_rows.append(
                {
                    "Rank": f"#{int(r['display_rank'])}",
                    "Catchment": str(r.get("unique_area_label", r["display_area_name"])),
                    "HYBAS_ID": int(r["HYBAS_ID"]),
                    "Area (sq km)": round(float(r.get("sub_area_km2", 0.0) or 0.0), 1),
                    "Need Tier": str(r["plain_tier_label"]),
                    "AHP Score": round(float(r["score_S2_AHP_Expert"]), 1),
                    "Monitoring": str(r["monitoring_coverage_tier"]),
                    "Groundwater": _PLAIN_GW_SHORT.get(c_cls, c_cls),
                    "Early Intervention Matches": f"{int(r_ip['provisional_eligible_count'])} / 5",
                    "Primary Driver": str(r.get("top_driver_1", "")),
                }
            )
        st.dataframe(pd.DataFrame(cmp_rows), use_container_width=True, hide_index=True)

        btn_cols = st.columns(len(cmp_df), gap="small")
        for bcol, (_, r) in zip(btn_cols, cmp_df.iterrows()):
            chid = int(r["HYBAS_ID"])
            with bcol:
                if st.button(f"Action Plan: {r['unique_short_name']}", key=f"ws_cmp_ap_{chid}", use_container_width=True):
                    open_action_plan_fn(chid)

    with st.expander("Scenario ranks (S1–S7) & 13 underlying indicator values for selected catchment", expanded=False):
        sc_rows = []
        for s in SCENARIO_DEFINITIONS:
            rnk_v = sel_row.get(s["rank_col"])
            scr_v = sel_row.get(s["score_col"])
            sc_rows.append(
                {
                    "Scenario": s["name"],
                    "Planning Set": s["planning"],
                    "Rank": int(rnk_v) if pd.notna(rnk_v) else None,
                    "Score": round(float(scr_v), 2) if pd.notna(scr_v) else None,
                }
            )
        st.dataframe(pd.DataFrame(sc_rows), use_container_width=True, hide_index=True)
        st.dataframe(build_indicator_detail_table(sel_row, df), use_container_width=True, hide_index=True)
