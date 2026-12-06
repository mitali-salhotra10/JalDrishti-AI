"""JalDrishti — Watershed Planning & Decision-Support Platform (Maharashtra Pilot)."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from jaldrishti.ui.components import render_brand_bar, render_footer
from jaldrishti.ui.data_access import load_dashboard_data, load_runtime_provenance_cached
from jaldrishti.ui.pages.action_plans import render_catchment_action_plans
from jaldrishti.ui.pages.groundwater import render_groundwater_evidence
from jaldrishti.ui.pages.methodology import render_about_methodology
from jaldrishti.ui.pages.overview import render_overview
from jaldrishti.ui.pages.results import render_results_downloads
from jaldrishti.ui.pages.watersheds import render_watersheds
from jaldrishti.ui.pdf_export import generate_field_visit_checklist
from jaldrishti.ui.theme import PALETTE, inject_design_system

REPORTS_DIR = BASE_DIR / "reports" / "dpr_screening_sheets"

PRIMARY_PAGES = [
    "Home",
    "Explore Catchments",
    "Groundwater Assessment",
    "Results & Downloads",
    "Catchment Action Plans",
]
ALL_PAGES = PRIMARY_PAGES + ["About & Methodology"]

# Preserved governance policy flags (plain summary shown in UI; full IDs documented in About & Methodology)
STATUTORY_NOTICE_CODES = (
    "STATUTORY PLANNING NOTICE",
    "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS",
    "ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE",
)

st.set_page_config(
    page_title="JalDrishti — Maharashtra Pilot",
    page_icon="https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Drop.svg/32px-Drop.svg.png",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_all_data():
    """Backward-compatible accessor returning (df_master, gdf_merged) for downstream tests."""
    df, gdf_merged, _ = load_dashboard_data(BASE_DIR)
    return df, gdf_merged


def load_runtime_provenance() -> dict:
    """Backward-compatible provenance summary accessor."""
    return load_runtime_provenance_cached(BASE_DIR)


def _go_page(page: str) -> None:
    st.session_state["active_page"] = page
    st.rerun()


def _open_action_plan(hybas_id: int) -> None:
    st.session_state["ws_selected_id"] = int(hybas_id)
    st.session_state["ov_sel_id"] = int(hybas_id)
    st.session_state["_ap_synced_id"] = None
    st.session_state["active_page"] = "Catchment Action Plans"
    st.rerun()


def main() -> None:
    inject_design_system()

    with st.spinner("Loading Maharashtra watershed data..."):
        try:
            df, gdf_merged, gdf_dist = load_dashboard_data(BASE_DIR)
            prov_status = load_runtime_provenance_cached(BASE_DIR)
        except Exception as exc:
            st.error(f"Unable to load watershed datasets: {exc}")
            st.stop()

    if st.session_state.get("active_page") not in ALL_PAGES:
        st.session_state["active_page"] = "Home"
    active_page = st.session_state["active_page"]

    # Clean fixed left sidebar: strictly the 5 primary navigation items
    with st.sidebar:
        st.markdown(
            f'<div style="padding-bottom:0.75rem;margin-bottom:0.85rem;border-bottom:1px solid {PALETTE["border"]};">'
            f'<div style="font-size:18px;font-weight:700;color:{PALETTE["forest"]};letter-spacing:-0.02em;">JalDrishti</div>'
            f'<div style="font-size:11px;font-weight:600;color:{PALETTE["text_secondary"]};margin-top:2px;">Maharashtra Pilot</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        for p_name in PRIMARY_PAGES:
            btn_key = f"nav_btn_{p_name.lower().replace(' ', '_').replace('&', '').replace('__', '_')}"
            if st.button(
                p_name,
                use_container_width=True,
                type="primary" if active_page == p_name else "secondary",
                key=btn_key,
            ):
                _go_page(p_name)

    render_brand_bar()

    if active_page == "Home":
        render_overview(
            df,
            gdf_merged,
            gdf_dist,
            open_action_plan_fn=_open_action_plan,
            go_page_fn=_go_page,
        )
    elif active_page == "Explore Catchments":
        render_watersheds(
            df,
            gdf_merged,
            gdf_dist,
            open_action_plan_fn=_open_action_plan,
        )
    elif active_page == "Groundwater Assessment":
        render_groundwater_evidence(
            df,
            gdf_merged,
            gdf_dist,
            prov_status=prov_status,
            open_watershed_fn=_open_action_plan,
        )
    elif active_page == "Results & Downloads":
        render_results_downloads(df, open_action_plan_fn=_open_action_plan)
    elif active_page == "Catchment Action Plans":
        render_catchment_action_plans(
            df,
            gdf_merged,
            gdf_dist,
            prov_status=prov_status,
            reports_dir=REPORTS_DIR,
        )
    else:
        render_about_methodology(df, prov_status=prov_status, project_root=BASE_DIR)

    render_footer(go_about_fn=lambda: _go_page("About & Methodology"))


if __name__ == "__main__":
    main()


__all__ = [
    "generate_field_visit_checklist",
    "load_all_data",
    "load_runtime_provenance",
    "main",
]
