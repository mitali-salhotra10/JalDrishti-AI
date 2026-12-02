"""Runner script for Stage 2 v3 agency-stratified groundwater recovery and conflict ledger."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from jaldrishti.gw_validation_v3 import build_agency_stratified_gw_v3


def main() -> int:
    basin_df, station_ledger, diag = build_agency_stratified_gw_v3(
        project_root=ROOT, write_outputs=True
    )
    wf = diag["waterfall"]
    print("=" * 72)
    print("JALDRISHTI-AI STAGE 2 (v3) GROUNDWATER VALIDATION SUMMARY")
    print("=" * 72)
    print(
        f"GSDA Waterfall: {wf['raw_total']} -> {wf['in_2015_2024_window']} (2015-24) -> "
        f"{wf['valid_water_level']} (wl>=0) -> {wf['in_basin_coverage']} (in-basin) -> "
        f"{wf['trend_eligible']} eligible (+{wf['excluded_short_total']} short-record)"
    )
    print(
        f"Basins with valid trend: {diag['basins_with_any_trend']}/518 "
        f"(CGWB={diag['basins_with_cgwb_trend']}, GSDA={diag['basins_with_gsda_trend']})"
    )
    print("Conflict class distribution:", diag["conflict_counts"])
    for item in diag["concordance"]:
        print(
            f"  {item['comparison']}: N={item['n_basins']}, "
            f"rho={item['spearman_rho']:.4f}, p={item['p_value']:.2e}"
        )
    print(
        f"Saved outputs: data/processed/v3/jaldrishti_gw_agency_stratified_v3.csv "
        f"({len(basin_df)}x{len(basin_df.columns)}), "
        f"gw_station_exclusion_ledger_v3.csv ({len(station_ledger)}x{len(station_ledger.columns)})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
