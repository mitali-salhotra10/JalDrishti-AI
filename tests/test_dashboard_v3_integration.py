"""Tests for Stage 5 Option B dashboard v3 analytics & provenance integration."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from jaldrishti.dashboard_v3_data import (
    compute_soil_mass_balance_stats,
    load_provenance_status,
    merge_v3_analytics,
)
from jaldrishti.provenance import verify_locked_baselines


def test_merge_v3_analytics_populates_dual_agency_and_sk_experimental():
    """Verify v3 GW + experimental HS-1984 SK metrics join cleanly without changing MAR/SWH."""
    df_p7 = pd.read_csv(ROOT / "data/processed/jaldrishti_phase7_evidence_assessment.csv")
    enriched, flags = merge_v3_analytics(df_p7, project_root=ROOT)

    assert flags["v3_gw_available"] is True
    assert flags["v3_sk_exp_available"] is True
    assert len(enriched) == 518
    assert int(enriched["has_valid_premonsoon_trend_v3"].sum()) == 456
    assert int(enriched["mar_conflict_flag"].sum()) == 8
    assert (
        enriched["provisional_action_category_MAR"] == df_p7["provisional_action_category_MAR"]
    ).all()
    assert (
        enriched["provisional_action_category_SWH"] == df_p7["provisional_action_category_SWH"]
    ).all()
    assert int(enriched["cgwb_sk_p_cov_adjusted_exp"].notna().sum()) == 355
    assert int(enriched["gsda_sk_p_cov_adjusted_exp"].notna().sum()) == 449


def test_merge_v3_analytics_graceful_fallback_when_files_absent(tmp_path: Path):
    """Ensure clean fallback columns when optional v3 directory does not exist."""
    df_p7 = pd.read_csv(ROOT / "data/processed/jaldrishti_phase7_evidence_assessment.csv")
    enriched, flags = merge_v3_analytics(df_p7, project_root=tmp_path)

    assert flags["v3_gw_available"] is False
    assert flags["v3_sk_exp_available"] is False
    assert len(enriched) == 518
    assert (enriched["conflict_class"] == "UNAVAILABLE_V3_FALLBACK").all()
    assert (enriched["mar_conflict_flag"] == False).all()
    assert enriched["gsda_trend_median_m_yr"].isna().all()
    assert enriched["cgwb_well_depth_median_m"].isna().all()
    assert enriched["cgwb_sk_p_cov_adjusted_exp"].isna().all()


def test_provenance_status_and_soil_mass_balance(tmp_path: Path):
    """Verify registry status summary and graceful fallback when registry missing."""
    prov = load_provenance_status(project_root=ROOT)
    assert prov["registry_available"] is True
    assert prov["baselines_all_pass"] is True
    assert prov["locked_asset_count"] == 4
    assert prov["raw_source_count"] >= 14
    assert prov["processed_asset_count"] >= 21

    prov_missing = load_provenance_status(project_root=tmp_path)
    assert prov_missing["registry_available"] is False
    assert prov_missing["baselines_all_pass"] is False

    df_v2 = pd.read_csv(ROOT / "data/processed/jaldrishti_watersheds_with_village_indicators_v2.csv")
    mb = compute_soil_mass_balance_stats(df_v2)
    assert mb["valid_count"] == 517
    assert mb["pass_count"] == mb["valid_count"]
    assert mb["max_abs_err_g_kg"] <= 1.0

    for res in verify_locked_baselines(project_root=ROOT):
        assert res["status"] == "PASS"


def test_app_load_all_data_and_all_five_workspaces_render_cleanly():
    """Verify app.load_all_data() and AppTest across all 5 workspaces without exceptions."""
    from streamlit.testing.v1 import AppTest
    from app import load_all_data

    df_master, _ = load_all_data()
    assert len(df_master) == 518
    assert int(df_master["needs_recharge"].sum()) == 12
    assert int(df_master["needs_harvesting"].sum()) == 75
    assert int(df_master["mar_conflict_flag"].sum()) == 8
    assert "gsda_trend_median_m_yr" in df_master.columns
    assert "cgwb_sk_p_cov_adjusted_exp" in df_master.columns

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45)
    at.run()
    assert len(at.exception) == 0, f"Overview exceptions: {[e.message for e in at.exception]}"
    # Overview includes scatter + data quality controls
    assert any(sb.key == "ov_scatter_ag" for sb in at.selectbox)

    for page in ("Priority Map", "District View", "Compare", "All Results & Dossiers"):
        at.button(key=f"top_nav_{page}").click().run()
        assert len(at.exception) == 0, f"{page} exceptions: {[e.message for e in at.exception]}"
        if page == "Priority Map":
            at.button(key="layer_conflict").click().run()
            assert len(at.exception) == 0, f"GW Conflict layer exception: {[e.message for e in at.exception]}"


def test_overview_refinements_and_filters():
    """Verify Overview KPIs, MAR conflict count of 8, worklist expanders, and filter responsiveness."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45)
    at.run()
    assert len(at.exception) == 0, f"Overview exceptions: {[e.message for e in at.exception]}"

    markdown_blob = "\n".join(m.value for m in at.markdown)
    assert "URGENT (Tier 1)" in markdown_blob
    assert "Priority &times; Evidence Confidence Matrix" in markdown_blob
    assert "8 of 12 Conflict-Flagged (Cat A preserved)" in markdown_blob

    expander_labels = [e.label for e in at.expander]
    assert any("AHP, Groundwater Trend, MAR, SWH & Evidence Confidence" in lbl for lbl in expander_labels)
    assert any("Catchment Proof Preview" in lbl for lbl in expander_labels)

    # Filter to MAR Eligible (Cat A) and confirm clean re-render with 12 basins
    at.sidebar.selectbox(key="sb_action").select("MAR Eligible (Cat A)").run()
    assert len(at.exception) == 0, f"Filtered Overview exceptions: {[e.message for e in at.exception]}"
    filtered_blob = "\n".join(m.value for m in at.markdown)
    assert "Showing <strong>12</strong>" in filtered_blob

    # Reset filters back cleanly
    at.sidebar.button(key="sb_reset").click().run()
    assert len(at.exception) == 0, f"Reset Overview exceptions: {[e.message for e in at.exception]}"
    reset_blob = "\n".join(m.value for m in at.markdown)
    assert "Showing <strong>518</strong>" in reset_blob
    assert "does not imply causation" in reset_blob
    assert "Dual-Agency Groundwater Conflict Classification" in reset_blob


def test_groundwater_evidence_and_proof_inspector():
    """Verify CGWB/GSDA separation, CIs, missing-data handling, and Experimental SK isolation."""
    from streamlit.testing.v1 import AppTest
    from app import load_all_data

    df_master, _ = load_all_data()
    mar_conflict_id = int(
        df_master.loc[df_master["mar_conflict_flag"] == True, "HYBAS_ID"].iloc[0]
    )
    unmonitored_id = int(
        df_master.loc[df_master["conflict_class"] == "UNMONITORED_OR_NO_TREND", "HYBAS_ID"].iloc[0]
    )

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45)
    at.run()
    assert len(at.exception) == 0

    # Inspect a MAR conflict-flagged basin on Priority Map
    at.session_state["map_sel_id"] = mar_conflict_id
    at.session_state["prev_active_drawing_id"] = mar_conflict_id
    at.button(key="top_nav_Priority Map").click().run()
    assert len(at.exception) == 0, f"Priority Map conflict basin exception: {[e.message for e in at.exception]}"

    pm_blob = "\n".join(m.value for m in at.markdown)
    assert "District Planner Summary" in pm_blob
    assert "CGWB Observation Wells" in pm_blob
    assert "GSDA Shallow Dugwells" in pm_blob
    assert "2015–2023 (9 yrs)" in pm_blob
    assert "2015–2024 (10 yrs)" in pm_blob
    assert "EXPERIMENTAL &middot; DIAGNOSTIC SENSITIVITY ONLY (NOT VALIDATED)" in pm_blob
    assert "Category A Preserved" in pm_blob

    # Switch to an unmonitored/no-trend basin to ensure missing-data distinction renders cleanly
    at.session_state["map_sel_id"] = unmonitored_id
    at.session_state["prev_active_drawing_id"] = unmonitored_id
    at.run()
    assert len(at.exception) == 0, f"Priority Map unmonitored basin exception: {[e.message for e in at.exception]}"
    unmon_info = "\n".join(i.value for i in at.info)
    assert "missing data preserved" in unmon_info


def test_end_to_end_four_catchment_workflow_and_consistency():
    """Verify full planner workflow across 4 catchment archetypes, Compare sync, empty filter state, and checklists."""
    from streamlit.testing.v1 import AppTest
    from app import generate_field_visit_checklist, load_all_data

    df_master, _ = load_all_data()
    tier1_id = 4080031450       # Sakri, Dhule (Tier 1, sparse/data gap)
    mar_conf_id = 4081048280    # Yevla, Nashik (MAR conflict-flagged, Cat A preserved)
    unmon_id = 4080031100       # Pen, Raigad (0 wells, UNMONITORED_OR_NO_TREND)
    both_gw_id = 4081044860     # Igatpuri, Nashik (Both CGWB & GSDA >=5yr trends, Cat A MAR+SWH)

    for hid in (tier1_id, mar_conf_id, unmon_id, both_gw_id):
        row = df_master[df_master["HYBAS_ID"] == hid].iloc[0]
        checklist = generate_field_visit_checklist(row)
        assert f"Catchment ID: `{hid}`" in checklist
        assert "CGWB Observation Wells (2015–2023)" in checklist
        assert "GSDA Shallow Dugwells (2015–2024)" in checklist
        assert "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS" in checklist
        assert "₹" not in checklist and "INR" not in checklist and "Rs." not in checklist

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45)
    at.run()
    assert len(at.exception) == 0

    # Visit Compare first so st.session_state["cmp_multi"] exists before preset jump
    at.button(key="top_nav_Compare").click().run()
    assert len(at.exception) == 0
    assert any(sb.key == "cmp_jump_sel" for sb in at.selectbox)

    # Navigate to Priority Map and inspect each of the 4 catchments across layer switches
    at.button(key="top_nav_Priority Map").click().run()
    for hid in (tier1_id, unmon_id, both_gw_id, mar_conf_id):
        at.session_state["map_sel_id"] = hid
        at.session_state["prev_active_drawing_id"] = hid
        at.run()
        assert len(at.exception) == 0, f"Exception inspecting {hid}: {[e.message for e in at.exception]}"
        # Switch map layers while inspecting the same catchment and verify map_sel_id persists
        at.button(key="layer_gw").click().run()
        assert int(at.session_state["map_sel_id"]) == hid
        at.button(key="layer_conflict").click().run()
        assert int(at.session_state["map_sel_id"]) == hid

    # From MAR conflict-flagged basin (4081048280), click "Compare This Catchment" -> must preload it!
    at.button(key=f"go_cmp_{mar_conf_id}").click().run()
    assert len(at.exception) == 0
    cmp_selected = list(at.multiselect(key="cmp_multi").value)
    assert any(str(mar_conf_id) in item for item in cmp_selected)

    # Verify empty sidebar filter state on Priority Map shows warning cleanly instead of unmatched fallback
    at.button(key="top_nav_Priority Map").click().run()
    at.sidebar.selectbox(key="sb_urgency").select("MODERATE (Tier 3)").run()
    at.sidebar.selectbox(key="sb_action").select("MAR Eligible (Cat A)").run()
    assert len(at.exception) == 0
    assert any("No watersheds match the active sidebar filters" in w.value for w in at.warning)
    at.button(key="pm_empty_reset").click().run()
    assert len(at.exception) == 0
    assert len(at.warning) == 0
    assert at.sidebar.selectbox(key="sb_urgency").value == "All areas"
    assert at.sidebar.selectbox(key="sb_action").value == "All actions"
    # Verify filter reset persists across subsequent reruns
    at.button(key="layer_gw").click().run()
    assert len(at.exception) == 0
    assert len(at.warning) == 0
    assert at.sidebar.selectbox(key="sb_urgency").value == "All areas"




