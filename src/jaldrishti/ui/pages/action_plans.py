"""Page 5 — Catchment Action Plans: Structured 6-section assessment & planning workflow."""

from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Any

import geopandas as gpd
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from jaldrishti.intervention_priority import (
    SPATIAL_RESOLUTION_METADATA,
    THRESHOLD_REGISTRY,
    assess_watershed_interventions,
    format_assessment_report,
)
from jaldrishti.ui.components import (
    confidence_badge_html,
    render_notice_box,
    render_page_header,
    render_watershed_map,
    tier_badge_html,
)
from jaldrishti.ui.data_access import GW_PLAIN_MAP, PILLAR_PLAIN_META, format_trend_plain
from jaldrishti.ui.pdf_export import (
    build_action_plan_report_md,
    build_watershed_profile_pdf,
    generate_field_visit_checklist,
)
from jaldrishti.ui.theme import PALETTE, style_plotly


_INTERVENTION_ORDER = (
    ("check_dam_or_masonry_bund", "Small check dams", "Streamflow slowing & brief storage"),
    ("unlined_farm_pond_or_nala_bund", "Farm ponds & earthen bunds", "On-farm rainwater harvesting"),
    ("percolation_tank_spreading", "Percolation ponds", "Surface soaking to recharge aquifers"),
    ("contour_trench_gully_plug", "Slope trenches & stone plugs", "Hillside runoff retardation & soil trapping"),
    ("subsurface_recharge_shaft", "Deep recharge shafts", "Bypassing surface clay into deeper rock fractures"),
)

_ELIG_UI = {
    "PROVISIONAL": ("Worth investigating (provisional)", PALETTE["forest"], PALETTE["sage_soft"], "#B8D5C2"),
    "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION": ("Not identified at village scale", PALETTE["amber"], PALETTE["amber_bg"], PALETTE["amber_border"]),
    "UNKNOWN": ("Insufficient evidence", PALETTE["amber"], PALETTE["amber_bg"], PALETTE["amber_border"]),
    "FAIL": ("Fails current screening", PALETTE["red"], PALETTE["red_bg"], PALETTE["red_border"]),
}


def _safe_fmt(val: Any, fmt: str = ".1f", suffix: str = "") -> str:
    if val is None or pd.isna(val):
        return "Not recorded"
    return f"{float(val):{fmt}}{suffix}"


def _why_investigate_text(s: dict[str, Any], row: pd.Series) -> str:
    elig = s["regional_screening_eligibility"]
    sid = s["id"]
    if elig == "FAIL":
        fails = [f["condition"] for f in s.get("failed_conditions", [])]
        return "Excluded under regional screening: " + ("; ".join(fails) if fails else "physical or hydrological threshold not met.")
    if elig == "UNKNOWN":
        return "Regional records are incomplete for at least one mandatory gate (such as well trends or border mapping coverage), so suitability cannot be verified without field evidence."
    if elig == "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION":
        return "Village-level slope averages show zero moderate (5–15 deg) slope share, which can mask local hillside gullies; direct walkover or 30 m DEM review is needed before ruling it out."
    # PROVISIONAL rationale per structure based strictly on actual passed indicators
    if sid == "check_dam_or_masonry_bund":
        return "Village soils and runoff conditions meet initial screening for small stream barriers; stream geometry and existing structures remain to be verified locally."
    if sid == "unlined_farm_pond_or_nala_bund":
        return "Gentle terrain with sufficient clay retention is present in village averages, warranting test-pit inspection for pond lining requirements."
    if sid == "percolation_tank_spreading":
        note = " Note: agencies differ on groundwater depth trends, making local aquifer verification essential." if bool(row.get("mar_conflict_flag", False)) else ""
        return "Permeable soil shares, multi-year groundwater decline, and unsaturated depth >3 m align with surface recharge investigation." + note
    if sid == "contour_trench_gully_plug":
        return "Village-level moderate slopes (5–15 deg) and runoff indicate potential for hillside trenches and stone plugs to slow runoff."
    if sid == "subsurface_recharge_shaft":
        return "Clayey surface zones co-occur with multi-year groundwater decline and >3 m unsaturated depth, warranting subsurface fracture and water-quality checks."
    return "Passed initial regional screening conditions pending site checks."


def render_catchment_action_plans(
    df: pd.DataFrame,
    gdf: gpd.GeoDataFrame,
    gdf_dist: gpd.GeoDataFrame,
    prov_status: dict,
    reports_dir: Path,
) -> None:
    """Render Page 5 — Structured 6-part Catchment Action Plan workflow (A–F)."""
    render_page_header(
        "Catchment Action Plans",
        "Structured regional screening, water situation, physical profile, 5-structure intervention assessment, planning summary, and report export for any of the 518 catchments.",
    )

    # Top synchronized Catchment Selector + District filter
    df_sorted = df.sort_values("display_rank")
    dists = sorted([d for d in df["district"].dropna().unique() if d != "Transboundary Area"])

    sel_col1, sel_col2 = st.columns([1.1, 2.7], gap="small")
    with sel_col1:
        f_dist = st.selectbox("Filter catchment list by district", ["All districts"] + dists, key="ap_dist_flt")
    sub_df = df_sorted if f_dist == "All districts" else df_sorted[df_sorted["district"] == f_dist]
    if sub_df.empty:
        sub_df = df_sorted

    ids_avail = sub_df["HYBAS_ID"].astype(int).tolist()
    default_id = int(st.session_state.get("ws_selected_id", ids_avail[0]))
    if default_id not in ids_avail:
        default_id = ids_avail[0]

    label_by_id = {
        int(r["HYBAS_ID"]): f"#{int(r['display_rank'])} · {r['unique_area_label']} (HYBAS {int(r['HYBAS_ID'])})"
        for _, r in sub_df.iterrows()
    }
    id_by_label = {lbl: hid for hid, lbl in label_by_id.items()}

    if st.session_state.get("_ap_synced_id") != default_id or st.session_state.get("ap_picker") not in id_by_label:
        st.session_state["ap_picker"] = label_by_id[default_id]
        st.session_state["_ap_synced_id"] = default_id

    with sel_col2:
        picked_lbl = st.selectbox("Select catchment for detailed Action Plan (1 to 518)", list(id_by_label.keys()), key="ap_picker")
    sel_id = id_by_label[picked_lbl]
    if sel_id != st.session_state.get("ws_selected_id"):
        st.session_state["ws_selected_id"] = sel_id
        st.session_state["_ap_synced_id"] = sel_id
        st.rerun()
    st.session_state["ws_selected_id"] = sel_id

    row = df[df["HYBAS_ID"] == sel_id].iloc[0]
    ip_res = assess_watershed_interventions(row)
    hid = int(row["HYBAS_ID"])

    # ------------------------------------------------------------------
    # A. CATCHMENT PROFILE
    # ------------------------------------------------------------------
    st.markdown('<div class="jd-sec-head">A. Catchment profile</div>', unsafe_allow_html=True)
    prof_l, prof_r = st.columns([1.15, 1.15], gap="large")
    with prof_l:
        clicked = render_watershed_map(
            gdf,
            color_mode="priority",
            selected_id=sel_id,
            gdf_districts=gdf_dist,
            show_districts=True,
            auto_zoom=True,
            height=330,
            map_key=f"ap_map_{sel_id}",
        )
        if clicked is not None and clicked != sel_id:
            st.session_state["ws_selected_id"] = int(clicked)
            st.session_state["_ap_synced_id"] = None
            st.rerun()
    with prof_r:
        sp_cov = ip_res["coverage_and_confidence"]["spatial_polygon_mapping_coverage"]
        tk = str(row["tier_key"])
        ck = str(row["confidence_tier"])
        st.markdown(
            f'<div class="jd-card">'
            f'<div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:6px;margin-bottom:8px;">'
            f'<div><div style="font-size:18px;font-weight:700;color:{PALETTE["text_primary"]};">{escape(str(row["unique_short_name"]))}</div>'
            f'<div style="font-size:12.5px;color:{PALETTE["text_secondary"]};">HYBAS ID <code>{hid}</code> &middot; {escape(str(row["district"]))} District</div></div>'
            f'<div>{tier_badge_html(tk)} {confidence_badge_html(ck)}</div>'
            f'</div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Taluka &amp; Primary Village</span><span class="jd-kv-val">{escape(str(row.get("taluka") or "N/A"))} / {escape(str(row.get("primary_village") or "N/A"))}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Drainage Area</span><span class="jd-kv-val">{float(row.get("sub_area_km2", 0.0) or 0.0):.1f} sq km</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Consensus Priority Rank</span><span class="jd-kv-val">#{int(row["display_rank"])} of 518 (AHP {float(row["score_S2_AHP_Expert"]):.1f} / 100)</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Planning Stability</span><span class="jd-kv-val">{int(row.get("top20pct_count_planning", 0) or 0)} of 5 scenarios in top 20%</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Village Mapping Coverage</span><span class="jd-kv-val">{sp_cov["mapped_pct"]:.1f}% across {sp_cov["n_village_polygons"]} village polygons</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Spatial Unit Caveat</span><span class="jd-kv-val">Catchment boundaries span portions of mapped villages</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        if bool(row.get("border_edge_caveat_flag", False)):
            render_notice_box(
                "Border / partial mapping coverage (<50%)",
                f"Only {float(row.get('village_coverage_pct', 0.0) or 0.0):.1f}% of this catchment overlaps Maharashtra SHRUG village polygons. Interpret area averages cautiously.",
                tone="amber",
            )

    # ------------------------------------------------------------------
    # B. WATER SITUATION
    # ------------------------------------------------------------------
    st.markdown('<div class="jd-sec-head">B. Water situation</div>', unsafe_allow_html=True)
    wat_l, wat_r = st.columns([1.05, 1.25], gap="large")
    with wat_l:
        p_rows = []
        for meta in PILLAR_PLAIN_META:
            pts = float(row.get(meta["contrib_col"], 0.0) or 0.0)
            mx = float(meta["max_pts"])
            p_rows.append({"Pillar": meta["label"], "Score": round(pts, 1), "Max": int(mx), "Share": f"{pts:.1f} / {mx:.0f}"})
        p_df = pd.DataFrame(p_rows)
        fig_p = go.Figure()
        fig_p.add_trace(go.Bar(y=p_df["Pillar"], x=p_df["Max"], orientation="h", marker_color="#EAEDE7", name="Max weight", hoverinfo="skip"))
        fig_p.add_trace(go.Bar(y=p_df["Pillar"], x=p_df["Score"], orientation="h", marker_color=PALETTE["forest"], text=p_df["Share"], textposition="outside", cliponaxis=False, name="Catchment score"))
        style_plotly(fig_p, title="Water stress pillar contributions (AHP total 0–100)", height=225)
        fig_p.update_layout(barmode="overlay", showlegend=False, xaxis=dict(range=[0, 42], title="AHP points"), yaxis=dict(autorange="reversed", title=""), margin=dict(l=8, r=42, t=34, b=24))
        st.plotly_chart(fig_p, use_container_width=True, theme=None)
        st.caption(f"Top stress drivers: {row.get('top_drivers_summary', 'N/A')}")

    with wat_r:
        c_code = str(row.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
        gw_lbl, gw_col, gw_desc = GW_PLAIN_MAP.get(c_code, (c_code, PALETTE["slate"], ""))
        cg_n = int(row.get("cgwb_monitoring_well_count", 0) or 0)
        cg_tr = int(row.get("cgwb_trend_well_count", 0) or 0)
        gs_n = int(row.get("gsda_monitoring_well_count", 0) or 0)
        gs_tr = int(row.get("gsda_trend_well_count", 0) or 0)
        tot_w = int(row.get("total_monitoring_well_count", 0) or 0)
        cg_b = row.get("cgwb_trend_median_m_yr")
        gs_b = row.get("gsda_trend_median_m_yr")
        cg_ci_l, cg_ci_h = row.get("cgwb_sen_ci_low_m_yr"), row.get("cgwb_sen_ci_high_m_yr")
        gs_ci_l, gs_ci_h = row.get("gsda_sen_ci_low_m_yr"), row.get("gsda_sen_ci_high_m_yr")
        cg_ci_s = f" (95% CI {float(cg_ci_l):+.3f} to {float(cg_ci_h):+.3f})" if (pd.notna(cg_ci_l) and pd.notna(cg_ci_h)) else ""
        gs_ci_s = f" (95% CI {float(gs_ci_l):+.3f} to {float(gs_ci_h):+.3f})" if (pd.notna(gs_ci_l) and pd.notna(gs_ci_h)) else ""
        vad = ip_res["groundwater_assessment"]["physical_vadose_suitability_shallow"]
        vad_txt = f"{vad.get('status', 'UNKNOWN')} — {vad.get('observed', '')}" if vad.get("observed") else str(vad.get("status", "UNKNOWN"))

        st.markdown(
            f'<div class="jd-card">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">'
            f'<strong style="color:{gw_col};font-size:14px;">{escape(gw_lbl)}</strong>'
            f'<span class="jd-badge" style="color:{PALETTE["text_primary"]};background:{PALETTE["slate_bg"]};border-color:{PALETTE["border"]};">{escape(str(row.get("monitoring_coverage_tier", "")))}</span>'
            f'</div>'
            f'<div style="font-size:12.5px;color:{PALETTE["text_secondary"]};margin-bottom:8px;">{escape(gw_desc)}</div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">CGWB piezometers (2015–2023)</span><span class="jd-kv-val">{cg_n} wells ({cg_tr} 5+ yr) &middot; {escape(format_trend_plain(cg_b))}{escape(cg_ci_s)}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">GSDA shallow dug wells (2015–2024)</span><span class="jd-kv-val">{gs_n} wells ({gs_tr} 5+ yr) &middot; {escape(format_trend_plain(gs_b))}{escape(gs_ci_s)}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Total stations &amp; density</span><span class="jd-kv-val">{tot_w} wells across {float(row.get("sub_area_km2", 0.0) or 0.0):.0f} sq km</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Post-monsoon vadose space</span><span class="jd-kv-val">{escape(str(vad_txt))}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Data gaps</span><span class="jd-kv-val">{"Zero stations — gap" if tot_w == 0 else ("Sparse (<2 trend wells)" if (cg_tr + gs_tr) < 2 else "Structure audit pending MRSAC access")}</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # ------------------------------------------------------------------
    # C. PHYSICAL CHARACTERISTICS
    # ------------------------------------------------------------------
    st.markdown('<div class="jd-sec-head">C. Physical characteristics</div>', unsafe_allow_html=True)
    phys_l, phys_r = st.columns(2, gap="large")
    with phys_l:
        st.markdown(
            f'<div class="jd-card">'
            f'<div class="jd-block-kicker">Soil &amp; Topographic Profile</div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Topsoil sand (0–5 cm)</span><span class="jd-kv-val">{_safe_fmt(row.get("village_sand_0_5cm_g_kg"), ".0f", " g/kg")}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Topsoil clay (0–5 cm)</span><span class="jd-kv-val">{_safe_fmt(row.get("village_clay_0_5cm_g_kg"), ".0f", " g/kg")}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Topsoil silt (0–5 cm)</span><span class="jd-kv-val">{_safe_fmt(row.get("village_silt_0_5cm_g_kg"), ".0f", " g/kg")}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Texture infiltration proxy</span><span class="jd-kv-val">{_safe_fmt(row.get("village_infiltration_proxy"), ".3f", " (dimensionless texture ratio)")}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Soil missing fraction</span><span class="jd-kv-val">{_safe_fmt(row.get("soil_missing_area_pct"), ".1f", "%")}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Mean terrain slope</span><span class="jd-kv-val">{_safe_fmt(row.get("village_slope_mean_deg"), ".2f", " deg")} (Elev. {_safe_fmt(row.get("village_elevation_mean_m"), ".0f", " m")})</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Slope distribution</span><span class="jd-kv-val">Flat 0–5 deg: {_safe_fmt(row.get("gentle_slope_0_5_pct"))}% | Mod 5–15 deg: {_safe_fmt(row.get("moderate_slope_5_15_pct"))}% | Steep &gt;15 deg: {_safe_fmt(row.get("steep_exclusion_gt15_pct"))}%</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with phys_r:
        st.markdown(
            f'<div class="jd-card">'
            f'<div class="jd-block-kicker">Land Cover, Climate &amp; Runoff</div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Cropland share</span><span class="jd-kv-val">{_safe_fmt(row.get("village_cropland_pct"), ".1f", "%")}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Natural vegetation share</span><span class="jd-kv-val">{_safe_fmt(row.get("village_natural_veg_pct"), ".1f", "%")}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Built-up cover</span><span class="jd-kv-val">{_safe_fmt(row.get("village_built_up_pct"), ".1f", "%")}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Mean annual runoff</span><span class="jd-kv-val">{_safe_fmt(row.get("run_mm_syr"), ".1f", " mm/yr")}</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Baseline rainfall &amp; variability</span><span class="jd-kv-val">{_safe_fmt(row.get("village_rainfall_baseline_mean_mm"), ".0f", " mm/yr")} (CV {_safe_fmt(row.get("village_rainfall_cv_pct"), ".1f", "%")})</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Historical drought frequency</span><span class="jd-kv-val">{_safe_fmt(row.get("village_drought_frequency_pct"), ".1f", "%")} ({int(row.get("village_drought_years_count", 0) or 0)} drought yrs)</span></div>'
            f'<div class="jd-kv-row"><span class="jd-kv-label">Village spatial coverage</span><span class="jd-kv-val">{_safe_fmt(row.get("village_coverage_pct"), ".1f", "%")} ({"Adequate" if float(row.get("village_coverage_pct", 0.0) or 0.0) >= 50.0 else "Partial (<50%)"})</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # ------------------------------------------------------------------
    # D. INTERVENTION ASSESSMENT (ALL 5 TYPES VIA ENGINE)
    # ------------------------------------------------------------------
    st.markdown('<div class="jd-sec-head">D. Intervention assessment</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="jd-sec-sub">Evaluated using the Version 1 Intervention Priority Engine across all five conservation structure types. Regional screening checks suitability patterns only and never replaces field engineering inspection.</div>',
        unsafe_allow_html=True,
    )

    by_id = {s["id"]: s for s in ip_res["interventions"]}

    # Compact 5-row comparison overview table
    tbl_rows = []
    for sid, title, pathway in _INTERVENTION_ORDER:
        s = by_id[sid]
        elig_lbl = _ELIG_UI.get(s["regional_screening_eligibility"], (s["regional_screening_eligibility"],))[0]
        ext_txt = (
            f"{float(s.get('suitable_village_area_pct', 0.0) or 0.0):.1f}% ({float(s.get('suitable_village_area_km2', 0.0) or 0.0):.1f} sq km)"
            if sid != "subsurface_recharge_shaft"
            else f"{float(s.get('clay_cap_area_pct', row.get('mar_clay_cap_pct', 0.0)) or 0.0):.1f}% clay-cap zone"
        )
        tbl_rows.append(
            {
                "Intervention": title,
                "Pathway": pathway,
                "Screening Outcome": elig_lbl,
                "Spatial Extent": ext_txt,
                "Priority Status": s["actual_intervention_priority"],
            }
        )
    st.dataframe(pd.DataFrame(tbl_rows), use_container_width=True, hide_index=True)

    # Structured detail assessment for each of the 5 intervention types
    for sid, title, pathway in _INTERVENTION_ORDER:
        s = by_id[sid]
        elig_code = s["regional_screening_eligibility"]
        elig_lbl, ecol, ebg, ebd = _ELIG_UI.get(elig_code, (elig_code, PALETTE["slate"], PALETTE["slate_bg"], PALETTE["border"]))
        sup_list = [f"{g.get('label', g.get('gate_id', ''))} ({g.get('observed', '')})" for g in s.get("gates", []) if g.get("status") == "PASS"]
        sup_txt = "; ".join(sup_list) if sup_list else "No supporting gates confirmed at regional resolution."
        unk_list = [u["condition"] for u in s.get("unknown_conditions", [])]
        unk_txt = "; ".join(unk_list) if unk_list else "None logged."
        first_chk = "; ".join(s.get("required_field_evidence", [])[:2]) or "On-site physical inspection required."
        ext_desc = (
            f"{float(s.get('suitable_village_area_pct', 0.0) or 0.0):.1f}% of mapped area ({float(s.get('suitable_village_area_km2', 0.0) or 0.0):.1f} sq km)"
            if sid != "subsurface_recharge_shaft"
            else f"Evaluated across clayey zone ({float(row.get('mar_clay_cap_pct', 0.0) or 0.0):.1f}% of mapped area) where shallow soaking is constrained"
        )
        why_txt = _why_investigate_text(s, row)

        st.markdown(
            f'<div class="jd-card" style="margin-bottom:8px;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:6px;">'
            f'<div><strong style="font-size:14.5px;color:{PALETTE["text_primary"]};">{escape(title)}</strong> '
            f'<span style="font-size:12px;color:{PALETTE["text_secondary"]};">&middot; {escape(pathway)}</span></div>'
            f'<span class="jd-badge" style="color:{ecol};background:{ebg};border-color:{ebd};">{escape(elig_lbl)}</span>'
            f'</div>'
            f'<div style="font-size:12.5px;color:{PALETTE["text_primary"]};line-height:1.5;">'
            f'<strong>Spatial extent:</strong> {escape(ext_desc)}<br>'
            f'<strong>Supporting evidence:</strong> {escape(sup_txt)}<br>'
            f'<strong>Why investigate / rationale:</strong> {escape(why_txt)}<br>'
            f'<strong>Missing evidence:</strong> {escape(unk_txt)}<br>'
            f'<span style="color:{PALETTE["forest_dark"]};"><strong>First field investigation:</strong> {escape(first_chk)}</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # ------------------------------------------------------------------
    # E. CATCHMENT PLANNING SUMMARY
    # ------------------------------------------------------------------
    st.markdown('<div class="jd-sec-head">E. Catchment planning summary</div>', unsafe_allow_html=True)
    investigate_opts = [t for sid, t, _ in _INTERVENTION_ORDER if by_id[sid]["regional_screening_eligibility"] == "PROVISIONAL"]
    insufficient_opts = [
        t for sid, t, _ in _INTERVENTION_ORDER
        if by_id[sid]["regional_screening_eligibility"] in ("UNKNOWN", "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION")
    ]
    failed_opts = [t for sid, t, _ in _INTERVENTION_ORDER if by_id[sid]["regional_screening_eligibility"] == "FAIL"]

    s1, s2, s3 = st.columns(3, gap="small")
    with s1:
        st.markdown(
            f'<div class="jd-card" style="border-top:3px solid {PALETTE["forest"]};">'
            f'<div class="jd-block-kicker">Worth investigating ({len(investigate_opts)})</div>'
            f'<div style="font-size:13px;color:{PALETTE["text_primary"]};line-height:1.45;">'
            + ("<br>".join(f"&bull; {escape(x)}" for x in investigate_opts) if investigate_opts else "None confirmed regionally")
            + "</div></div>",
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f'<div class="jd-card" style="border-top:3px solid {PALETTE["amber"]};">'
            f'<div class="jd-block-kicker">Insufficient evidence / scale ({len(insufficient_opts)})</div>'
            f'<div style="font-size:13px;color:{PALETTE["text_primary"]};line-height:1.45;">'
            + ("<br>".join(f"&bull; {escape(x)}" for x in insufficient_opts) if insufficient_opts else "None")
            + "</div></div>",
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f'<div class="jd-card" style="border-top:3px solid {PALETTE["red"]};">'
            f'<div class="jd-block-kicker">Fails current screening ({len(failed_opts)})</div>'
            f'<div style="font-size:13px;color:{PALETTE["text_primary"]};line-height:1.45;">'
            + ("<br>".join(f"&bull; {escape(x)}" for x in failed_opts) if failed_opts else "None")
            + "</div></div>",
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    indet_reason = ip_res.get(
        "overall_summary",
        "Regional soil, climate, and groundwater averages cannot measure local site hydrological yields, existing built structures, or underground rock storativity.",
    )
    render_notice_box(
        f"Why options cannot be ranked yet ({ip_res.get('overall_priority_status', 'INDETERMINATE')})",
        f"{indet_reason} Existing built infrastructure cannot be audited digitally ({row.get('inventory_status', 'INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS')}); "
        "no construction specifications, capacities, costs, or exact structure coordinates are generated at regional screening scale.",
        tone="amber",
    )

    st.markdown(
        "**Practical next steps for a field team:**\n"
        "1. Walk streams and village commons to inventory existing check dams, percolation tanks, and farm ponds (`ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE`).\n"
        "2. Conduct site-specific physical checks required by eligible structures (stream cross-sections and hard-rock cutoff inspection for check dams; 1.5–3.0 m clay test pits for farm ponds; double-ring infiltration tests and local well surveys for percolation ponds; 30 m terrain walkover for hillside slopes; VES resistivity soundings and water-quality EC/Nitrate/Fluoride tests for recharge shafts).\n"
        "3. Re-evaluate structure selection only after collecting field yield, siltation, and community land-tenure inputs."
    )

    # ------------------------------------------------------------------
    # F. REPORT EXPORT
    # ------------------------------------------------------------------
    st.markdown('<div class="jd-sec-head">F. Report export</div>', unsafe_allow_html=True)
    ex1, ex2, ex3, ex4 = st.columns(4, gap="small")
    with ex1:
        st.download_button(
            "Download Action Plan (.md)",
            data=build_action_plan_report_md(row, ip_res),
            file_name=f"Action_Plan_{hid}.md",
            mime="text/markdown",
            use_container_width=True,
            key=f"ap_dl_md_{hid}",
        )
    with ex2:
        st.download_button(
            "Download PDF Summary (.pdf)",
            data=build_watershed_profile_pdf(row, prov_status),
            file_name=f"Catchment_Profile_{hid}.pdf",
            mime="application/pdf",
            use_container_width=True,
            key=f"ap_dl_pdf_{hid}",
        )
    with ex3:
        st.download_button(
            "Field Visit Checklist (.md)",
            data=generate_field_visit_checklist(row),
            file_name=f"Field_Checklist_{hid}.md",
            mime="text/markdown",
            use_container_width=True,
            key=f"ap_dl_chk_{hid}",
        )
    with ex4:
        single_csv = pd.DataFrame([row.to_dict()]).to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Catchment Data (.csv)",
            data=single_csv,
            file_name=f"Catchment_Data_{hid}.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"ap_dl_csv_{hid}",
        )

    mar_p = reports_dir / "mar_category_a" / f"DPR_MAR_HYBAS_{hid}.md"
    swh_p = reports_dir / "swh_category_a" / f"DPR_SWH_HYBAS_{hid}.md"
    if mar_p.exists() or swh_p.exists():
        d1, d2 = st.columns(2, gap="small")
        with d1:
            if mar_p.exists():
                st.download_button("Phase 7 MAR Screening Brief (.md)", data=mar_p.read_text(encoding="utf-8"), file_name=mar_p.name, mime="text/markdown", use_container_width=True, key=f"ap_mar_dpr_{hid}")
        with d2:
            if swh_p.exists():
                st.download_button("Phase 7 SWH Screening Brief (.md)", data=swh_p.read_text(encoding="utf-8"), file_name=swh_p.name, mime="text/markdown", use_container_width=True, key=f"ap_swh_dpr_{hid}")

    with st.expander("Scientific thresholds, spatial scale metadata & raw assessment trace", expanded=False):
        st.markdown(f"**Spatial Unit Definition:** {SPATIAL_RESOLUTION_METADATA['spatial_unit_definition']} {SPATIAL_RESOLUTION_METADATA['scale_distinction']}")
        reg_df = pd.DataFrame(
            [
                {
                    "Parameter": t["parameter"],
                    "Cutoff": t["cutoff"],
                    "Unit": str(t["unit"]),
                    "Calibration Status": t["calibration_status"],
                    "Source": t["source"],
                }
                for t in THRESHOLD_REGISTRY.values()
            ]
        )
        st.dataframe(reg_df, use_container_width=True, hide_index=True)
        st.text(format_assessment_report(ip_res))
