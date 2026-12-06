"""Page 3 — Groundwater: What is happening to underground water?"""

from __future__ import annotations

from html import escape

import geopandas as gpd
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy.stats import spearmanr

from jaldrishti.ui.components import (
    render_inline_legend,
    render_kpi_card,
    render_notice_box,
    render_page_header,
    render_watershed_map,
)
from jaldrishti.ui.data_access import GW_PLAIN_MAP, format_trend_plain
from jaldrishti.ui.theme import PALETTE, style_plotly


_COV_PLAIN_LABELS = {
    "Monitoring available": "Wells tracked (long-term records)",
    "Limited monitoring": "Few wells tracked (short or sparse)",
    "No monitoring": "No wells measured",
}


def render_groundwater_evidence(
    df: pd.DataFrame,
    gdf: gpd.GeoDataFrame,
    gdf_dist: gpd.GeoDataFrame,
    prov_status: dict,
    open_watershed_fn,
) -> None:
    """Render Page 3 — Plain-language groundwater well tracking, trends, and expandable science."""
    render_page_header(
        "What is happening to underground water?",
        "See where measuring wells exist across Maharashtra and how deep borewells compare with shallow village dug wells.",
    )

    n_total = len(df)
    n_avail = int((df["monitoring_coverage_tier"] == "Monitoring available").sum())
    n_limited = int((df["monitoring_coverage_tier"] == "Limited monitoring").sum())
    n_unmon = int((df["monitoring_coverage_tier"] == "No monitoring").sum())

    counts = df["conflict_class"].value_counts()
    n_steady = int(counts.get("CONCORDANT_NON_DEPLETING", 0))
    n_sparse = int(counts.get("SINGLE_WELL_OR_SPARSE", 0))
    n_conflict = int(counts.get("AGENCY_DEPTH_CONFLICT", 0))
    n_dropping = int(counts.get("CONCORDANT_DEPLETING", 0))

    # Top-line plain KPIs
    k1, k2, k3, k4 = st.columns(4, gap="small")
    render_kpi_card(
        k1,
        "Areas steady or rising",
        n_steady,
        "Both well networks show water is steady or rising",
        accent=PALETTE["forest"],
    )
    render_kpi_card(
        k2,
        "Areas with limited records",
        n_sparse,
        "Only one well network has enough years of records",
        accent=PALETTE["text_secondary"],
    )
    render_kpi_card(
        k3,
        "Deep & shallow wells disagree",
        n_conflict,
        "Deep borewells and shallow dug wells point different ways",
        accent=PALETTE["amber"],
    )
    render_kpi_card(
        k4,
        "Both well types show drop",
        n_dropping,
        f"Clear decline in both; {n_unmon} areas have zero wells",
        accent=PALETTE["red"],
    )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # A. Where are measuring wells located? + Selected Area Card
    st.markdown(
        '<div class="jd-sec-head" style="margin-top:0;">Where are groundwater wells being measured?</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="jd-section-sub">Grey areas ({n_unmon} of {n_total}) have no measuring wells at all — lack of data does not mean underground water is safe.</div>',
        unsafe_allow_html=True,
    )

    default_id = (
        int(df[df["conflict_class"] == "AGENCY_DEPTH_CONFLICT"]["HYBAS_ID"].iloc[0])
        if (df["conflict_class"] == "AGENCY_DEPTH_CONFLICT").any()
        else int(df["HYBAS_ID"].iloc[0])
    )
    gw_sel_id = int(st.session_state.get("gw_sel_id", st.session_state.get("ws_selected_id", default_id)))
    if gw_sel_id not in df["HYBAS_ID"].values:
        gw_sel_id = default_id
    st.session_state["gw_sel_id"] = gw_sel_id

    cov_map_col, cov_info_col = st.columns([12, 9], gap="large")
    with cov_map_col:
        clicked = render_watershed_map(
            gdf,
            color_mode="coverage",
            selected_id=gw_sel_id,
            gdf_districts=gdf_dist,
            show_districts=False,
            auto_zoom=False,
            height=435,
            map_key="gw_coverage_map",
        )
        if clicked is not None and clicked != gw_sel_id:
            st.session_state["gw_sel_id"] = int(clicked)
            st.rerun()

        render_inline_legend(
            [
                (PALETTE["forest"], f"Wells tracked ({n_avail})"),
                (PALETTE["amber"], f"Few wells tracked ({n_limited})"),
                ("#D5DBD7", f"No wells measured ({n_unmon})"),
            ]
        )

    with cov_info_col:
        sorted_opts = df.sort_values("display_rank")
        all_ids = sorted_opts["HYBAS_ID"].astype(int).tolist()
        label_by_id = {
            int(r["HYBAS_ID"]): f"#{int(r['display_rank'])} · {r['unique_area_label']} ({int(r['total_monitoring_well_count'])} wells)"
            for _, r in sorted_opts.iterrows()
        }
        id_by_label = {lbl: hid for hid, lbl in label_by_id.items()}

        if st.session_state.get("_gw_picker_synced_id") != gw_sel_id:
            st.session_state["gw_picker"] = label_by_id[gw_sel_id]
            st.session_state["_gw_picker_synced_id"] = gw_sel_id

        sel_pick = st.selectbox(
            "Choose an area to check its wells",
            list(id_by_label.keys()),
            key="gw_picker",
        )
        picked_id = id_by_label[sel_pick]
        if picked_id != gw_sel_id:
            st.session_state["gw_sel_id"] = picked_id
            st.session_state["_gw_picker_synced_id"] = picked_id
            st.rerun()

        srow = df[df["HYBAS_ID"] == gw_sel_id].iloc[0]
        c_code = str(srow.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
        g_lbl, g_col, g_desc = GW_PLAIN_MAP.get(c_code, (c_code, PALETTE["slate"], ""))
        cg_tot = int(srow.get("cgwb_monitoring_well_count", 0) or 0)
        gs_tot = int(srow.get("gsda_monitoring_well_count", 0) or 0)
        tot_st = int(srow.get("total_monitoring_well_count", 0) or 0)
        c_tr = int(srow.get("cgwb_trend_well_count", 0) or 0)
        c_sh = int(srow.get("cgwb_short_record_well_count", 0) or 0)
        g_tr = int(srow.get("gsda_trend_well_count", 0) or 0)
        g_sh = int(srow.get("gsda_short_record_well_count", 0) or 0)
        c_med = srow.get("cgwb_trend_median_m_yr")
        g_med = srow.get("gsda_trend_median_m_yr")

        cov_raw = str(srow.get("monitoring_coverage_tier", "No monitoring"))
        cov_plain = _COV_PLAIN_LABELS.get(cov_raw, cov_raw)

        with st.container(border=True):
            st.markdown(
                f'<div class="jd-block-kicker">Selected Area Wells</div>'
                f'<div style="font-size:17px;font-weight:800;color:{PALETTE["text_primary"]};line-height:1.25;">{escape(str(srow["unique_short_name"]))}</div>'
                f'<div style="font-size:12px;color:{PALETTE["text_secondary"]};margin-bottom:10px;">'
                f'{escape(str(srow["district"]))} District &middot; {escape(cov_plain)}</div>'
                f'<div class="jd-kv-row"><span class="jd-kv-label">Total measuring wells</span><span class="jd-kv-val">{tot_st}</span></div>'
                f'<div class="jd-kv-row"><span class="jd-kv-label">Deep wells (2015–2023)</span><span class="jd-kv-val">{cg_tot} wells ({c_tr} multi-year)</span></div>'
                f'<div class="jd-kv-row"><span class="jd-kv-label">Shallow dug wells (2015–2024)</span><span class="jd-kv-val">{gs_tot} wells ({g_tr} multi-year)</span></div>'
                f'<div style="margin-top:10px;padding-top:8px;border-top:1px solid {PALETTE["border"]};font-size:12.5px;line-height:1.45;">'
                f'<strong style="color:{g_col};">{escape(g_lbl)}</strong><br>'
                f'<span style="color:{PALETTE["text_secondary"]};">{escape(g_desc)}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if tot_st <= 2 and tot_st > 0:
                st.caption("Small sample note: only 1–2 measuring wells cover this area, so water levels may vary locally.")
            elif tot_st == 0:
                st.caption("No measuring wells fall inside this area — check nearby villages before planning recharge work.")
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
            if st.button("Open Catchment Action Plan", type="primary", use_container_width=True, key="gw_open_ws"):
                open_watershed_fn(gw_sel_id)

    # B. Plain-language Statewide Breakdown
    st.markdown(
        '<div class="jd-sec-head">How consistent are well records across all 518 catchments?</div>',
        unsafe_allow_html=True,
    )
    order_codes = [
        "CONCORDANT_NON_DEPLETING",
        "SINGLE_WELL_OR_SPARSE",
        "AGENCY_DEPTH_CONFLICT",
        "UNMONITORED_OR_NO_TREND",
        "CONCORDANT_DEPLETING",
    ]
    sum_rows = []
    for code in order_codes:
        cnt = int(counts.get(code, 0))
        lbl, col_hex, desc = GW_PLAIN_MAP[code]
        sum_rows.append(
            {
                "Category": lbl,
                "Count": cnt,
                "Text": f"{cnt} ({cnt / n_total * 100:.1f}%)",
                "Color": col_hex,
                "Meaning": desc,
            }
        )
    sum_df = pd.DataFrame(sum_rows)
    fig_sum = px.bar(
        sum_df,
        y="Category",
        x="Count",
        orientation="h",
        text="Text",
        color="Category",
        color_discrete_map={r["Category"]: r["Color"] for _, r in sum_df.iterrows()},
        custom_data=["Meaning"],
    )
    fig_sum.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>Areas: %{text}<br>%{customdata[0]}<extra></extra>",
    )
    style_plotly(fig_sum, title="Water-level picture across Maharashtra's 518 planning areas", height=270)
    fig_sum.update_layout(
        showlegend=False,
        xaxis=dict(title="Number of areas", range=[0, max(sum_df["Count"].max() * 1.24, 230)]),
        yaxis=dict(title="", autorange="reversed"),
        margin=dict(l=10, r=60, t=42, b=28),
    )
    st.plotly_chart(fig_sum, use_container_width=True, theme=None)
    st.caption(
        "Each area is placed in one group without blending deep borewells and shallow dug wells together. "
        "62 areas lack a 5-year record (59 have no measuring wells and 3 have only short records)."
    )

    # C. Deep Government Wells vs Shallow Village Dug Wells (Separate Plain Cards)
    st.markdown(
        '<div class="jd-sec-head">Why deep borewells and shallow village wells are shown separately</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="jd-section-sub">Deep observation wells and shallow open dug wells tap different rock depths and react at different speeds to rain and pumping, so they are never averaged together.</div>',
        unsafe_allow_html=True,
    )

    cg_basins_mapped = int((df["cgwb_monitoring_well_count"] > 0).sum())
    cg_basins_trend = int(df["cgwb_trend_median_m_yr"].notna().sum())
    gs_basins_mapped = int((df["gsda_monitoring_well_count"] > 0).sum())
    gs_basins_trend = int(df["gsda_trend_median_m_yr"].notna().sum())

    ag1, ag2 = st.columns(2, gap="medium")
    with ag1:
        st.markdown(
            f'<div class="jd-agency-card" style="border-top-color:{PALETTE["cgwb_blue"]};">'
            f'<div style="font-size:15px;font-weight:800;color:{PALETTE["cgwb_blue"]};">Deep Government Wells (2015–2023)</div>'
            f'<div style="font-size:12px;color:{PALETTE["text_secondary"]};margin-bottom:8px;">Deep borewell observation network tracking deeper water tables</div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Maharashtra coverage</span><span class="jd-kv-val">{cg_basins_mapped} of {n_total} areas ({cg_basins_trend} multi-year)</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Selected area wells</span><span class="jd-kv-val">{cg_tot} mapped ({c_tr} 5+ yr, {c_sh} short)</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Selected area change</span><span class="jd-kv-val">{escape(format_trend_plain(c_med))}</span></div>'
            f'<div style="font-size:11.5px;color:{PALETTE["text_secondary"]};margin-top:8px;">'
            f'Note: Records run up to 2023; 20 mapped areas still have fewer than 5 continuous years of data.'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with ag2:
        st.markdown(
            f'<div class="jd-agency-card" style="border-top-color:{PALETTE["gsda_teal"]};">'
            f'<div style="font-size:15px;font-weight:800;color:{PALETTE["gsda_teal"]};">Shallow Village Dug Wells (2015–2024)</div>'
            f'<div style="font-size:12px;color:{PALETTE["text_secondary"]};margin-bottom:8px;">Village open dug wells near the surface that respond quickly to rainfall</div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Maharashtra coverage</span><span class="jd-kv-val">{gs_basins_mapped} of {n_total} areas ({gs_basins_trend} multi-year)</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Selected area wells</span><span class="jd-kv-val">{gs_tot} mapped ({g_tr} 5+ yr, {g_sh} short)</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Selected area change</span><span class="jd-kv-val">{escape(format_trend_plain(g_med))}</span></div>'
            f'<div style="font-size:11.5px;color:{PALETTE["text_secondary"]};margin-top:8px;">'
            f'Note: Shallow wells reflect seasonal monsoon recovery as well as local farm pumping.'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    render_notice_box(
        "What well records cannot tell you on their own",
        f"• Missing wells never mean safe water ({n_unmon} areas have zero mapped stations).  "
        "• Sparse stations give only a rough signal for a whole valley.  "
        "• Water-level records show what changed, not whether the cause was pumping, rock type, or dry weather.",
        tone="amber",
    )

    # D. Collapsible Technical & Scientific Details (Scatter diagnostics, 95% CI, N=355/449/456/459, Hirsch–Slack)
    with st.expander("Technical & scientific details (correlations, 95% intervals, agency sources & experimental checks)", expanded=False):
        c_ci_l, c_ci_h = srow.get("cgwb_sen_ci_low_m_yr"), srow.get("cgwb_sen_ci_high_m_yr")
        g_ci_l, g_ci_h = srow.get("gsda_sen_ci_low_m_yr"), srow.get("gsda_sen_ci_high_m_yr")
        ci_c_txt = f"[{float(c_ci_l):+.3f}, {float(c_ci_h):+.3f}] m/yr" if (pd.notna(c_ci_l) and pd.notna(c_ci_h)) else "Not available (<5-year record)"
        ci_g_txt = f"[{float(g_ci_l):+.3f}, {float(g_ci_h):+.3f}] m/yr" if (pd.notna(g_ci_l) and pd.notna(g_ci_h)) else "Not available (<5-year record)"

        st.markdown(
            f"**Selected Area Statistical Intervals (`{escape(str(srow['unique_short_name']))}`, HYBAS `{gw_sel_id}`):**\n"
            f"- **CGWB (Central Ground Water Board, 2015–2023 observation piezometers):** 95% Sen slope confidence interval = `{ci_c_txt}`\n"
            f"- **GSDA (Groundwater Surveys and Development Agency, 2015–2024 dug wells):** 95% Sen slope confidence interval = `{ci_g_txt}`\n\n"
            "**Why 459 Monitored Watersheds Differ from N=355, N=449, and N=456:**\n"
            "- **59 watersheds** have `0` mapped CGWB or GSDA stations.\n"
            "- **459 watersheds** have at least `1` mapped station (`375` with CGWB, `450` with GSDA).\n"
            "- **N = 355 (Phase 6/7 CGWB trend sample):** Basins with CGWB wells having >=5 continuous pre-monsoon years (`2015–2023`). The remaining `104` monitored basins comprise `84` with GSDA stations only and `20` with CGWB records shorter than 5 years.\n"
            "- **N = 449 (Stage 2 GSDA dug-well trend sample):** Basins with GSDA wells having >=5 continuous pre-monsoon years (`2015–2024`).\n"
            "- **N = 456:** Union of basins having >=5-year trend from either CGWB or GSDA (`348` have both)."
        )

        st.markdown("---")
        st.markdown("**Stress vs. Observed Groundwater Trend Explorer (Spearman Rank Diagnostic)**")
        sc_c1, sc_c2 = st.columns(2)
        with sc_c1:
            ag_opt = st.selectbox(
                "Agency series",
                [
                    "GSDA Shallow Dugwells (2015–2024)",
                    "CGWB Observation Wells (2015–2023)",
                    "Combined Baseline Trend (Phase 6/7 CGWB)",
                ],
                key="gw_resp_agency",
            )
        with sc_c2:
            x_opt = st.selectbox(
                "Priority / stress axis",
                ["Watershed priority score (S2 AHP, 0–100)", "Recharge priority score (S4 MAR, 0–100)"],
                key="gw_stress_axis",
            )

        y_col = "gsda_trend_median_m_yr" if "GSDA" in ag_opt else ("cgwb_trend_median_m_yr" if "CGWB Observation" in ag_opt else "gw_depth_trend_median_m_yr")
        x_col = "score_S4_Managed_Aquifer_Recharge" if "S4" in x_opt else "score_S2_AHP_Expert"
        sc_df = df[["HYBAS_ID", "unique_short_name", "district", "tier_key", x_col, y_col, "gw_plain_status"]].dropna(subset=[x_col, y_col]).copy()
        x_med = float(df[x_col].median())

        fig_sc = px.scatter(
            sc_df,
            x=x_col,
            y=y_col,
            color="gw_plain_status",
            color_discrete_map={v[0]: v[1] for v in GW_PLAIN_MAP.values()},
            custom_data=["unique_short_name", "district", "HYBAS_ID", "tier_key"],
        )
        fig_sc.update_traces(
            hovertemplate=(
                "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                "HYBAS_ID: %{customdata[2]} &middot; %{customdata[3]}<br>"
                "Score: %{x:.1f} / 100<br>"
                "Trend: %{y:+.3f} m/yr (+ = deeper)<extra></extra>"
            )
        )
        fig_sc.add_hline(y=0.0, line_dash="dash", line_color=PALETTE["text_secondary"], annotation_text="0 m/yr")
        fig_sc.add_vline(x=x_med, line_dash="dot", line_color=PALETTE["text_muted"], annotation_text=f"Median ({x_med:.1f})")
        style_plotly(fig_sc, title=f"Score vs. groundwater rate ({len(sc_df)} watersheds with >=5-yr records)", height=350)
        fig_sc.update_layout(xaxis_title=x_opt, yaxis_title="Trend (m/yr; + = deeper)", legend_title="")
        st.plotly_chart(fig_sc, use_container_width=True, theme=None)

        rho_val, p_val = spearmanr(sc_df[x_col], sc_df[y_col]) if len(sc_df) >= 3 else (float("nan"), float("nan"))
        st.markdown(
            f"- Evaluated sample: **N = {len(sc_df)}** (`{len(df) - len(sc_df)}` watersheds lacked >=5-year records for this series and are never plotted as zero).\n"
            f"- Spearman rank correlation: `rho = {rho_val:+.4f}`, `p = {p_val:.4f}` (associative only; macro correlation does not isolate borewell pumping from climate/terrain stress).\n\n"
            "**Experimental Sensitivity — Hirsch–Slack (1984) Covariance-Adjusted Seasonal Kendall:**\n"
            "Provided strictly as an exploratory check for intra-year seasonal dependence (VIF); not validated operational findings and never alters tiers."
        )
        if prov_status.get("v3_sk_exp_available"):
            exp_tbl = df[
                [
                    "unique_short_name", "district", "HYBAS_ID",
                    "cgwb_seasonal_kendall_p", "cgwb_sk_p_cov_adjusted_exp", "cgwb_sk_vif_exp", "cgwb_sk_sig_shift_exp",
                    "gsda_seasonal_kendall_p", "gsda_sk_p_cov_adjusted_exp", "gsda_sk_vif_exp", "gsda_sk_sig_shift_exp",
                ]
            ].dropna(subset=["cgwb_sk_p_cov_adjusted_exp", "gsda_sk_p_cov_adjusted_exp"], how="all").head(25)
            st.dataframe(exp_tbl, use_container_width=True, hide_index=True, height=240)
