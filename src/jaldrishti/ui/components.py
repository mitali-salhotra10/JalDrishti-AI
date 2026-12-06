"""Reusable restrained UI components for JalDrishti."""

from __future__ import annotations

from html import escape
from typing import Iterable

import folium
import geopandas as gpd
import pandas as pd
import streamlit as st
from shapely.geometry import Point
from streamlit_folium import st_folium

from jaldrishti.ui.theme import CONFIDENCE_STYLES, PALETTE, TIER_STYLES


def render_brand_bar() -> None:
    """Minimal header line with Maharashtra Pilot scope pill."""
    st.markdown(
        '<div class="jd-top-eyebrow">'
        f'<span style="width:9px;height:9px;border-radius:50%;background:{PALETTE["forest"]};display:inline-block;"></span>'
        f'<span style="font-size:14px;font-weight:700;color:{PALETTE["forest"]};">JalDrishti</span>'
        '<span class="jd-scope-pill">Maharashtra Pilot</span>'
        '</div>',
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<h1 class="jd-page-title">{escape(title)}</h1>'
        f'<p class="jd-page-sub">{escape(subtitle)}</p>',
        unsafe_allow_html=True,
    )


def render_kpi_card(
    col,
    label: str,
    value: str | int,
    helper: str = "",
    accent: str = PALETTE["forest"],
    tooltip: str = "",
) -> None:
    """Render compact, equal-height KPI tile with optional plain tooltip."""
    title_attr = f' title="{escape(tooltip)}"' if tooltip else ""
    col.markdown(
        f'<div class="jd-kpi-card" style="border-top-color:{accent};"{title_attr}>'
        f'<div class="jd-kpi-num" style="color:{accent};">{escape(str(value))}</div>'
        f'<div class="jd-kpi-label">{escape(str(label))}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def status_badge_html(text: str, color: str, bg: str, border: str) -> str:
    return (
        f'<span class="jd-badge" style="color:{color};background:{bg};border-color:{border};">'
        f'{escape(text)}</span>'
    )


def tier_badge_html(tier_key: str) -> str:
    s = TIER_STYLES.get(tier_key, TIER_STYLES["Tier 3"])
    return status_badge_html(s["label"], s["color"], s["bg"], s["border"])


def confidence_badge_html(conf_key: str) -> str:
    s = CONFIDENCE_STYLES.get(conf_key, CONFIDENCE_STYLES["Low"])
    return status_badge_html(s["label"], s["color"], s["bg"], s["border"])


def render_notice_box(title: str, body: str, tone: str = "amber") -> None:
    if tone == "red":
        bg, bd, col, hd = PALETTE["red_bg"], PALETTE["red_border"], PALETTE["red"], "#6E2B26"
    elif tone == "sage":
        bg, bd, col, hd = PALETTE["sage_soft"], "#C2D9C9", PALETTE["forest"], PALETTE["forest_dark"]
    else:
        bg, bd, col, hd = PALETTE["amber_bg"], PALETTE["amber_border"], PALETTE["amber"], "#6B4B19"

    st.markdown(
        f'<div class="jd-callout" style="background:{bg};border-color:{bd};border-left-color:{col};">'
        f'<div class="jd-callout-title" style="color:{hd};">{escape(title)}</div>'
        f'<div style="color:{PALETTE["text_primary"]};">{escape(body)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_inline_legend(items: Iterable[tuple[str, str]]) -> None:
    swatches = "".join(
        f'<span class="jd-legend-item"><span class="jd-swatch" style="background:{c};"></span>{escape(lbl)}</span>'
        for c, lbl in items
    )
    st.markdown(f'<div class="jd-legend-inline">{swatches}</div>', unsafe_allow_html=True)


def render_legend(title: str, items: Iterable[tuple[str, str]]) -> None:
    swatches = "".join(
        f'<div class="jd-legend-item"><span class="jd-swatch" style="background:{c};"></span>{escape(lbl)}</div>'
        for c, lbl in items
    )
    st.markdown(
        f'<div class="jd-legend-bar"><strong>{escape(title)}</strong>'
        f'<div class="jd-legend-items">{swatches}</div></div>',
        unsafe_allow_html=True,
    )


def render_watershed_map(
    gdf_plot: gpd.GeoDataFrame,
    color_mode: str,
    selected_id: int | None = None,
    gdf_districts: gpd.GeoDataFrame | None = None,
    show_districts: bool = False,
    auto_zoom: bool = False,
    height: int = 500,
    map_key: str = "jd_map",
) -> int | None:
    """Render an interactive Folium map and return clicked HYBAS_ID if any."""
    if gdf_plot.empty:
        st.info("No watersheds match the current selection.")
        return None

    if auto_zoom and selected_id is not None and selected_id in gdf_plot["HYBAS_ID"].values:
        b = gdf_plot[gdf_plot["HYBAS_ID"] == selected_id].geometry.iloc[0].bounds
        m = folium.Map(
            location=[(b[1] + b[3]) / 2.0, (b[0] + b[2]) / 2.0],
            zoom_start=10,
            tiles="OpenStreetMap",
            scrollWheelZoom=False,
        )
    else:
        m = folium.Map(
            location=[19.05, 76.7],
            zoom_start=6,
            zoom_snap=0.25,
            tiles="OpenStreetMap",
            scrollWheelZoom=False,
        )
        minx, miny, maxx, maxy = gdf_plot.total_bounds
        m.fit_bounds([[float(miny), float(minx)], [float(maxy), float(maxx)]], padding=(10, 10))

    cols = [
        "HYBAS_ID", "display_area_name", "unique_area_label", "district",
        "rank_median_planning", "display_rank", "tier_key", "plain_tier_label",
        "gw_plain_status", "monitoring_coverage_tier", "total_monitoring_well_count",
        "geometry",
    ]
    gdf_s = gdf_plot[[c for c in cols if c in gdf_plot.columns]].copy()
    gdf_s["geometry"] = gdf_s["geometry"].simplify(0.008)
    rank_col = "display_rank" if "display_rank" in gdf_s.columns else "rank_median_planning"
    gdf_s["rank_lbl"] = gdf_s[rank_col].apply(lambda x: f"#{int(x)} of 518")
    gdf_s["wells_lbl"] = gdf_s["total_monitoring_well_count"].apply(lambda x: f"{int(x or 0)} wells")
    cov_plain_map = {
        "Monitoring available": "Wells tracked",
        "Limited monitoring": "Few wells tracked",
        "No monitoring": "No wells measured",
    }
    if "monitoring_coverage_tier" in gdf_s.columns:
        gdf_s["cov_lbl"] = gdf_s["monitoring_coverage_tier"].map(lambda c: cov_plain_map.get(str(c), str(c)))
    else:
        gdf_s["cov_lbl"] = "Unknown"
    area_field = "unique_area_label" if "unique_area_label" in gdf_s.columns else "display_area_name"
    tier_field = "plain_tier_label" if "plain_tier_label" in gdf_s.columns else "tier_key"

    def style_fn(feat):
        p = feat["properties"]
        hid = p.get("HYBAS_ID")
        is_sel = selected_id is not None and hid == selected_id
        border_c = "#1A2922" if is_sel else "#6C7871"
        wt = 3.0 if is_sel else 0.65
        fill_op = 0.86 if is_sel else 0.68
        dash = None

        if color_mode == "coverage":
            cov_t = p.get("monitoring_coverage_tier", "No monitoring")
            if cov_t == "Monitoring available":
                fill_c = PALETTE["forest"]
            elif cov_t == "Limited monitoring":
                fill_c = PALETTE["amber"]
            else:
                fill_c = "#D5DBD7"
                dash, fill_op = "4,3", 0.55
        else:
            tk = p.get("tier_key", "Tier 3")
            fill_c = TIER_STYLES.get(tk, TIER_STYLES["Tier 3"])["color"]

        style = {"fillColor": fill_c, "color": border_c, "weight": wt, "fillOpacity": fill_op}
        if dash and not is_sel:
            style["dashArray"] = dash
        return style

    fg = folium.FeatureGroup(name="watersheds")
    if color_mode == "coverage":
        tip_fields = [area_field, "district", "cov_lbl", "wells_lbl"]
        tip_aliases = ["Area:", "District:", "Well tracking:", "Measuring wells:"]
    else:
        tip_fields = [area_field, "district", "rank_lbl", tier_field]
        tip_aliases = ["Area:", "District:", "Need rank:", "Need level:"]

    folium.GeoJson(
        gdf_s,
        tooltip=folium.GeoJsonTooltip(fields=tip_fields, aliases=tip_aliases, sticky=True),
        style_function=style_fn,
    ).add_to(fg)

    if show_districts and gdf_districts is not None and not gdf_districts.empty:
        folium.GeoJson(
            gdf_districts,
            style_function=lambda _: {"fill": False, "color": "#24352D", "weight": 1.3, "opacity": 0.6},
            tooltip=folium.GeoJsonTooltip(fields=["district"], aliases=["District:"]),
        ).add_to(fg)

    map_state = st_folium(
        m,
        feature_group_to_add=fg,
        use_container_width=True,
        height=height,
        returned_objects=["last_object_clicked"],
        key=map_key,
    )

    clicked = map_state.get("last_object_clicked") if map_state else None
    if clicked and isinstance(clicked, dict):
        clat, clng = clicked.get("lat"), clicked.get("lng")
        if clat is not None and clng is not None:
            hit = gdf_plot[gdf_plot.geometry.contains(Point(clng, clat))]
            if not hit.empty:
                return int(hit.iloc[0]["HYBAS_ID"])
    return None


def render_footer(go_about_fn) -> None:
    """Restrained footer strip with small About & Methodology link."""
    st.markdown('<div class="jd-footer"></div>', unsafe_allow_html=True)
    f_l, f_r = st.columns([5, 1.3], vertical_alignment="center")
    with f_l:
        st.markdown(
            f'<span style="font-size:12px;color:{PALETTE["text_muted"]};">JalDrishti &middot; Maharashtra Pilot</span>',
            unsafe_allow_html=True,
        )
    with f_r:
        if st.button("About & Methodology", use_container_width=True, type="secondary", key="footer_about_btn"):
            go_about_fn()
