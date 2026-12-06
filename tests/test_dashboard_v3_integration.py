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


def test_app_load_all_data_and_redesigned_pages_render_cleanly():
    """Verify app.load_all_data() and AppTest across all redesigned 4+1 pages without exceptions."""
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

    for page in (
        "Explore Catchments",
        "Groundwater Assessment",
        "Results & Downloads",
        "Catchment Action Plans",
    ):
        key = f"nav_btn_{page.lower().replace(' ', '_').replace('&', '').replace('__', '_')}"
        at.sidebar.button(key=key).click().run()
        assert len(at.exception) == 0, f"{page} exceptions: {[e.message for e in at.exception]}"
    at.button(key="footer_about_btn").click().run()
    assert len(at.exception) == 0, f"About & Methodology exceptions: {[e.message for e in at.exception]}"





