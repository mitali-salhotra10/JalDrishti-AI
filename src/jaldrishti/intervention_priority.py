"""
JalDrishti-AI: Intervention Priority Engine (Version 1 — Scientifically Reconciled)

Evaluates groundwater recharge (MAR) and surface-water harvesting (SWH) pathways
and screening-level structure options across Maharashtra HydroATLAS Level 8 basins.

Scientific review invariants enforced in this reconciled implementation:
1. Threshold Reconciliation & Provenance:
   Every physical threshold is explicitly traced in THRESHOLD_REGISTRY with exact units
   and calibration status. Ungrounded narrative artifacts from earlier figures/reports
   (e.g., `1.2 cm per hour`, `clay < 380`, `depth > 8 m`, `clay > 420`, `runoff > 300 mm`)
   are explicitly rejected; uncalibrated regional soil/runoff proxies yield PROVISIONAL
   eligibility rather than confirmed physical feasibility.
2. Spatial Resolution Integrity:
   Village polygons (N = 44,468 Maharashtra Census/Revenue units) represent multi-km^2
   polygons aggregating 30m SRTM mean slope, 250m SoilGrids (0–5 cm) mean texture,
   and 10m WorldCover percentages. Area-weighted overlay provides village-unit screening
   only—never DEM pixel-scale or construction-site suitability.
3. Priority Comparison Separation:
   Strictly separates (a) Regional Screening Eligibility (PROVISIONAL / UNKNOWN / FAIL),
   (b) Comparative Evidence (factual spatial/agency comparisons & missing benefit metrics),
   and (c) Actual Intervention Priority (INDETERMINATE whenever available evidence cannot
   prove superior hydrological/conservation effectiveness). Area share (%) alone never
   forces a priority winner across eligible structures.
4. Groundwater Evidence Separation & Representativeness:
   Keeps groundwater depletion (need), physical vadose space (suitability), and actual
   intervention effectiveness (unmeasured / UNKNOWN) strictly separate, keeps CGWB and GSDA
   unmerged, cites gate provenance, and computes well spatial density (never treating 2
   wells as automatically representative of an entire ~400–600 km^2 watershed).
5. Coverage Separation:
   Explicitly isolates spatial polygon mapping coverage, groundwater agency monitoring
   coverage/density, and missing MRSAC infrastructure inventory (`UNKNOWN`).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

TARGET_METRIC_CRS = "EPSG:32643"

# Core numeric cutoffs used for screening & spatial categorization
MIN_COVERAGE_PCT = 50.0
MIN_WELLS_FOR_TREND_SCREEN = 2
MIN_VADOSE_DEPTH_M = 3.0
SAND_PERMEABLE_MIN_G_KG = 280.0
INFIL_PROXY_MIN = 1.0  # Dimensionless texture ratio: (Sand + 0.5*Silt) / (Clay + 1.0)
CLAY_RETENTION_MIN_G_KG = 280.0
CLAY_UNLINED_MIN_G_KG = 380.0
SLOPE_GENTLE_MAX_DEG = 5.0
SLOPE_STEEP_EXCLUSION_DEG = 15.0
MIN_RUNOFF_PROVISIONAL_MM_YR = 100.0

# Audit-traceable Threshold & Provenance Registry (Requirement 1)
THRESHOLD_REGISTRY: dict[str, dict[str, Any]] = {
    "village_spatial_mapping_coverage": {
        "parameter": "village_coverage_pct",
        "cutoff": ">= 50.0 % and flag not in {partial_border, transboundary_uncovered}",
        "unit": "% of basin polygon covered by intersecting Maharashtra village polygons",
        "source": "scripts/triangulate_groundwater_and_infrastructure.py:183",
        "calibration_status": "PROVISIONAL_HEURISTIC",
        "why_mandatory": "Below 50% village coverage, more than half of the watershed lacks Maharashtra village soil/slope attributes.",
        "limitation": "Measures polygon overlap ONLY; does NOT represent field verification or groundwater well coverage.",
    },
    "gw_trend_minimum_sample": {
        "parameter": "total_monitoring_well_count & >=5yr valid agency trend",
        "cutoff": ">= 2 mapped wells and >= 1 agency trend over >= 5 pre-monsoon years",
        "unit": "station count & year span (2015–2023 CGWB; 2015–2024 GSDA)",
        "source": "scripts/triangulate_groundwater_and_infrastructure.py:204; src/jaldrishti/gw_validation_v3.py",
        "calibration_status": "PROVISIONAL_HEURISTIC",
        "why_mandatory": "Prevents claiming empirical depletion where monitoring records are absent or single-station sparse.",
        "limitation": "Two wells across a ~400–600 km^2 watershed are NOT spatially representative; spatial well density is explicitly reported.",
    },
    "gw_depletion_direction": {
        "parameter": "cgwb_trend_median_m_yr, gsda_trend_median_m_yr (kept separate)",
        "cutoff": "> 0.0 m/year (increasing depth below ground level = depletion)",
        "unit": "m/year (depth bgl)",
        "source": "docs/16_PHASE8_SCIENTIFIC_AUDIT_REPORT.md:46-53; scripts/triangulate_groundwater_and_infrastructure.py:202",
        "calibration_status": "VERIFIED_GUIDELINE",
        "why_mandatory": "Managed aquifer recharge targets catchments experiencing empirical groundwater decline; non-depleting trends fail depletion need.",
        "limitation": "Slope > 0 confirms historical decline need only; it does NOT establish physical recharge feasibility or future effectiveness.",
    },
    "vadose_storage_depth": {
        "parameter": "cgwb_post_wl_median_mbgl, gsda_post_wl_median_mbgl",
        "cutoff": "> 3.0 m bgl post-monsoon",
        "unit": "m below ground level (m bgl)",
        "source": "docs/phase2_research/04_MAR_SWH_Intervention_Validation_Report.md:19,26 (citing CGWB Manual on Artificial Recharge, SRC-28)",
        "calibration_status": "VERIFIED_GUIDELINE",
        "discrepancy_reconciliation": "Earlier ungrounded figure prose (`fig12` in generate_all_report_figures.py:391; build_academic_report_docx.py:990) stated '> 8 m', which was never implemented in any physical script. Reconciled strictly to CGWB guideline > 3.0 m bgl.",
        "why_mandatory": "Shallow post-monsoon water tables (<= 3.0 m bgl) lack uncommitted subsurface storage and pose waterlogging / rejected-recharge risk.",
        "limitation": "Catchment median post-monsoon depth cannot rule out localized shallow waterlogging pockets between wells (Provisional pass only).",
    },
    "recharge_soil_permeability_proxy": {
        "parameter": "sand_0_5cm, infiltration_proxy = (Sand + 0.5*Silt)/(Clay + 1.0)",
        "cutoff": "sand >= 280.0 g/kg OR infiltration_proxy >= 1.0 (ratio)",
        "unit": "g/kg (sand); dimensionless texture ratio (infiltration_proxy) — NOT cm per hour",
        "source": "scripts/build_village_integrated_indicators.py:165; scripts/triangulate_groundwater_and_infrastructure.py:213; docs/STAGE1_VALIDATION_REPORT.md:15",
        "calibration_status": "PROVISIONAL_HEURISTIC",
        "discrepancy_reconciliation": "Earlier narrative prose (`fig12` / Phase 7 draft) mislabeled `infiltration_proxy > 1.2` as `1.2 cm per hour` (a unit error corrected in Stage 1) and cited `clay < 380 g/kg` without implementation (`04_MAR_SWH_Report:17`). Neither the `1.0` ratio nor `sand >= 280 g/kg` is calibrated to site K_sat; both classify topsoil texture classes provisionally only.",
        "why_mandatory": "Topsoil texture separates coarser/loamy soils from heavy clay caps as a provisional indicator for spreading vs bypass shafts.",
        "limitation": "0–5 cm SoilGrids texture index cannot measure in-situ percolation rate (K_sat) or deeper hardpan/caliche layers (requires double-ring infiltrometer).",
    },
    "unlined_farm_pond_clay": {
        "parameter": "clay_0_5cm",
        "cutoff": ">= 380.0 g/kg",
        "unit": "g/kg (topsoil 0–5 cm clay mass fraction)",
        "source": "scripts/triangulate_groundwater_and_infrastructure.py:236; docs/16_PHASE8_SCIENTIFIC_AUDIT_REPORT.md:166",
        "calibration_status": "PROVISIONAL_HEURISTIC",
        "discrepancy_reconciliation": "Earlier `fig12` prose (`generate_all_report_figures.py:394`) stated `clay > 420 g/kg`, whereas Phase 7/8 triangulation implemented `>= 380.0 g/kg` (aligned with ~38–40% Clay/Clay-Loam transition) and DPR sheets noted `>= 400.0 g/kg`. Treated strictly as a provisional topsoil proxy.",
        "why_mandatory": "Coarse/low-clay soils suffer rapid seepage loss in unlined earthen impoundments.",
        "limitation": "0–5 cm clay ignores soil profile depth (1.5–3.0 m excavation bed) and vertisol shrink-swell summer cracks (trial pits required).",
    },
    "check_dam_clay_heuristic": {
        "parameter": "clay_0_5cm",
        "cutoff": ">= 280.0 g/kg (heuristic earthen retention floor; masonry core walls can anchor on bedrock regardless of 0–5 cm clay)",
        "unit": "g/kg (topsoil 0–5 cm)",
        "source": "scripts/triangulate_groundwater_and_infrastructure.py:233",
        "calibration_status": "PROVISIONAL_HEURISTIC",
        "why_mandatory": "Used regionally to flag unlined bed seepage risk below 280 g/kg, though masonry check dams depend primarily on stream bedrock foundation & bank geometry rather than topsoil clay.",
        "limitation": "Does not inspect stream-bed rock depth, stream order, or core-wall anchorage (UNKNOWN regionally -> check dam rating remains PROVISIONAL).",
    },
    "topographic_slope_steep_exclusion": {
        "parameter": "slope_mean_deg > 15.0 deg",
        "cutoff": "> 15.0 deg excluded from standard surface storage/check dams",
        "unit": "degrees",
        "source": "docs/10_MCDA_INDICATOR_DESIGN.md:62; docs/phase2_research/04_MAR_SWH_Intervention_Validation_Report.md:44,51",
        "calibration_status": "VERIFIED_GUIDELINE",
        "why_mandatory": "Slopes > 15 deg create high scour velocity, excessive dam wall height, and rapid siltation.",
        "limitation": "Village mean slope > 15 deg flags broad steep zones; localized benches require 30m DEM verification.",
    },
    "topographic_slope_bands": {
        "parameter": "slope_mean_deg (village-mean SRTM 30 m)",
        "cutoff": "<= 5.0 deg gentle impoundment/spreading; 5.0–15.0 deg hillside trenching; > 15.0 deg steep exclusion",
        "unit": "degrees",
        "source": "docs/10_MCDA_INDICATOR_DESIGN.md:62; docs/phase2_research/04_MAR_SWH_Intervention_Validation_Report.md:44,51",
        "calibration_status": "PROVISIONAL_HEURISTIC",
        "why_mandatory": "Separates gentle valley-bottom storage/spreading candidates from mid-slope runoff treatment and steep scour zones.",
        "limitation": "Village polygon mean slope (~7 km^2 avg) smooths out localized ridges and gullies; zero 5–15 deg village means cannot rule out hillslope trenching on 30m DEM.",
    },
    "annual_runoff_context": {
        "parameter": "run_mm_syr (HydroATLAS long-term modeled annual runoff)",
        "cutoff": ">= 100.0 mm/yr conceptual low-runoff warning floor",
        "unit": "mm/year",
        "source": "docs/phase2_research/04_MAR_SWH_Intervention_Validation_Report.md:45; docs/10_MCDA_INDICATOR_DESIGN.md:47",
        "calibration_status": "CONTEXTUAL_INDICATOR",
        "discrepancy_reconciliation": "Earlier `fig12` prose (`generate_all_report_figures.py:394`) displayed `> 300 mm` without code implementation. Meanwhile `04_MAR_SWH_Report:45` noted `< 100 mm/yr` only as an uncalibrated low-yield risk floor. Modeled annual HydroATLAS runoff cannot confirm 75%-dependable monsoon stream inflow.",
        "why_mandatory": "Very arid runoff (< 100 mm/yr) flags severe risk that storage structures stay empty; >= 100 mm/yr remains contextual until gauged sub-basin yield modeling.",
        "limitation": "Global water-balance annual mean ignores seasonal monsoon intensity and existing upstream abstractions.",
    },
}

SPATIAL_RESOLUTION_METADATA: dict[str, Any] = {
    "spatial_unit_definition": "44,468 Maharashtra Census/Revenue village polygons (`area_id`), not micro-watersheds or DEM pixels.",
    "indicator_assignment": {
        "slope_mean_deg": "Spatial mean of NASA SRTM GL1 (30 m) slope aggregated per village polygon.",
        "clay_sand_silt_0_5cm": "Spatial mean of ISRIC SoilGrids v2.0 (250 m, 0–5 cm depth) aggregated per village polygon.",
        "land_cover_cropland_built_up": "Zonal area fraction (%) of ESA WorldCover 2021 (10 m) per village polygon.",
    },
    "scale_distinction": (
        "Village-polygon area-weighted intersection in EPSG:32643 prevents watershed-mean dilution across distinct valley and hillslope zones, "
        "but remains VILLAGE_UNIT_REGIONAL_SCREENING ONLY—it is NOT DEM pixel-scale (30 m), micro-watershed (5–25 km^2), or construction-site suitability."
    ),
}


def get_project_root() -> Path:
    current = Path(__file__).resolve().parent
    for parent in [current] + list(current.parents):
        if (parent / "pyproject.toml").exists() or (parent / ".git").exists() or (parent / "data").exists():
            return parent
    return Path.cwd()


def _safe_float(val: Any) -> float | None:
    if val is None or pd.isna(val):
        return None
    f = float(val)
    return None if math.isnan(f) else f


def _safe_int(val: Any, default: int = 0) -> int:
    if val is None or pd.isna(val):
        return default
    return int(val)


def compute_spatial_unit_fractions(
    df_fragments: pd.DataFrame,
    basin_area_km2: float,
) -> dict[str, float]:
    """
    Calculate area-weighted physical screening fractions (km^2 and % of watershed polygon area)
    across intersecting Census/Revenue village polygons in EPSG:32643.
    Explicitly separates village-unit spatial mapping from ground verification or DEM site scale.
    """
    denom = float(basin_area_km2) if basin_area_km2 and basin_area_km2 > 0 else 0.0
    zero_res = {
        "basin_area_km2": round(denom, 4),
        "n_spatial_units": 0,
        "mapped_area_km2": 0.0,
        "mapped_coverage_pct": 0.0,
        "unmapped_area_km2": round(denom, 4),
        "unmapped_pct": 100.0 if denom > 0 else 0.0,
        "known_slope_pct": 0.0,
        "known_soil_slope_pct": 0.0,
        "soil_missing_area_pct": 0.0,
        "gentle_slope_0_5_pct": 0.0,
        "moderate_slope_5_15_pct": 0.0,
        "steep_exclusion_gt15_pct": 0.0,
        "mar_surface_suitable_km2": 0.0,
        "mar_surface_suitable_pct": 0.0,
        "mar_clay_cap_km2": 0.0,
        "mar_clay_cap_pct": 0.0,
        "swh_unlined_suitable_km2": 0.0,
        "swh_unlined_suitable_pct": 0.0,
        "swh_checkdam_suitable_km2": 0.0,
        "swh_checkdam_suitable_pct": 0.0,
        "swh_seepage_risk_gentle_pct": 0.0,
        "swh_contour_suitable_km2": 0.0,
        "swh_contour_suitable_pct": 0.0,
    }
    if denom <= 0 or df_fragments.empty:
        return zero_res

    w = pd.to_numeric(df_fragments["inter_area_km2"], errors="coerce").fillna(0.0).clip(lower=0.0).values
    mapped_km2 = float(np.sum(w))
    if mapped_km2 <= 0:
        return zero_res

    effective_mapped_km2 = min(denom, mapped_km2)
    unmapped_km2 = max(0.0, denom - effective_mapped_km2)

    slope = pd.to_numeric(df_fragments["slope_mean_deg"], errors="coerce").values
    clay = pd.to_numeric(df_fragments["clay_0_5cm"], errors="coerce").values
    sand = pd.to_numeric(df_fragments["sand_0_5cm"], errors="coerce").values
    infil = pd.to_numeric(df_fragments["infiltration_proxy"], errors="coerce").values

    has_slope = ~np.isnan(slope)
    has_soil = (~np.isnan(clay)) & (~np.isnan(sand)) & (~np.isnan(infil))
    has_both = has_slope & has_soil

    def _pct(mask: np.ndarray) -> tuple[float, float]:
        km2 = float(np.sum(w[mask]))
        pct = min(100.0, (km2 / denom) * 100.0)
        return round(km2, 4), round(pct, 2)

    _, known_slope_pct = _pct(has_slope)
    _, known_soil_slope_pct = _pct(has_both)
    _, soil_missing_pct = _pct(has_slope & (~has_soil))

    gentle = has_slope & (slope <= SLOPE_GENTLE_MAX_DEG)
    moderate_slope = has_slope & (slope > SLOPE_GENTLE_MAX_DEG) & (slope <= SLOPE_STEEP_EXCLUSION_DEG)
    steep = has_slope & (slope > SLOPE_STEEP_EXCLUSION_DEG)
    non_cliff = has_slope & (slope <= SLOPE_STEEP_EXCLUSION_DEG)

    _, gentle_pct = _pct(gentle)
    contour_km2, contour_pct = _pct(moderate_slope)
    _, steep_pct = _pct(steep)

    permeable = has_soil & ((sand >= SAND_PERMEABLE_MIN_G_KG) | (infil >= INFIL_PROXY_MIN))
    clay_cap = has_soil & (~permeable)

    mar_surf_km2, mar_surf_pct = _pct(has_both & gentle & permeable)
    mar_cap_km2, mar_cap_pct = _pct(has_both & non_cliff & clay_cap)

    unlined_km2, unlined_pct = _pct(has_both & gentle & (clay >= CLAY_UNLINED_MIN_G_KG))
    checkdam_km2, checkdam_pct = _pct(has_both & gentle & (clay >= CLAY_RETENTION_MIN_G_KG))
    _, seepage_pct = _pct(has_both & gentle & (clay < CLAY_RETENTION_MIN_G_KG))

    return {
        "basin_area_km2": round(denom, 4),
        "n_spatial_units": int(len(df_fragments)),
        "mapped_area_km2": round(effective_mapped_km2, 4),
        "mapped_coverage_pct": round(min(100.0, (effective_mapped_km2 / denom) * 100.0), 2),
        "unmapped_area_km2": round(unmapped_km2, 4),
        "unmapped_pct": round((unmapped_km2 / denom) * 100.0, 2),
        "known_slope_pct": known_slope_pct,
        "known_soil_slope_pct": known_soil_slope_pct,
        "soil_missing_area_pct": soil_missing_pct,
        "gentle_slope_0_5_pct": gentle_pct,
        "moderate_slope_5_15_pct": contour_pct,
        "steep_exclusion_gt15_pct": steep_pct,
        "mar_surface_suitable_km2": mar_surf_km2,
        "mar_surface_suitable_pct": mar_surf_pct,
        "mar_clay_cap_km2": mar_cap_km2,
        "mar_clay_cap_pct": mar_cap_pct,
        "swh_unlined_suitable_km2": unlined_km2,
        "swh_unlined_suitable_pct": unlined_pct,
        "swh_checkdam_suitable_km2": checkdam_km2,
        "swh_checkdam_suitable_pct": checkdam_pct,
        "swh_seepage_risk_gentle_pct": seepage_pct,
        "swh_contour_suitable_km2": contour_km2,
        "swh_contour_suitable_pct": contour_pct,
    }


def build_intervention_spatial_ledger(
    project_root: Path | None = None,
    write_csv: bool = True,
) -> pd.DataFrame:
    """
    Compute village-unit screening area fractions across all 518 Maharashtra watersheds
    in EPSG:32643 without altering any locked baseline artifacts.
    """
    if project_root is None:
        project_root = get_project_root()

    processed_dir = project_root / "data" / "processed"
    raw_dir = project_root / "data" / "raw"

    gdf_basins = gpd.read_file(processed_dir / "jaldrishti_scored_watersheds.shp").to_crs(TARGET_METRIC_CRS)
    gdf_basins["HYBAS_ID"] = gdf_basins["HYBAS_ID"].astype(int)
    gdf_basins["basin_geom_area_km2"] = gdf_basins.geometry.area / 1e6

    df_geo = pd.read_csv(
        raw_dir / "maharashtra_village_historical_rainfall_2001_2025_v2.csv",
        usecols=["area_id", ".geo"],
    )
    geoms = shapely.from_geojson(df_geo[".geo"].values)
    gdf_villages = gpd.GeoDataFrame(df_geo[["area_id"]], geometry=geoms, crs="EPSG:4326").to_crs(TARGET_METRIC_CRS)

    v1_cols = [
        "area_id", "slope_mean_deg", "clay_0_5cm", "sand_0_5cm",
        "silt_0_5cm", "infiltration_proxy", "cropland", "built_up",
        "natural_veg_cover_pct",
    ]
    df_v1 = pd.read_csv(processed_dir / "maharashtra_village_integrated_indicators_v1.csv", usecols=v1_cols)

    pairs = gpd.sjoin(
        gdf_villages[["area_id", "geometry"]],
        gdf_basins[["HYBAS_ID", "geometry"]],
        how="inner",
        predicate="intersects",
    )

    v_geoms = gdf_villages.set_index("area_id")["geometry"].loc[pairs["area_id"]].values
    b_geoms = gdf_basins.set_index("HYBAS_ID")["geometry"].loc[pairs["HYBAS_ID"]].values
    inter_areas_km2 = shapely.area(shapely.intersection(v_geoms, b_geoms)) / 1e6

    valid_mask = inter_areas_km2 > 1e-4
    pairs_clean = pairs[valid_mask].copy()
    pairs_clean["inter_area_km2"] = inter_areas_km2[valid_mask]
    pairs_clean = pairs_clean.merge(df_v1, on="area_id", how="left")

    area_map = gdf_basins.set_index("HYBAS_ID")["basin_geom_area_km2"].to_dict()
    grouped = {int(k): g for k, g in pairs_clean.groupby("HYBAS_ID")}

    rows = []
    for hid in gdf_basins["HYBAS_ID"].tolist():
        hid_int = int(hid)
        frags = grouped.get(hid_int, pd.DataFrame())
        metrics = compute_spatial_unit_fractions(frags, area_map[hid_int])
        metrics["HYBAS_ID"] = hid_int
        rows.append(metrics)

    df_out = pd.DataFrame(rows)
    cols_ordered = ["HYBAS_ID"] + [c for c in df_out.columns if c != "HYBAS_ID"]
    df_out = df_out[cols_ordered].sort_values("HYBAS_ID").reset_index(drop=True)

    if write_csv:
        v3_dir = processed_dir / "v3"
        v3_dir.mkdir(parents=True, exist_ok=True)
        out_path = v3_dir / "jaldrishti_intervention_spatial_v1.csv"
        df_out.to_csv(out_path, index=False)

    return df_out


def _combine_eligibility_gates(gates: list[dict[str, Any]]) -> str:
    """
    Reconciled regional screening eligibility precedence:
    1. Any mandatory physical gate == FAIL => FAIL (regardless of UNKNOWN or resolution gaps).
    2. Else any gate == NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION => NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION.
    3. Else any mandatory regional gate == UNKNOWN => UNKNOWN.
    4. Else => PROVISIONAL (observable regional screening criteria satisfied provisionally).
    """
    statuses = [g["status"] for g in gates]
    if any(s == "FAIL" for s in statuses):
        return "FAIL"
    if any(s == "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION" for s in statuses):
        return "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION"
    if any(s == "UNKNOWN" for s in statuses):
        return "UNKNOWN"
    return "PROVISIONAL"


def _evaluate_coverage_gate(row: pd.Series) -> dict[str, Any]:
    cov_pct = _safe_float(row.get("village_coverage_pct"))
    cov_flag = str(row.get("village_coverage_flag", "")).strip()
    reg = THRESHOLD_REGISTRY["village_spatial_mapping_coverage"]
    if cov_pct is None:
        return {
            "gate_id": "village_spatial_mapping_coverage",
            "label": "Village polygon spatial mapping coverage >= 50%",
            "status": "UNKNOWN",
            "observed": "Missing spatial mapping coverage",
            "criterion": reg["cutoff"],
            "source": reg["source"],
            "calibration_status": reg["calibration_status"],
            "why_mandatory": reg["why_mandatory"],
            "reason": "Spatial polygon overlap coverage is unavailable.",
        }
    is_low = (cov_flag in ("partial_border", "transboundary_uncovered")) or (cov_pct < MIN_COVERAGE_PCT)
    return {
        "gate_id": "village_spatial_mapping_coverage",
        "label": "Village polygon spatial mapping coverage >= 50%",
        "status": "UNKNOWN" if is_low else "PASS",
        "observed": f"{cov_pct:.1f}% spatial polygon overlap ({cov_flag or 'mapped'})",
        "criterion": reg["cutoff"],
        "source": reg["source"],
        "calibration_status": reg["calibration_status"],
        "why_mandatory": reg["why_mandatory"],
        "reason": (
            f"Only {cov_pct:.1f}% of the watershed polygon is covered by mapped Maharashtra villages; unmapped fraction is UNKNOWN."
            if is_low
            else f"{cov_pct:.1f}% of the watershed polygon is covered by Maharashtra village units (polygon overlap only, not ground verification or well density)."
        ),
    }


def _evaluate_groundwater_evidence(row: pd.Series, area_km2: float) -> dict[str, Any]:
    """
    Analyze groundwater depletion, physical vadose room, agency coverage/density, and intervention
    effectiveness separately without averaging CGWB and GSDA or assuming 2 wells represent a whole basin.
    """
    cg_mapped = _safe_int(row.get("cgwb_monitoring_well_count"), 0)
    cg_trend_n = _safe_int(row.get("cgwb_trend_well_count"), cg_mapped if pd.notna(row.get("cgwb_trend_median_m_yr")) else 0)
    gs_mapped = _safe_int(row.get("gsda_monitoring_well_count"), 0)
    gs_trend_n = _safe_int(row.get("gsda_trend_well_count"), gs_mapped if pd.notna(row.get("gsda_trend_median_m_yr")) else 0)
    total_w = _safe_int(row.get("total_monitoring_well_count"), cg_mapped + gs_mapped)

    cg_tr = _safe_float(row.get("cgwb_trend_median_m_yr"))
    gs_tr = _safe_float(row.get("gsda_trend_median_m_yr"))
    if cg_tr is None and gs_tr is None:
        base_tr = _safe_float(row.get("gw_depth_trend_median_m_yr"))
        if base_tr is not None:
            cg_tr = base_tr

    cg_d = _safe_float(row.get("cgwb_post_wl_median_mbgl"))
    gs_d = _safe_float(row.get("gsda_post_wl_median_mbgl"))

    cg_dens_100 = round((cg_mapped / area_km2) * 100.0, 2) if area_km2 > 0 else 0.0
    gs_dens_100 = round((gs_mapped / area_km2) * 100.0, 2) if area_km2 > 0 else 0.0
    tot_dens_100 = round((total_w / area_km2) * 100.0, 2) if area_km2 > 0 else 0.0
    km2_per_cg = round(area_km2 / cg_mapped, 1) if cg_mapped > 0 and area_km2 > 0 else None
    km2_per_tot = round(area_km2 / total_w, 1) if total_w > 0 and area_km2 > 0 else None

    if total_w == 0:
        rep_note = "UNMONITORED (0 wells): No spatial groundwater representation."
    elif total_w < MIN_WELLS_FOR_TREND_SCREEN:
        rep_note = f"INSUFFICIENT SAMPLE ({total_w} well across {area_km2:.1f} km^2): Cannot represent watershed groundwater state."
    elif cg_mapped <= 3 or tot_dens_100 < 2.5:
        rep_note = (
            f"LOW SPATIAL REPRESENTATIVENESS: Only {total_w} wells ({cg_mapped} CGWB [{km2_per_cg or 'N/A'} km^2/well], {gs_mapped} GSDA) "
            f"across {area_km2:.1f} km^2 ({tot_dens_100:.2f} wells/100 km^2). Sufficient only as a regional screening signal; "
            "cannot represent unmonitored sub-basins or micro-watersheds."
        )
    else:
        rep_note = (
            f"MODERATE REGIONAL DENSITY: {total_w} wells ({tot_dens_100:.2f} wells/100 km^2, ~{km2_per_tot} km^2/well) across {area_km2:.1f} km^2; "
            "still represents point piezometers/dugwells rather than local recharge mounds."
        )

    c_cls = str(row.get("conflict_class", ""))
    has_conflict = c_cls == "AGENCY_DEPTH_CONFLICT" or (
        cg_tr is not None and gs_tr is not None and ((cg_tr > 0 and gs_tr <= 0) or (gs_tr > 0 and cg_tr <= 0))
    )

    obs_trend_str = "; ".join(
        [
            f"CGWB (2015–2023): {cg_tr:+.3f} m/yr ({cg_trend_n}/{cg_mapped} wells)" if cg_tr is not None else f"CGWB: no >=5yr trend ({cg_mapped} wells)",
            f"GSDA (2015–2024): {gs_tr:+.3f} m/yr ({gs_trend_n}/{gs_mapped} wells)" if gs_tr is not None else f"GSDA: no >=5yr trend ({gs_mapped} wells)",
        ]
    )

    reg_dep = THRESHOLD_REGISTRY["gw_depletion_direction"]
    valid_trends = [t for t in (cg_tr, gs_tr) if t is not None]

    if total_w < MIN_WELLS_FOR_TREND_SCREEN or not valid_trends:
        depletion_gate = {
            "gate_id": "gw_depletion_need",
            "label": "Multi-year groundwater depletion trend",
            "status": "UNKNOWN",
            "observed": obs_trend_str,
            "criterion": reg_dep["cutoff"],
            "source": reg_dep["source"],
            "calibration_status": reg_dep["calibration_status"],
            "why_mandatory": reg_dep["why_mandatory"],
            "reason": "Missing >=2 wells or >=5-year continuous pre-monsoon trend.",
        }
    elif all(t <= 0.0 for t in valid_trends):
        depletion_gate = {
            "gate_id": "gw_depletion_need",
            "label": "Multi-year groundwater depletion trend",
            "status": "FAIL",
            "observed": obs_trend_str,
            "criterion": reg_dep["cutoff"],
            "source": reg_dep["source"],
            "calibration_status": reg_dep["calibration_status"],
            "why_mandatory": reg_dep["why_mandatory"],
            "reason": "All monitored >=5-year well networks show flat or rising levels (<= 0 m/yr); aquifer depletion need is not established.",
        }
    else:
        depletion_gate = {
            "gate_id": "gw_depletion_need",
            "label": "Multi-year groundwater depletion trend",
            "status": "PASS",
            "observed": obs_trend_str,
            "criterion": reg_dep["cutoff"],
            "source": reg_dep["source"],
            "calibration_status": reg_dep["calibration_status"],
            "why_mandatory": reg_dep["why_mandatory"],
            "reason": (
                f"Agencies diverge ({obs_trend_str}); deep-vs-shallow well conflict requires local audit ({rep_note})."
                if has_conflict
                else f"Observed well trend confirms deepening water table ({obs_trend_str}), Caveat: {rep_note}"
            ),
        }

    def _build_vadose_gate(shallow_sensitive: bool) -> dict[str, Any]:
        reg_vad = THRESHOLD_REGISTRY["vadose_storage_depth"]
        if cg_d is None and gs_d is None:
            return {
                "gate_id": "vadose_storage_depth",
                "label": "Post-monsoon unsaturated storage > 3.0 m bgl",
                "status": "UNKNOWN",
                "observed": "Missing post-monsoon depth",
                "criterion": reg_vad["cutoff"],
                "source": reg_vad["source"],
                "calibration_status": reg_vad["calibration_status"],
                "why_mandatory": reg_vad["why_mandatory"],
                "reason": "Post-monsoon depth-to-water (m bgl) is unavailable in both CGWB and GSDA records.",
            }
        obs_d_str = ", ".join(
            p for p in (
                f"CGWB {cg_d:.2f} m bgl" if cg_d is not None else None,
                f"GSDA {gs_d:.2f} m bgl" if gs_d is not None else None,
            ) if p is not None
        )
        depths_checked = [d for d in (gs_d, cg_d) if d is not None] if shallow_sensitive else [cg_d if cg_d is not None else gs_d]
        if any(d is not None and d <= MIN_VADOSE_DEPTH_M for d in depths_checked):
            return {
                "gate_id": "vadose_storage_depth",
                "label": "Post-monsoon unsaturated storage > 3.0 m bgl",
                "status": "FAIL",
                "observed": obs_d_str,
                "criterion": reg_vad["cutoff"],
                "source": reg_vad["source"],
                "calibration_status": reg_vad["calibration_status"],
                "why_mandatory": reg_vad["why_mandatory"],
                "reason": f"Median post-monsoon depth ({obs_d_str}) is <= {MIN_VADOSE_DEPTH_M:.1f} m bgl, breaching CGWB unsaturated storage requirement.",
            }
        return {
            "gate_id": "vadose_storage_depth",
            "label": "Post-monsoon unsaturated storage > 3.0 m bgl",
            "status": "PASS",
            "observed": obs_d_str,
            "criterion": reg_vad["cutoff"],
            "source": reg_vad["source"],
            "calibration_status": reg_vad["calibration_status"],
            "why_mandatory": reg_vad["why_mandatory"],
            "reason": f"Median post-monsoon depth ({obs_d_str}) exceeds {MIN_VADOSE_DEPTH_M:.1f} m bgl; provisional because local shallow pockets can exist between wells.",
        }

    return {
        "depletion_gate": depletion_gate,
        "vadose_shallow_gate": _build_vadose_gate(shallow_sensitive=True),
        "vadose_deep_gate": _build_vadose_gate(shallow_sensitive=False),
        "has_agency_conflict": has_conflict,
        "coverage_metrics": {
            "cgwb_mapped_wells": cg_mapped,
            "cgwb_trend_wells_ge5yr": cg_trend_n,
            "cgwb_density_per_100km2": cg_dens_100,
            "gsda_mapped_wells": gs_mapped,
            "gsda_trend_wells_ge5yr": gs_trend_n,
            "gsda_density_per_100km2": gs_dens_100,
            "total_mapped_wells": total_w,
            "total_density_per_100km2": tot_dens_100,
            "representativeness_assessment": rep_note,
        },
        "intervention_effectiveness_status": "UNKNOWN — Actual recharge volume, mound recovery, and well benefit are not measured regionally.",
    }


def _evaluate_runoff_gate(row: pd.Series) -> dict[str, Any]:
    run_mm = _safe_float(row.get("run_mm_syr"))
    reg = THRESHOLD_REGISTRY["annual_runoff_context"]
    if run_mm is None:
        return {
            "gate_id": "annual_runoff_context",
            "label": f"Modeled annual runoff >= {MIN_RUNOFF_PROVISIONAL_MM_YR:.0f} mm/yr (provisional floor)",
            "status": "UNKNOWN",
            "observed": "Missing HydroATLAS runoff",
            "criterion": reg["cutoff"],
            "source": reg["source"],
            "calibration_status": reg["calibration_status"],
            "why_mandatory": reg["why_mandatory"],
            "reason": "Catchment runoff estimate unavailable.",
        }
    if run_mm < MIN_RUNOFF_PROVISIONAL_MM_YR:
        return {
            "gate_id": "annual_runoff_context",
            "label": f"Modeled annual runoff >= {MIN_RUNOFF_PROVISIONAL_MM_YR:.0f} mm/yr (provisional floor)",
            "status": "FAIL",
            "observed": f"{run_mm:.1f} mm/yr (modeled HydroATLAS annual mean)",
            "criterion": reg["cutoff"],
            "source": reg["source"],
            "calibration_status": reg["calibration_status"],
            "why_mandatory": reg["why_mandatory"],
            "reason": f"Modeled runoff ({run_mm:.1f} mm/yr) falls below {MIN_RUNOFF_PROVISIONAL_MM_YR:.0f} mm/yr low-yield warning floor.",
        }
    return {
        "gate_id": "annual_runoff_context",
        "label": f"Modeled annual runoff >= {MIN_RUNOFF_PROVISIONAL_MM_YR:.0f} mm/yr (provisional floor)",
        "status": "PASS",
        "observed": f"{run_mm:.1f} mm/yr (modeled HydroATLAS annual mean; uncalibrated for check-dam yield)",
        "criterion": reg["cutoff"],
        "source": reg["source"],
        "calibration_status": reg["calibration_status"],
        "why_mandatory": reg["why_mandatory"],
        "reason": (
            f"Passes conceptual {MIN_RUNOFF_PROVISIONAL_MM_YR:.0f} mm/yr floor ({run_mm:.1f} mm/yr); "
            "PROVISIONAL because HydroATLAS mean annual runoff does not validate 75%-dependable seasonal storm inflow (rejected unimplemented >300 mm figure label)."
        ),
    }


def _evaluate_spatial_gate(
    gate_id: str,
    label: str,
    criterion: str,
    reg_key: str,
    suitable_pct: float,
    suitable_km2: float,
    known_pct: float,
    steep_pct: float,
    zero_means_resolution_gap: bool = False,
) -> dict[str, Any]:
    reg = THRESHOLD_REGISTRY[reg_key]
    if known_pct <= 0.0:
        return {
            "gate_id": gate_id,
            "label": label,
            "status": "UNKNOWN",
            "observed": "0% village-unit soil/slope data",
            "criterion": criterion,
            "source": reg["source"],
            "calibration_status": reg["calibration_status"],
            "why_mandatory": reg["why_mandatory"],
            "reason": "Missing spatial village soil/slope attributes.",
        }
    steep_msg = f" ({steep_pct:.1f}% of basin lies in >15 deg village-mean steep exclusion zone.)" if steep_pct > 0 else ""
    if suitable_pct > 0.0:
        return {
            "gate_id": gate_id,
            "label": label,
            "status": "PASS",
            "observed": f"{suitable_pct:.2f}% ({suitable_km2:.2f} km^2) across village polygon overlay",
            "criterion": criterion,
            "source": reg["source"],
            "calibration_status": reg["calibration_status"],
            "why_mandatory": reg["why_mandatory"],
            "reason": (
                f"Village-polygon screening identifies {suitable_km2:.2f} km^2 ({suitable_pct:.2f}%) matching {criterion} "
                f"(village-unit regional screening ONLY; not site/DEM suitability).{steep_msg}"
            ),
        }
    if zero_means_resolution_gap:
        return {
            "gate_id": gate_id,
            "label": label,
            "status": "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION",
            "observed": f"0.00% village-mean units in 5–15 deg ({known_pct:.1f}% mapped village area)",
            "criterion": criterion,
            "source": reg["source"],
            "calibration_status": reg["calibration_status"],
            "why_mandatory": reg["why_mandatory"],
            "reason": (
                "Zero village-polygon means fall in 5–15 deg, which does NOT prove zero suitable local terrain: "
                "finer 30m DEM analysis or field walkover is required to detect local ridge/gully slopes."
            ),
        }
    return {
        "gate_id": gate_id,
        "label": label,
        "status": "FAIL",
        "observed": f"0.00% across {known_pct:.1f}% village polygon coverage",
        "criterion": criterion,
        "source": reg["source"],
        "calibration_status": reg["calibration_status"],
        "why_mandatory": reg["why_mandatory"],
        "reason": (
            f"No mapped village polygons meet {criterion} at village-mean scale "
            f"(caveat: localized micro-features smaller than village polygons can still exist on 30m DEM).{steep_msg}"
        ),
    }


def assess_watershed_interventions(
    row: pd.Series | dict[str, Any],
    spatial_fractions: dict[str, float] | None = None,
) -> dict[str, Any]:
    """
    Reconciled Version 1 Intervention Screening & Priority Assessment.
    Separates:
      1. Regional Screening Eligibility (PROVISIONAL / UNKNOWN / FAIL)
      2. Comparative Evidence (factual spatial, groundwater, and missing criteria)
      3. Actual Intervention Priority (INDETERMINATE when evidence cannot prove higher benefit)
    """
    r = pd.Series(row) if isinstance(row, dict) else row
    hid = int(r["HYBAS_ID"])
    area_km2 = _safe_float(r.get("sub_area_km2")) or _safe_float(r.get("basin_geom_area_km2")) or 0.0

    if spatial_fractions is None:
        spatial_keys = {
            "basin_area_km2", "n_spatial_units", "mapped_area_km2", "mapped_coverage_pct",
            "unmapped_area_km2", "unmapped_pct", "known_slope_pct", "known_soil_slope_pct",
            "soil_missing_area_pct", "gentle_slope_0_5_pct", "moderate_slope_5_15_pct",
            "steep_exclusion_gt15_pct", "mar_surface_suitable_km2", "mar_surface_suitable_pct",
            "mar_clay_cap_km2", "mar_clay_cap_pct", "swh_unlined_suitable_km2",
            "swh_unlined_suitable_pct", "swh_checkdam_suitable_km2", "swh_checkdam_suitable_pct",
            "swh_seepage_risk_gentle_pct", "swh_contour_suitable_km2", "swh_contour_suitable_pct",
        }
        if pd.notna(r.get("swh_checkdam_suitable_pct")) and pd.notna(r.get("known_soil_slope_pct")):
            sf = {k: float(r[k]) if pd.notna(r[k]) else 0.0 for k in r.index if k in spatial_keys}
        else:
            sf = compute_spatial_unit_fractions(pd.DataFrame(), area_km2)
            sf["mapped_coverage_pct"] = _safe_float(r.get("village_coverage_pct")) or 0.0
    else:
        sf = dict(spatial_fractions)

    cov_gate = _evaluate_coverage_gate(r)
    gw_info = _evaluate_groundwater_evidence(r, area_km2=sf.get("basin_area_km2", area_km2))
    runoff_gate = _evaluate_runoff_gate(r)

    known_soil_slope = float(sf.get("known_soil_slope_pct", 0.0))
    known_slope = float(sf.get("known_slope_pct", 0.0))
    steep_pct = float(sf.get("steep_exclusion_gt15_pct", 0.0))

    inventory_unknown = {
        "gate_id": "existing_infrastructure_inventory",
        "label": "Existing conservation structure saturation audit",
        "status": "UNKNOWN",
        "observed": str(r.get("inventory_status", "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS")),
        "criterion": "Field & MRSAC verification of existing dams, ponds & siltation",
        "reason": "Missing MRSAC inventory must never be treated as zero infrastructure (ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE).",
    }
    wq_unknown = {
        "gate_id": "groundwater_chemical_quality",
        "label": "Groundwater chemical quality safety (EC, Nitrate, Fluoride)",
        "status": "UNKNOWN",
        "observed": "No chemical water quality dataset joined regionally",
        "criterion": "BIS drinking-water limit compliance before recharge",
        "reason": "Regional data cannot confirm recharge source or aquifer chemical safety.",
    }
    fracture_unknown = {
        "gate_id": "subsurface_fracture_lithology",
        "label": "Subsurface fracture & aquifer storativity (VES / GSI)",
        "status": "UNKNOWN",
        "observed": "Aquifer lithology unknown in regional table",
        "criterion": "Confirmed permeable fractured zone beneath topsoil cap",
        "reason": "Topsoil SoilGrids (0–5 cm) cannot detect deep fractures; VES resistivity profiling is mandatory.",
    }
    effectiveness_unknown = {
        "gate_id": "actual_intervention_effectiveness",
        "label": "Site hydrological yield & recharge/storage effectiveness",
        "status": "UNKNOWN",
        "observed": gw_info["intervention_effectiveness_status"],
        "criterion": "In-situ infiltration (K_sat), storage volume, water-table response & riparian balance",
        "reason": "Effectiveness and conservation benefit cannot be quantified from village-scale physical proxies.",
    }

    structures_spec = [
        {
            "id": "percolation_tank_spreading",
            "name": "Percolation Tanks & Surface Spreading",
            "pathway": "MAR",
            "pathway_label": "Groundwater Recharge (MAR)",
            "suitable_pct": float(sf.get("mar_surface_suitable_pct", 0.0)),
            "suitable_km2": float(sf.get("mar_surface_suitable_km2", 0.0)),
            "evidence_unconflicted": not gw_info["has_agency_conflict"],
            "mandatory_gates": [
                cov_gate,
                gw_info["depletion_gate"],
                gw_info["vadose_shallow_gate"],
                _evaluate_spatial_gate(
                    gate_id="spatial_permeable_gentle_heuristic",
                    label="Village-level permeable soil texture proxy (Sand>=280 or Perm.Index>=1.0) on slope<=5 deg",
                    criterion="Sand >= 280 g/kg or dimensionless Perm. Index >= 1.0 AND village-mean slope <= 5.0 deg (PROVISIONAL)",
                    reg_key="recharge_soil_permeability_proxy",
                    suitable_pct=float(sf.get("mar_surface_suitable_pct", 0.0)),
                    suitable_km2=float(sf.get("mar_surface_suitable_km2", 0.0)),
                    known_pct=known_soil_slope,
                    steep_pct=steep_pct,
                ),
            ],
            "unobserved_site_unknowns": [inventory_unknown, wq_unknown, effectiveness_unknown],
            "required_field_evidence": [
                "Measure double-ring infiltrometer K_sat (SoilGrids dimensionless texture index is not K_sat).",
                "Check local well depths and trends across unmonitored villages (point monitoring density is sparse).",
                "Audit existing percolation tanks/check dams on site (MRSAC digital inventory unavailable).",
                "Test runoff silt, EC, nitrate, and fluoride prior to aquifer recharge.",
                *(["Audit deep piezometers vs shallow dug wells to resolve inter-agency trend divergence."] if gw_info["has_agency_conflict"] else []),
            ],
        },
        {
            "id": "subsurface_recharge_shaft",
            "name": "Subsurface Recharge Shafts (Fracture-Targeted)",
            "pathway": "MAR",
            "pathway_label": "Groundwater Recharge (MAR)",
            "suitable_pct": float(sf.get("mar_clay_cap_pct", 0.0)),
            "suitable_km2": float(sf.get("mar_clay_cap_km2", 0.0)),
            "evidence_unconflicted": not gw_info["has_agency_conflict"],
            "mandatory_gates": [
                cov_gate,
                gw_info["depletion_gate"],
                gw_info["vadose_deep_gate"],
                _evaluate_spatial_gate(
                    gate_id="spatial_clay_cap_heuristic",
                    label="Low-permeability topsoil cap on slope<=15 deg (bypass candidate zone)",
                    criterion="Sand < 280 g/kg & Perm. Index < 1.0 AND village-mean slope <= 15.0 deg (PROVISIONAL)",
                    reg_key="recharge_soil_permeability_proxy",
                    suitable_pct=float(sf.get("mar_clay_cap_pct", 0.0)),
                    suitable_km2=float(sf.get("mar_clay_cap_km2", 0.0)),
                    known_pct=known_soil_slope,
                    steep_pct=steep_pct,
                ),
                fracture_unknown,
            ],
            "unobserved_site_unknowns": [inventory_unknown, wq_unknown, effectiveness_unknown],
            "required_field_evidence": [
                "Conduct Vertical Electrical Sounding (VES) along lineaments to verify subsurface fractured rock.",
                "Install silt-trap & chemical pre-filtration testing EC, nitrate, and fluoride.",
                "Inventory private borewells & existing structures within 1.5 km.",
                *(["Investigate opposing shallow vs deep monitoring trends before injection."] if gw_info["has_agency_conflict"] else []),
            ],
        },
        {
            "id": "unlined_farm_pond_or_nala_bund",
            "name": "Unlined Farm Ponds & Earthen Nala Bunds",
            "pathway": "SWH",
            "pathway_label": "Surface Water Harvesting (SWH)",
            "suitable_pct": float(sf.get("swh_unlined_suitable_pct", 0.0)),
            "suitable_km2": float(sf.get("swh_unlined_suitable_km2", 0.0)),
            "evidence_unconflicted": True,
            "mandatory_gates": [
                cov_gate,
                runoff_gate,
                _evaluate_spatial_gate(
                    gate_id="spatial_unlined_clay_heuristic",
                    label="Village-level heavy topsoil clay (Clay>=380 g/kg) on slope<=5 deg",
                    criterion="Topsoil 0–5 cm Clay >= 380 g/kg AND village-mean slope <= 5.0 deg (PROVISIONAL)",
                    reg_key="unlined_farm_pond_clay",
                    suitable_pct=float(sf.get("swh_unlined_suitable_pct", 0.0)),
                    suitable_km2=float(sf.get("swh_unlined_suitable_km2", 0.0)),
                    known_pct=known_soil_slope,
                    steep_pct=steep_pct,
                ),
            ],
            "unobserved_site_unknowns": [
                inventory_unknown,
                effectiveness_unknown,
                {
                    "gate_id": "subsurface_excavation_clay_depth",
                    "label": "Subsurface clay thickness (1.5–3.0 m pit) & pond lining need",
                    "status": "UNKNOWN",
                    "observed": "Only 0–5 cm topsoil SoilGrids mean available",
                    "criterion": "Low-seepage subsoil profile verified by trial pits",
                    "reason": "0–5 cm clay does not measure deep pit seepage or vertisol summer desiccation cracks.",
                },
            ],
            "required_field_evidence": [
                "Dig 1.5–3.0 m trial pits to check subsoil seepage and determine whether pond lining is required.",
                "Survey existing farm ponds and nala bunds (MRSAC digital inventory unavailable).",
                "Model 75%-dependable local catchment inflow and verify downstream riparian allocations.",
            ],
        },
        {
            "id": "check_dam_or_masonry_bund",
            "name": "Check Dams & Masonry-Core Storage",
            "pathway": "SWH",
            "pathway_label": "Surface Water Harvesting (SWH)",
            "suitable_pct": float(sf.get("swh_checkdam_suitable_pct", 0.0)),
            "suitable_km2": float(sf.get("swh_checkdam_suitable_km2", 0.0)),
            "evidence_unconflicted": True,
            "mandatory_gates": [
                cov_gate,
                runoff_gate,
                _evaluate_spatial_gate(
                    gate_id="spatial_checkdam_heuristic",
                    label="Village-level clay retention heuristic (Clay>=280 g/kg) on slope<=5 deg",
                    criterion="Topsoil 0–5 cm Clay >= 280 g/kg AND village-mean slope <= 5.0 deg (PROVISIONAL heuristic)",
                    reg_key="check_dam_clay_heuristic",
                    suitable_pct=float(sf.get("swh_checkdam_suitable_pct", 0.0)),
                    suitable_km2=float(sf.get("swh_checkdam_suitable_km2", 0.0)),
                    known_pct=known_soil_slope,
                    steep_pct=steep_pct,
                ),
            ],
            "unobserved_site_unknowns": [
                inventory_unknown,
                effectiveness_unknown,
                {
                    "gate_id": "stream_bank_and_rock_foundation",
                    "label": "Stream order, bank geometry & hard-rock cutoff foundation",
                    "status": "UNKNOWN",
                    "observed": "1:10,000 drainage lines & bedrock outcrops unmapped regionally",
                    "criterion": "2nd–3rd order stream cross-section with competent rock anchor & spillway clearance",
                    "reason": "Check dams require drainage walkover and foundation sounding, not merely topsoil clay checks.",
                },
            ],
            "required_field_evidence": [
                "Walk 2nd–3rd order streams to inventory existing check dams & audit siltation (>40% silt -> desilt first).",
                "Verify hard-rock cutoff foundation, bank height, and flood spillway sizing.",
                "Model cumulative downstream flow impact to avoid starving downstream reservoirs.",
            ],
        },
        {
            "id": "contour_trench_gully_plug",
            "name": "Contour Trenches & Gully Plugs",
            "pathway": "SWH",
            "pathway_label": "Surface Water Harvesting (SWH)",
            "suitable_pct": float(sf.get("swh_contour_suitable_pct", 0.0)),
            "suitable_km2": float(sf.get("swh_contour_suitable_km2", 0.0)),
            "evidence_unconflicted": True,
            "mandatory_gates": [
                cov_gate,
                runoff_gate,
                _evaluate_spatial_gate(
                    gate_id="spatial_moderate_hillslope",
                    label="Village-level moderate hillside slope (5 deg < slope <= 15 deg)",
                    criterion="5.0 deg < village-mean slope <= 15.0 deg (PROVISIONAL hillside zone)",
                    reg_key="topographic_slope_bands",
                    suitable_pct=float(sf.get("swh_contour_suitable_pct", 0.0)),
                    suitable_km2=float(sf.get("swh_contour_suitable_km2", 0.0)),
                    known_pct=known_slope,
                    steep_pct=steep_pct,
                    zero_means_resolution_gap=True,
                ),
            ],
            "unobserved_site_unknowns": [
                inventory_unknown,
                effectiveness_unknown,
                {
                    "gate_id": "dem_micro_topography_and_tenure",
                    "label": "30m DEM micro-slope breaks, regolith depth & common-land tenure",
                    "status": "UNKNOWN",
                    "observed": "Only village polygon mean slope (~7 km^2 avg) evaluated regionally",
                    "criterion": "Field-verified ridge-to-valley slopes & Gram Sabha / Forest consent",
                    "reason": "Localized sloped ridges inside otherwise flat villages cannot be resolved from village means.",
                },
            ],
            "required_field_evidence": [
                "Verify ridge slopes directly on 30m DEM / site walkover (avoid >15 deg slopes).",
                "Inventory existing contour trenches and boulder gully plugs before planning new works.",
                "Confirm community or Forest Department land clearance on upper slopes.",
            ],
        },
    ]

    evaluated: list[dict[str, Any]] = []
    for spec in structures_spec:
        mgates = spec["mandatory_gates"]
        elig = _combine_eligibility_gates(mgates)
        failed = [g for g in mgates if g["status"] == "FAIL"]
        passed = [g for g in mgates if g["status"] == "PASS"]
        unknown_m = [g for g in mgates if g["status"] in ("UNKNOWN", "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION")]
        all_unknowns = unknown_m + spec["unobserved_site_unknowns"]

        if elig == "PROVISIONAL":
            why_elig = (
                f"PROVISIONAL screening eligibility across {spec['suitable_km2']:.2f} km^2 ({spec['suitable_pct']:.2f}% of watershed polygon via village overlay). "
                "Not a confirmed engineering design: relies on uncalibrated regional soil/runoff proxies, and field/site conditions remain UNKNOWN."
                + (" Groundwater agency trend conflict also requires field verification." if not spec["evidence_unconflicted"] else "")
            )
            priority_status = "INDETERMINATE"
            why_priority = (
                "Cannot assign comparative intervention priority: village-scale area share alone does not quantify water-storage/recharge volume, cost, demand deficit, or site feasibility."
            )
        elif elig == "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION":
            why_elig = (
                "NOT IDENTIFIED AT CURRENT SPATIAL RESOLUTION: zero village-polygon means fall in 5–15 deg slope, which does not prove zero suitable local terrain "
                "(requires 30m DEM slope extraction or on-site walkover)."
            )
            priority_status = "UNKNOWN_SPATIAL_RESOLUTION"
            why_priority = "Cannot be evaluated or prioritized from coarse village-polygon means alone; finer 30m DEM or field inspection required."
        elif elig == "UNKNOWN":
            why_elig = (
                "UNKNOWN screening eligibility: mandatory regional evidence is missing/unverified ("
                + "; ".join(g["label"] for g in unknown_m)
                + ")."
            )
            priority_status = "UNKNOWN_DATA_GAP"
            why_priority = "Cannot be prioritized until missing mandatory physical evidence is verified on site."
        else:
            why_elig = (
                "FAIL at regional screening: mandatory constraint(s) not satisfied ("
                + "; ".join(g["label"] for g in failed)
                + ")."
            )
            priority_status = "EXCLUDED_AT_SCREENING"
            why_priority = "Excluded below provisionally eligible structures due to failed mandatory physical screening condition(s)."

        evaluated.append(
            {
                "id": spec["id"],
                "name": spec["name"],
                "pathway": spec["pathway"],
                "pathway_label": spec["pathway_label"],
                "regional_screening_eligibility": elig,
                "actual_intervention_priority": priority_status,
                "priority_rationale": why_priority,
                "suitable_village_area_pct": round(spec["suitable_pct"], 2),
                "suitable_village_area_km2": round(spec["suitable_km2"], 4),
                "evidence_unconflicted": bool(spec["evidence_unconflicted"]),
                "gates": mgates + spec["unobserved_site_unknowns"],
                "supporting_indicators": [
                    {
                        "gate_id": g["gate_id"],
                        "indicator": g["label"],
                        "observed": g["observed"],
                        "criterion": g["criterion"],
                        "calibration_status": g.get("calibration_status", ""),
                        "source": g.get("source", ""),
                    }
                    for g in passed
                ],
                "failed_conditions": [
                    {"condition": g["label"], "observed": g["observed"], "reason": g["reason"], "source": g.get("source", "")}
                    for g in failed
                ],
                "unknown_conditions": [
                    {"condition": g["label"], "observed": g["observed"], "reason": g["reason"]}
                    for g in all_unknowns
                ],
                "why_qualifies": why_elig,
                "required_field_evidence": spec["required_field_evidence"],
            }
        )

    provisional_list = [s for s in evaluated if s["regional_screening_eligibility"] == "PROVISIONAL"]
    provisional_count = len(provisional_list)

    # Layer 2: Strictly factual Comparative Evidence across PROVISIONAL options (no forced priority claims!)
    comparative_evidence = {
        "eligible_options_count": provisional_count,
        "comparable_regional_metrics": [
            {
                "structure": s["name"],
                "pathway": s["pathway"],
                "village_screening_area_pct": s["suitable_village_area_pct"],
                "village_screening_area_km2": s["suitable_village_area_km2"],
                "groundwater_agency_conflict": not s["evidence_unconflicted"],
            }
            for s in provisional_list
        ],
        "missing_comparative_criteria": [
            "Quantified seasonal recharge or storage volume (m^3/year) & conservation benefit",
            "Existing conservation structure count, capacity, & siltation status (MRSAC inventory UNKNOWN)",
            "In-situ hydraulic conductivity K_sat, subsurface fracture VES, and excavation bed clay depth",
            "75%-dependable sub-basin stream runoff yield & downstream riparian demand",
            "Site capital cost & community land-access status",
        ],
        "priority_comparability_verdict": (
            "INDETERMINATE: Area share (%) across village polygons reflects how widespread a land/slope zone is, NOT which intervention yields greater water-conservation benefit. "
            "Different structure types also apply to distinct terrain/hydrological zones (aquifer depletion vs valley storage vs hillslopes)."
            if provisional_count > 1
            else (
                "SINGLE_PROVISIONAL_OPTION: Only one structure meets regional screening criteria provisionally; field verification and site sizing remain mandatory."
                if provisional_count == 1
                else "NO_PROVISIONAL_OPTIONS: All candidate options either failed mandatory regional constraints or lack mandatory evidence."
            )
        ),
    }

    if provisional_count > 1:
        overall_priority_status = "INDETERMINATE_AMONG_ELIGIBLE"
        overall_summary = (
            f"{provisional_count} structures achieve PROVISIONAL regional screening eligibility "
            f"({', '.join(s['name'] for s in provisional_list)}), while Actual Intervention Priority is INDETERMINATE: "
            "available regional data cannot justify ranking one structure's hydrological benefit above another without site & hydrological yield surveys."
        )
    elif provisional_count == 1:
        only = provisional_list[0]
        overall_priority_status = "SINGLE_PROVISIONAL_CANDIDATE"
        overall_summary = (
            f"Only {only['name']} meets PROVISIONAL regional screening eligibility ({only['suitable_village_area_pct']:.1f}% village-unit area); "
            "ranking among competing eligible options does not arise, though field verification remains mandatory."
        )
    else:
        overall_priority_status = "NO_ELIGIBLE_OPTIONS"
        overall_summary = (
            "No evaluated intervention structure is regionally eligible (options failed mandatory physical constraints or remain UNKNOWN due to missing evidence)."
        )

    order_map = {
        "PROVISIONAL": 0,
        "NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION": 1,
        "UNKNOWN": 2,
        "FAIL": 3,
    }
    evaluated.sort(
        key=lambda x: (
            order_map[x["regional_screening_eligibility"]],
            -x["suitable_village_area_pct"],
            x["name"],
        )
    )

    return {
        "hybas_id": hid,
        "watershed_name": str(r.get("unique_area_label", r.get("display_area_name", f"Watershed {hid}"))),
        "district": str(r.get("district", "Maharashtra")),
        "priority_tier": str(r.get("consensus_priority_tier_revised", "")),
        "spatial_resolution_metadata": SPATIAL_RESOLUTION_METADATA,
        "coverage_and_confidence": {
            "spatial_polygon_mapping_coverage": {
                "mapped_pct": sf.get("mapped_coverage_pct", 0.0),
                "mapped_km2": sf.get("mapped_area_km2", 0.0),
                "basin_km2": sf.get("basin_area_km2", area_km2),
                "n_village_polygons": int(sf.get("n_spatial_units", 0)),
                "unmapped_unknown_pct": sf.get("unmapped_pct", 0.0),
                "soil_missing_pct": sf.get("soil_missing_area_pct", 0.0),
                "note": "Spatial polygon overlap ONLY (Census/Revenue villages); does not imply field verification or groundwater well coverage.",
            },
            "groundwater_monitoring_coverage": gw_info["coverage_metrics"],
            "infrastructure_inventory_status": {
                "status": str(r.get("inventory_status", "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS")),
                "confidence": str(r.get("inventory_confidence", "UNKNOWN")),
                "policy": str(r.get("inventory_data_policy", "ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE")),
            },
        },
        "groundwater_assessment": {
            "groundwater_depletion_status": gw_info["depletion_gate"],
            "physical_vadose_suitability_shallow": gw_info["vadose_shallow_gate"],
            "physical_vadose_suitability_deep": gw_info["vadose_deep_gate"],
            "intervention_effectiveness": gw_info["intervention_effectiveness_status"],
            "conflict_class": str(r.get("conflict_class", "UNAVAILABLE")),
            "has_agency_conflict": gw_info["has_agency_conflict"],
        },
        "spatial_unit_screening_summary": sf,
        "comparative_evidence": comparative_evidence,
        "overall_priority_status": overall_priority_status,
        "overall_summary": overall_summary,
        "provisional_eligible_count": provisional_count,
        "interventions": evaluated,
        "screening_disclaimer": (
            "REGIONAL_VILLAGE_UNIT_SCREENING_ONLY: Outputs reflect provisional regional screening over Census village polygons and sparse monitoring wells. "
            "They do not measure intervention effectiveness, identify construction sites, establish structure priority across distinct pathways, or authorize construction."
        ),
    }


def assess_watershed_by_id(
    hybas_id: int,
    project_root: Path | None = None,
) -> dict[str, Any]:
    """Load real Maharashtra project datasets and assess one watershed end-to-end."""
    if project_root is None:
        project_root = get_project_root()

    processed_dir = project_root / "data" / "processed"
    df_eval = pd.read_csv(processed_dir / "jaldrishti_phase7_evidence_assessment.csv")
    df_v2 = pd.read_csv(processed_dir / "jaldrishti_watersheds_with_village_indicators_v2.csv")
    df_audit = pd.read_csv(processed_dir / "jaldrishti_consensus_priority_audit.csv")
    df_infra = pd.read_csv(processed_dir / "jaldrishti_infrastructure_by_catchment.csv")
    df_names = pd.read_csv(processed_dir / "jaldrishti_catchment_geographic_names.csv")
    df_v3 = pd.read_csv(processed_dir / "v3" / "jaldrishti_gw_agency_stratified_v3.csv")

    spatial_csv = processed_dir / "v3" / "jaldrishti_intervention_spatial_v1.csv"
    if not spatial_csv.is_file():
        df_sp = build_intervention_spatial_ledger(project_root=project_root, write_csv=True)
    else:
        df_sp = pd.read_csv(spatial_csv)

    row_eval = df_eval[df_eval["HYBAS_ID"] == int(hybas_id)]
    if row_eval.empty:
        raise KeyError(f"HYBAS_ID {hybas_id} not found in Maharashtra 518-watershed dataset.")

    merged = (
        row_eval
        .merge(df_v2[["HYBAS_ID", "run_mm_syr", "village_slope_mean_deg", "village_clay_0_5cm_g_kg", "village_sand_0_5cm_g_kg", "village_infiltration_proxy"]], on="HYBAS_ID", how="left")
        .merge(df_audit[["HYBAS_ID", "village_coverage_pct", "village_coverage_flag"]], on="HYBAS_ID", how="left")
        .merge(df_infra[["HYBAS_ID", "inventory_status", "inventory_confidence", "inventory_data_policy"]], on="HYBAS_ID", how="left")
        .merge(df_names[["HYBAS_ID", "district", "taluka", "display_area_name"]], on="HYBAS_ID", how="left")
        .merge(
            df_v3[
                [
                    "HYBAS_ID", "cgwb_trend_well_count", "cgwb_trend_median_m_yr", "cgwb_post_wl_median_mbgl",
                    "gsda_trend_well_count", "gsda_trend_median_m_yr", "gsda_post_wl_median_mbgl", "conflict_class",
                ]
            ],
            on="HYBAS_ID",
            how="left",
        )
    )
    sp_row = df_sp[df_sp["HYBAS_ID"] == int(hybas_id)]
    sf = sp_row.iloc[0].to_dict() if not sp_row.empty else None
    return assess_watershed_interventions(merged.iloc[0], spatial_fractions=sf)


def assess_all_watersheds(project_root: Path | None = None) -> pd.DataFrame:
    """Run reconciled assessment across all 518 Maharashtra watersheds."""
    if project_root is None:
        project_root = get_project_root()

    processed_dir = project_root / "data" / "processed"
    df_eval = pd.read_csv(processed_dir / "jaldrishti_phase7_evidence_assessment.csv")
    df_v2 = pd.read_csv(processed_dir / "jaldrishti_watersheds_with_village_indicators_v2.csv")
    df_audit = pd.read_csv(processed_dir / "jaldrishti_consensus_priority_audit.csv")
    df_infra = pd.read_csv(processed_dir / "jaldrishti_infrastructure_by_catchment.csv")
    df_names = pd.read_csv(processed_dir / "jaldrishti_catchment_geographic_names.csv")
    df_v3 = pd.read_csv(processed_dir / "v3" / "jaldrishti_gw_agency_stratified_v3.csv")

    spatial_csv = processed_dir / "v3" / "jaldrishti_intervention_spatial_v1.csv"
    if not spatial_csv.is_file():
        df_sp = build_intervention_spatial_ledger(project_root=project_root, write_csv=True)
    else:
        df_sp = pd.read_csv(spatial_csv)

    merged = (
        df_eval
        .merge(df_v2[["HYBAS_ID", "run_mm_syr", "village_slope_mean_deg", "village_clay_0_5cm_g_kg", "village_sand_0_5cm_g_kg", "village_infiltration_proxy"]], on="HYBAS_ID", how="left")
        .merge(df_audit[["HYBAS_ID", "village_coverage_pct", "village_coverage_flag"]], on="HYBAS_ID", how="left")
        .merge(df_infra[["HYBAS_ID", "inventory_status", "inventory_confidence", "inventory_data_policy"]], on="HYBAS_ID", how="left")
        .merge(df_names[["HYBAS_ID", "district", "taluka", "display_area_name"]], on="HYBAS_ID", how="left")
        .merge(
            df_v3[
                [
                    "HYBAS_ID", "cgwb_trend_well_count", "cgwb_trend_median_m_yr", "cgwb_post_wl_median_mbgl",
                    "gsda_trend_well_count", "gsda_trend_median_m_yr", "gsda_post_wl_median_mbgl", "conflict_class",
                ]
            ],
            on="HYBAS_ID",
            how="left",
        )
    )
    sp_map = {int(r["HYBAS_ID"]): r for r in df_sp.to_dict(orient="records")}

    summary_rows = []
    for _, row in merged.iterrows():
        hid = int(row["HYBAS_ID"])
        res = assess_watershed_interventions(row, spatial_fractions=sp_map.get(hid))
        elig_opts = [s["name"] for s in res["interventions"] if s["regional_screening_eligibility"] == "PROVISIONAL"]
        summary_rows.append(
            {
                "HYBAS_ID": hid,
                "watershed_name": res["watershed_name"],
                "overall_priority_status": res["overall_priority_status"],
                "provisional_eligible_count": res["provisional_eligible_count"],
                "provisional_options": " | ".join(elig_opts) if elig_opts else "None",
                "summary": res["overall_summary"],
            }
        )
    return pd.DataFrame(summary_rows)


def format_assessment_report(assessment: dict[str, Any]) -> str:
    """Format the separated eligibility, comparative evidence, and priority explanation report."""
    cov = assessment["coverage_and_confidence"]
    sp_cov = cov["spatial_polygon_mapping_coverage"]
    gw_cov = cov["groundwater_monitoring_coverage"]
    inv_cov = cov["infrastructure_inventory_status"]
    gw = assessment["groundwater_assessment"]

    lines = [
        f"Watershed: {assessment['watershed_name']} (HYBAS_ID {assessment['hybas_id']})",
        f"1. REGIONAL SCREENING PRIORITY VERDICT: {assessment['overall_priority_status']} — {assessment['overall_summary']}",
        "",
        "2. COVERAGE & CONFIDENCE (SEPARATED):",
        (
            f"  - Spatial Polygon Mapping Coverage (village boundaries only, NOT site/well verification): "
            f"{sp_cov['mapped_pct']:.1f}% ({sp_cov['mapped_km2']:.2f} / {sp_cov['basin_km2']:.2f} km^2 across {sp_cov['n_village_polygons']} Census village polygons; "
            f"{sp_cov['unmapped_unknown_pct']:.1f}% unmapped; {sp_cov['soil_missing_pct']:.1f}% missing soil)"
        ),
        (
            f"  - Groundwater Monitoring Coverage: CGWB {gw_cov['cgwb_mapped_wells']} wells ({gw_cov['cgwb_trend_wells_ge5yr']} >=5yr; {gw_cov['cgwb_density_per_100km2']:.2f}/100 km^2) | "
            f"GSDA {gw_cov['gsda_mapped_wells']} wells ({gw_cov['gsda_trend_wells_ge5yr']} >=5yr; {gw_cov['gsda_density_per_100km2']:.2f}/100 km^2) -> {gw_cov['representativeness_assessment']}"
        ),
        f"  - Conservation Infrastructure Inventory: {inv_cov['status']} (Confidence: {inv_cov['confidence']}; Policy: {inv_cov['policy']})",
        "",
        "3. GROUNDWATER SEPARATION (DEPLETION vs SUITABILITY vs EFFECTIVENESS):",
        f"  - Depletion Need: [{gw['groundwater_depletion_status']['status']}] {gw['groundwater_depletion_status']['observed']}",
        f"  - Vadose Physical Suitability (Shallow / Deep >3m): [{gw['physical_vadose_suitability_shallow']['status']} / {gw['physical_vadose_suitability_deep']['status']}] {gw['physical_vadose_suitability_shallow']['observed']}",
        f"  - Intervention Effectiveness: {gw['intervention_effectiveness']}",
        "",
        "4. STRUCTURE EVALUATIONS (ELIGIBILITY | COMPARATIVE EVIDENCE | PRIORITY):",
    ]
    for s in assessment["interventions"]:
        lines.append(
            f"- {s['name']} [{s['pathway']}] | Eligibility: {s['regional_screening_eligibility']} | "
            f"Priority: {s['actual_intervention_priority']} | Village Screening Area: {s['suitable_village_area_pct']:.2f}% ({s['suitable_village_area_km2']:.2f} km^2)"
        )
        lines.append(f"  Eligibility rationale: {s['why_qualifies']}")
        lines.append(f"  Priority rationale: {s['priority_rationale']}")
        if s["supporting_indicators"]:
            lines.append("  Supporting regional indicators: " + "; ".join(f"{x['indicator']} = {x['observed']} [{x['calibration_status']}]" for x in s["supporting_indicators"]))
        if s["failed_conditions"]:
            lines.append("  Failed conditions: " + "; ".join(f"{x['condition']} ({x['observed']})" for x in s["failed_conditions"]))
        lines.append("  Unknown conditions: " + "; ".join(x["condition"] for x in s["unknown_conditions"]))
        lines.append("  Required field evidence: " + " ".join(s["required_field_evidence"]))

    lines.append("")
    lines.append(f"5. COMPARATIVE EVIDENCE VERDICT: {assessment['comparative_evidence']['priority_comparability_verdict']}")
    lines.append(assessment["screening_disclaimer"])
    return "\n".join(lines)


__all__ = [
    "SPATIAL_RESOLUTION_METADATA",
    "THRESHOLD_REGISTRY",
    "assess_all_watersheds",
    "assess_watershed_by_id",
    "assess_watershed_interventions",
    "build_intervention_spatial_ledger",
    "compute_spatial_unit_fractions",
    "format_assessment_report",
]
