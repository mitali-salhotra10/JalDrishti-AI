"""Unit & integration tests for the scientifically reconciled Intervention Priority Engine (v1)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from jaldrishti.intervention_priority import (
    SPATIAL_RESOLUTION_METADATA,
    THRESHOLD_REGISTRY,
    assess_all_watersheds,
    assess_watershed_by_id,
    assess_watershed_interventions,
    compute_spatial_unit_fractions,
    format_assessment_report,
)
from jaldrishti.provenance import verify_locked_baselines


def _synthetic_base_row(**overrides) -> dict:
    row = {
        "HYBAS_ID": 9999999001,
        "display_area_name": "Synthetic Basin, Test",
        "district": "Test",
        "sub_area_km2": 100.0,
        "village_coverage_pct": 100.0,
        "village_coverage_flag": "full_coverage",
        "total_monitoring_well_count": 6,
        "cgwb_monitoring_well_count": 3,
        "cgwb_trend_well_count": 3,
        "gsda_monitoring_well_count": 3,
        "gsda_trend_well_count": 3,
        "cgwb_trend_median_m_yr": 0.15,
        "gsda_trend_median_m_yr": 0.08,
        "cgwb_post_wl_median_mbgl": 5.2,
        "gsda_post_wl_median_mbgl": 4.8,
        "conflict_class": "CONCORDANT_DEPLETING",
        "run_mm_syr": 320.0,
        "inventory_status": "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS",
        "inventory_confidence": "UNKNOWN",
        "inventory_data_policy": "ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE",
    }
    row.update(overrides)
    return row


def test_threshold_registry_provenance_units_and_discrepancy_reconciliation():
    """Verify every threshold has source provenance, exact units, valid classification, and reconciled discrepancies."""
    expected_keys = {
        "village_spatial_mapping_coverage",
        "gw_trend_minimum_sample",
        "gw_depletion_direction",
        "vadose_storage_depth",
        "recharge_soil_permeability_proxy",
        "unlined_farm_pond_clay",
        "check_dam_clay_heuristic",
        "topographic_slope_steep_exclusion",
        "topographic_slope_bands",
        "annual_runoff_context",
    }
    valid_classes = {"VERIFIED_GUIDELINE", "PROVISIONAL_HEURISTIC", "CONTEXTUAL_INDICATOR"}
    assert expected_keys.issubset(THRESHOLD_REGISTRY.keys())
    for k in expected_keys:
        entry = THRESHOLD_REGISTRY[k]
        assert entry["unit"]
        assert entry["source"]
        assert entry["calibration_status"] in valid_classes, f"Unexpected status on {k}: {entry['calibration_status']}"
        assert entry["why_mandatory"]
        assert entry["limitation"]

    # Verified guidelines vs Provisional heuristics vs Contextual indicators
    assert THRESHOLD_REGISTRY["vadose_storage_depth"]["calibration_status"] == "VERIFIED_GUIDELINE"
    assert THRESHOLD_REGISTRY["gw_depletion_direction"]["calibration_status"] == "VERIFIED_GUIDELINE"
    assert THRESHOLD_REGISTRY["topographic_slope_steep_exclusion"]["calibration_status"] == "VERIFIED_GUIDELINE"
    assert THRESHOLD_REGISTRY["recharge_soil_permeability_proxy"]["calibration_status"] == "PROVISIONAL_HEURISTIC"
    assert THRESHOLD_REGISTRY["annual_runoff_context"]["calibration_status"] == "CONTEXTUAL_INDICATOR"

    # infiltration_proxy must explicitly reject cm/hr unit error
    perm = THRESHOLD_REGISTRY["recharge_soil_permeability_proxy"]
    assert "dimensionless texture ratio" in perm["unit"]
    assert "discrepancy_reconciliation" in perm

    # Reconciled discrepancies for vadose (>3m vs >8m), pond clay (>=380 vs >420), runoff (>=100 vs >300)
    assert "3.0 m bgl" in THRESHOLD_REGISTRY["vadose_storage_depth"]["cutoff"]
    assert "8 m" in THRESHOLD_REGISTRY["vadose_storage_depth"]["discrepancy_reconciliation"]
    assert "420" in THRESHOLD_REGISTRY["unlined_farm_pond_clay"]["discrepancy_reconciliation"]
    assert "300" in THRESHOLD_REGISTRY["annual_runoff_context"]["discrepancy_reconciliation"]

    # Spatial metadata explicitly separates Census villages from site/DEM suitability
    assert "44,468" in SPATIAL_RESOLUTION_METADATA["spatial_unit_definition"]
    assert "NOT DEM pixel-scale" in SPATIAL_RESOLUTION_METADATA["scale_distinction"]


def test_spatial_unit_fractions_avoid_average_fallacy_and_track_missing():
    """Heterogeneous village polygons preserve sub-unit suitability, >15 deg exclusion, and missing-soil gaps."""
    frags = pd.DataFrame(
        [
            {"inter_area_km2": 35.0, "slope_mean_deg": 2.0, "clay_0_5cm": 430.0, "sand_0_5cm": 240.0, "infiltration_proxy": 0.8},
            {"inter_area_km2": 40.0, "slope_mean_deg": 10.0, "clay_0_5cm": 310.0, "sand_0_5cm": 330.0, "infiltration_proxy": 1.1},
            {"inter_area_km2": 15.0, "slope_mean_deg": 18.0, "clay_0_5cm": 260.0, "sand_0_5cm": 340.0, "infiltration_proxy": 1.2},
            {"inter_area_km2": 10.0, "slope_mean_deg": 3.0, "clay_0_5cm": np.nan, "sand_0_5cm": np.nan, "infiltration_proxy": np.nan},
        ]
    )
    sf = compute_spatial_unit_fractions(frags, basin_area_km2=100.0)
    assert sf["swh_unlined_suitable_pct"] == 35.0
    assert sf["swh_contour_suitable_pct"] == 40.0
    assert sf["steep_exclusion_gt15_pct"] == 15.0
    assert sf["soil_missing_area_pct"] == 10.0
    assert sf["known_soil_slope_pct"] == 90.0
    assert sf["mar_surface_suitable_pct"] == 0.0


def test_gate_precedence_missing_data_and_well_representativeness():
    """Verify FAIL overrides UNKNOWN, unmonitored GW gives UNKNOWN, and 2 wells are flagged low density."""
    frags = pd.DataFrame(
        [{"inter_area_km2": 80.0, "slope_mean_deg": 2.5, "clay_0_5cm": 420.0, "sand_0_5cm": 230.0, "infiltration_proxy": 0.8}]
    )
    sf = compute_spatial_unit_fractions(frags, basin_area_km2=400.0)

    # Known depletion failure + shallow vadose failure => FAIL even when lithology & quality are UNKNOWN
    row_fail = _synthetic_base_row(
        sub_area_km2=400.0,
        cgwb_monitoring_well_count=2,
        cgwb_trend_well_count=2,
        gsda_monitoring_well_count=0,
        gsda_trend_well_count=0,
        total_monitoring_well_count=2,
        cgwb_trend_median_m_yr=-0.20,
        gsda_trend_median_m_yr=np.nan,
        cgwb_post_wl_median_mbgl=2.1,
        gsda_post_wl_median_mbgl=np.nan,
        conflict_class="SINGLE_WELL_OR_SPARSE",
    )
    res_fail = assess_watershed_interventions(row_fail, spatial_fractions=sf)
    by_id = {s["id"]: s for s in res_fail["interventions"]}
    assert by_id["subsurface_recharge_shaft"]["regional_screening_eligibility"] == "FAIL"
    assert by_id["percolation_tank_spreading"]["regional_screening_eligibility"] == "FAIL"
    assert by_id["percolation_tank_spreading"]["actual_intervention_priority"] == "EXCLUDED_AT_SCREENING"

    # Two wells across 400 km^2 must explicitly report LOW SPATIAL REPRESENTATIVENESS
    rep = res_fail["coverage_and_confidence"]["groundwater_monitoring_coverage"]["representativeness_assessment"]
    assert "LOW SPATIAL REPRESENTATIVENESS" in rep

    # Separate groundwater depletion, physical vadose room, and effectiveness
    gw_blk = res_fail["groundwater_assessment"]
    assert gw_blk["groundwater_depletion_status"]["status"] == "FAIL"
    assert gw_blk["physical_vadose_suitability_shallow"]["status"] == "FAIL"
    assert "UNKNOWN" in gw_blk["intervention_effectiveness"]

    # Missing monitoring without physical failure => UNKNOWN for percolation, while SWH stays PROVISIONAL
    frags_perm = pd.DataFrame(
        [{"inter_area_km2": 100.0, "slope_mean_deg": 2.0, "clay_0_5cm": 320.0, "sand_0_5cm": 340.0, "infiltration_proxy": 1.2}]
    )
    sf_perm = compute_spatial_unit_fractions(frags_perm, basin_area_km2=100.0)
    row_unk = _synthetic_base_row(
        total_monitoring_well_count=0,
        cgwb_monitoring_well_count=0,
        cgwb_trend_well_count=0,
        gsda_monitoring_well_count=0,
        gsda_trend_well_count=0,
        cgwb_trend_median_m_yr=np.nan,
        gsda_trend_median_m_yr=np.nan,
        cgwb_post_wl_median_mbgl=np.nan,
        gsda_post_wl_median_mbgl=np.nan,
        conflict_class="UNMONITORED_OR_NO_TREND",
    )
    res_unk = assess_watershed_interventions(row_unk, spatial_fractions=sf_perm)
    by_id_unk = {s["id"]: s for s in res_unk["interventions"]}
    assert by_id_unk["percolation_tank_spreading"]["regional_screening_eligibility"] == "UNKNOWN"
    assert by_id_unk["percolation_tank_spreading"]["actual_intervention_priority"] == "UNKNOWN_DATA_GAP"
    assert by_id_unk["check_dam_or_masonry_bund"]["regional_screening_eligibility"] == "PROVISIONAL"


def test_area_difference_alone_does_not_force_priority_over_indeterminate():
    """Separates eligibility from priority and ensures 0% 5-15 deg village mean is NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION."""
    frags = pd.DataFrame(
        [
            {"inter_area_km2": 80.0, "slope_mean_deg": 2.0, "clay_0_5cm": 390.0, "sand_0_5cm": 300.0, "infiltration_proxy": 1.1},
            {"inter_area_km2": 20.0, "slope_mean_deg": 2.0, "clay_0_5cm": 430.0, "sand_0_5cm": 220.0, "infiltration_proxy": 0.8},
        ]
    )
    sf = compute_spatial_unit_fractions(frags, basin_area_km2=100.0)
    res = assess_watershed_interventions(_synthetic_base_row(), spatial_fractions=sf)

    assert res["overall_priority_status"] == "INDETERMINATE_AMONG_ELIGIBLE"
    by_id = {s["id"]: s for s in res["interventions"]}
    assert by_id["check_dam_or_masonry_bund"]["regional_screening_eligibility"] == "PROVISIONAL"
    assert by_id["percolation_tank_spreading"]["regional_screening_eligibility"] == "PROVISIONAL"
    assert by_id["check_dam_or_masonry_bund"]["actual_intervention_priority"] == "INDETERMINATE"
    assert by_id["percolation_tank_spreading"]["actual_intervention_priority"] == "INDETERMINATE"
    # Zero 5-15 deg village-mean terrain with valid runoff => NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION (NOT FAIL)
    assert by_id["contour_trench_gully_plug"]["regional_screening_eligibility"] == "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION"
    assert by_id["contour_trench_gully_plug"]["actual_intervention_priority"] == "UNKNOWN_SPATIAL_RESOLUTION"

    # Genuine failure (e.g., low runoff < 100 mm/yr) STILL results in FAIL for contour trenches
    res_low_runoff = assess_watershed_interventions(_synthetic_base_row(run_mm_syr=70.0), spatial_fractions=sf)
    by_id_lr = {s["id"]: s for s in res_low_runoff["interventions"]}
    assert by_id_lr["contour_trench_gully_plug"]["regional_screening_eligibility"] == "FAIL"
    assert "INDETERMINATE" in res["comparative_evidence"]["priority_comparability_verdict"]


def test_contrasting_real_maharashtra_watersheds_and_baselines():
    """Verify Malshiras (4081078260), Pen (4080031100 unmonitored GW), Akrani (4081008980), and SHA-256 locks."""
    # 1. Malshiras (4081078260): 3 PROVISIONAL (INDETERMINATE), 1 UNKNOWN (Shafts), 1 NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION (Trenches)
    res_mal = assess_watershed_by_id(4081078260, project_root=ROOT)
    assert res_mal["overall_priority_status"] == "INDETERMINATE_AMONG_ELIGIBLE"
    assert res_mal["provisional_eligible_count"] == 3
    cov = res_mal["coverage_and_confidence"]
    assert cov["spatial_polygon_mapping_coverage"]["mapped_pct"] == 100.0
    assert cov["groundwater_monitoring_coverage"]["cgwb_mapped_wells"] == 2
    assert cov["groundwater_monitoring_coverage"]["gsda_mapped_wells"] == 7
    assert "LOW SPATIAL REPRESENTATIVENESS" in cov["groundwater_monitoring_coverage"]["representativeness_assessment"]
    assert cov["infrastructure_inventory_status"]["status"] == "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS"

    by_id = {s["id"]: s for s in res_mal["interventions"]}
    assert by_id["check_dam_or_masonry_bund"]["regional_screening_eligibility"] == "PROVISIONAL"
    assert by_id["unlined_farm_pond_or_nala_bund"]["regional_screening_eligibility"] == "PROVISIONAL"
    assert by_id["percolation_tank_spreading"]["regional_screening_eligibility"] == "PROVISIONAL"
    assert by_id["percolation_tank_spreading"]["actual_intervention_priority"] == "INDETERMINATE"
    assert by_id["subsurface_recharge_shaft"]["regional_screening_eligibility"] == "UNKNOWN"
    assert by_id["contour_trench_gully_plug"]["regional_screening_eligibility"] == "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION"

    # 2. Unmonitored GW watershed: Pen, Raigad (4080031100) — 0 mapped monitoring wells -> Percolation UNKNOWN
    res_pen = assess_watershed_by_id(4080031100, project_root=ROOT)
    assert res_pen["coverage_and_confidence"]["groundwater_monitoring_coverage"]["total_mapped_wells"] == 0
    by_id_pen = {s["id"]: s for s in res_pen["interventions"]}
    assert by_id_pen["percolation_tank_spreading"]["regional_screening_eligibility"] == "UNKNOWN"
    assert by_id_pen["percolation_tank_spreading"]["actual_intervention_priority"] == "UNKNOWN_DATA_GAP"

    # 3. Single provisional outcome watershed: Akrani, Nandurbar (4081008980) — steep/hillslope terrain -> Contour Trenches only PROVISIONAL
    res_akr = assess_watershed_by_id(4081008980, project_root=ROOT)
    assert res_akr["overall_priority_status"] == "SINGLE_PROVISIONAL_CANDIDATE"
    by_id_akr = {s["id"]: s for s in res_akr["interventions"]}
    assert by_id_akr["contour_trench_gully_plug"]["regional_screening_eligibility"] == "PROVISIONAL"

    report_txt = format_assessment_report(res_mal)
    assert "REGIONAL_VILLAGE_UNIT_SCREENING_ONLY" in report_txt
    assert "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION" in report_txt

    df_all = assess_all_watersheds(project_root=ROOT)
    assert len(df_all) == 518
    locks = verify_locked_baselines(project_root=ROOT)
    assert all(item["status"] == "PASS" for item in locks)
