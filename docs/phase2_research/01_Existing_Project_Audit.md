# Document 1 — Existing Project Technical and Scientific Audit

**Scope:** Complete read-only audit of the JalDrishti-AI codebase, raw/processed datasets, tests, and documentation (`c:\Users\MITALI SALHOTRA\OneDrive\Desktop\JalDrishti`).  
**Verification Basis:** Direct file reads, in-memory Python statistical checks, SHA-256 verification, and `pytest tests/ -q` (**56 passed in 28.39s**).

---

## 1. Verification of Reported Phase 1 / Overhaul Claims

| Reported Claim | Verification Status | Observed Facts in Workspace |
|---|---|---|
| **518-catchment explainability ledger (`518 × 66`)** | **Verified (implemented, needs independent scientific audit)** | `data/processed/jaldrishti_catchment_proof_ledger.csv` has `518` rows × `66` cols. Reconstructs `score_S2_AHP_Expert` within `0.0100`. Inherits upstream unit/gating flaws (see §4). |
| **Four-pillar & 13-indicator decomposition** | **Verified mathematically; scientifically flawed inputs** | Exact additive decomposition verified (`atol=0.05`). However, `village_cropland_pct` vs `natural_veg_pct` (`r = -0.967`, VIF 38.1 / 33.6) and `rainfall` vs `run_mm_syr` (`r = 0.896`, VIF 21.6 / 17.8) cause severe collinearity. |
| **Seven MCDA scenarios** | **Partially accurate (6 distinct scores + 1 filtered)** | `S1..S5, S7` cover all 518 basins; `S6_Robust_Core_Ex_Border` covers 402 basins (`>=90%` coverage). `S2` and `S7` correlate at `rho = 0.9936` (near-duplicate). `S3` is excluded from Consensus Tier 1 due to coastal bias. |
| **Groundwater reliability metrics** | **Partially implemented (major GSDA gap)** | Trends computed ONLY from CGWB (`1,936` wells -> `355` basins). `4,090` GSDA wells (`3,761` with `>=5yr` trend in-memory) were used ONLY for well counts (`459` basins), leaving `101` GSDA-monitored basins with `gw_depth_trend = NaN`. |
| **MAR and SWH rule-gate traces** | **Verified as faithful to code, NOT hydrogeologically sufficient** | Traces faithfully mirror `triangulate_groundwater_and_infrastructure.py`, which lacks soil-permeability gating for MAR, lacks slope/runoff/waterbody gating for SWH, and lacks aquifer/depth/quality checks. |
| **Consensus & boundary-coverage caveats** | **Verified** | `border_edge_caveat_flag` correctly flags `116` basins (`<90%` coverage or non-`full_coverage`), including Tier 1 basin `4080031450` (`3.54%` coverage). |
| **Five Streamlit workspaces** | **Verified** | `Overview`, `Priority Map`, `District View`, `Compare`, `All Results & Dossiers` render in `AppTest` with zero exceptions. |
| **56 passing automated tests** | **Verified** | `python -m pytest tests/ -q` returned `56 passed in 28.39s`. |
| **4 SHA-256-locked baseline files unaltered** | **Verified** | All 4 baseline SHA-256 digests (`mcda_scenario_rankings.csv`, `consensus_priority_audit.csv`, `watersheds_with_village_indicators_v2.csv`, `scored_watersheds.shp`) match `BASELINE_HASHES` byte-for-byte. |

---

## 2. Component Classification Matrix

| Component | Classification | Supporting Evidence |
|---|---|---|
| Catchment geometry (`HydroATLAS` Level 8, 518 polygons) | **Implemented and verified** | Valid Polygon/MultiPolygon in `EPSG:4326`; `sub_area_km2` matches UTM 43N geometry area (`r > 0.999`). |
| Village-to-catchment area-weighted overlay (`44,468` villages) | **Implemented and verified** | `src/jaldrishti/spatial_aggregation.py`; cross-scale check vs HydroATLAS (`ele`, `slp`, `pre`) passes on 402 full-coverage basins. |
| GEE Terrain & SoilGrids export (`export_village_terrain_soil_gee.py`) | **Implemented but not independently validated** | Pulls 2000 SRTMGL1 & SoilGrids 250m; no local Indian soil-profile validation against NBSS&LUP/SLUSI. |
| Soil texture mass-balance check (`Sand+Clay+Silt=1000`) | **Implemented and verified** | Zero violations across 517 village-covered basins. |
| Infiltration proxy (`village_infiltration_proxy`) | **Implemented with unit & formula contradiction** | Code computes dimensionless `(Sand+0.5*Silt)/(Clay+1)`; UI/docs label it `cm/hr` and `docs/20` prints a fake Saxton-Rawls formula. |
| 13-Indicator Four-Pillar MCDA (`mcda_sensitivity_engine.py`) | **Implemented but not independently validated** | Reproducible scores, but high VIF (`<= 38.1`), arbitrary within-pillar weights, single-year 2025 anomaly, and uncalibrated AHP matrix. |
| Consensus Tier 1 rule (`consensus_audit_engine.py`) | **Implemented with methodological flaw** | Counts `S2` & `S7` (`rho=0.9936`) as 2 independent votes out of 5; conflates S4/S5 divergence with general priority. |
| CGWB groundwater harmonization & Theil-Sen pipeline | **Implemented and verified (for CGWB only)** | 43,752 rows, 1,936 stations (2015–2023), exclusion ledger present, 355 basins with `>=5yr` May/Jun trends. |
| GSDA groundwater time-series trend integration | **Missing / Partially implemented** | Raw CSV (`636,605` rows, 1970–2025) is present and counted in `triangulate_groundwater_and_infrastructure.py`, but excluded from trend estimation (`validate_independent_evidence.py`). |
| MAR & SWH intervention screening (`triangulate_...py`) | **Implemented but hydrogeologically incomplete** | MAR gates ignore clay/sand/aquifer/depth/quality; SWH gates ignore slope upper limit, drainage/runoff, and existing water bodies. |
| Existing infrastructure inventory (`MRSAC Jalyukt Shivar`) | **Missing (Blocked by intranet; Zero-Fabrication enforced)** | All 518 basins tagged `INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS`; Cat B = 0. Open alternatives (Water Bodies Census, Yuktdhara) not yet integrated. |
| Explainability ledger & Dashboard (`explainability_engine.py`, `app.py`) | **Implemented and verified against baseline code** | Exact reconstruction (`diff <= 0.01`); 5 workspaces & checklists pass tests, but display `cm/hr` mislabeling inherited from upstream. |
| Multi-state / India-wide ingestion & calibration | **Planned but not implemented** | Hardcoded MH lat/lon bounds (`15.6–22.1`, `72.6–80.9`), `EPSG:32643`, hardcoded MH `WORKSPACE` paths in scripts. |

---

## 3. Complete File Inventory

| File | Purpose | Current Implementation | Dependencies | Identified Limitations | Proposed Action |
|---|---|---|---|---|---|
| `app.py` | 5-workspace Streamlit workbench | 797 lines; loads merged CSVs/SHP + proof ledger; Folium map, Plotly charts, checklist export | `streamlit`, `geopandas`, `folium`, `plotly`, `explainability_engine.py`, `data/processed/*` | Labels `village_infiltration_proxy` as `cm/hr`; `st_folium` uses deprecated `use_container_width`; relies on static MH paths | Fix `cm/hr` label to dimensionless index; add GW reliability & multi-agency trend UI; parameterize state config |
| `src/jaldrishti/spatial_aggregation.py` | Area-weighted village-to-basin overlay | 262 lines; UTM `EPSG:32643` intersection, sliver filter `>1e-4 km²`, coverage flags | `geopandas`, `shapely`, `numpy`, `pandas` | Hardcoded `EPSG:32643` (valid only for ~72–78°E, wrong for NE/East India); single-state paths | Parameterize UTM/Albers equal-area CRS (`EPSG:7755` India LCC or dynamic UTM) & state manifest |
| `src/jaldrishti/mcda_framework.py` | Initial 3-scheme MCDA (`Equal`, `AHP`, `Entropy`) | 344 lines; writes `jaldrishti_watersheds_mcda_scores.*` & `docs/MCDA_SENSITIVITY_REPORT.md` | `numpy`, `pandas`, `geopandas`, `scipy`, `matplotlib` | Superseded by `mcda_sensitivity_engine.py`; duplicated normalization/entropy code | Deprecate or unify shared math primitives with `mcda_sensitivity_engine.py` |
| `src/jaldrishti/mcda_sensitivity_engine.py` | 7-scenario MCDA engine | 370 lines; computes S1–S7 scores/ranks & `jaldrishti_mcda_scenario_rankings.csv` | `numpy`, `pandas`, `scipy` | `S4` calls `standard_min_max` bypassing `norm_dict`; `S2/S7` near-duplicate; high-VIF inputs; hardcoded CR comment `0.0015` | Deduplicate scenarios; replace `2025` anomaly; test VIF-pruned & CRITIC benchmarks in v2 |
| `src/jaldrishti/consensus_audit_engine.py` | Consensus tiering & 20-basin shortlists | 179 lines; 5-scenario median rank (`S1,S2,S4,S5,S7`), Tier 1/2/3, shortlists | `numpy`, `pandas`, `scipy` | Comment says 6 scenarios while code uses 5; double-counts AHP (`S2`+`S7`); allows `3.54%` border basin into Tier 1 | Decouple S4/S5 from general stress consensus; enforce minimum coverage gate before Tier 1 |
| `src/jaldrishti/explainability_engine.py` | Per-catchment math proof ledger | 328 lines; 4-pillar & 13-indicator contributions + MAR/SWH traces | `mcda_sensitivity_engine.py`, `data/processed/*` | Prints `cm/hr` for dimensionless `infiltration_proxy`; reflects current incomplete MAR/SWH gates | Fix unit string; propagate GSDA+CGWB combined reliability & uncertainty bounds |
| `scripts/export_village_terrain_soil_gee.py` | GEE extraction of SRTM & SoilGrids | 232 lines; exports village CSVs to Drive | `earthengine-api` | Hardcoded GEE project `jaldrishti-508107`, MH village asset, legacy 2000 SRTMGL1 | Upgrade to Copernicus DEM `GLO-30`; parameterize state GEE asset |
| `scripts/build_village_integrated_indicators.py` | Merge 4 village raw CSVs | 257 lines; computes CV, drought `<75%`, USDA texture, `infiltration_proxy` | `pandas`, `numpy`, raw village CSVs | Hardcoded Windows `WORKSPACE` path; hardcoded prose counts in auto-report; heuristic `infiltration_proxy` | Replace hardcoded path with `get_project_root()`; implement Saxton-Rawls `Ksat` alongside texture ratio |
| `scripts/harmonize_cgwb_observations.py` | Harmonize CGWB raw CSVs | 251 lines; cleans 1991–2025 CGWB into 14-col schema (2015–2023 actual data) | `pandas`, `numpy`, CGWB raw CSVs | Hardcoded MH lat/lon bounds; sets `aquifer_type="Unknown"` despite NAQUIM availability | Parameterize state bounds; preserve `Basin`/`River` & merge aquifer/well-type metadata |
| `scripts/validate_independent_evidence.py` | Well-level Theil-Sen & MAR validation | 508 lines; May/Jun pre-monsoon Theil-Sen (`>=5 yr`) + Nov recharge | `geopandas`, `scipy`, CGWB CSV | Ingests ONLY CGWB; silently skips stations without May/Jun data (375 -> 370); ignores well clustering | Ingest GSDA + CGWB separated by well depth/aquifer; add seasonal Mann-Kendall & spatial weighting |
| `scripts/triangulate_groundwater_and_infrastructure.py` | Multi-agency counts & MAR/SWH screening | 297 lines; maps CGWB+GSDA counts; writes `phase7_evidence_assessment.csv` | `geopandas`, `pandas`, CGWB, GSDA, audit CSV | Uses CGWB-only trends; MAR lacks clay/sand/aquifer/quality gate; SWH lacks slope/waterbody gate; Tier 1 `4080031450` (`3.5%` cov) leaks into Tier 1 | Upgrade MAR/SWH gates with lithology, depth, quality, slope, and Water Bodies Census |
| `scripts/generate_dpr_screening_sheets.py` | Batch generates 87 DPR `.md` sheets | 274 lines; outputs `reports/dpr_screening_sheets/*` | `pandas`, `data/processed/*` | Labels `infiltration_proxy` as `cm/hr` (and omits `taluka`/`district` from `build_mar_sheet`) | Sync with geographic names & corrected `Ksat`/unit labels |
| `scripts/verify_watershed_indicators_v2.py` | Post-aggregation QA audit | 147 lines; checks 518 IDs, UTM area, cross-scale correlation | `geopandas`, `scipy` | Hardcoded Windows `WORKSPACE` path; markdown table puts `%` under `Threshold` header | Fix hardcoded path & table column bug |
| `scripts/run_spatial_pipeline.py` / root wrappers | Thin CLI forwarders | 10–18 lines each | `src/jaldrishti/` | Duplicate entrypoints (`jaldrishti_spatial_aggregation.py`, `export_village_terrain_soil_gee.py`) | Consolidate into CLI entrypoints in `pyproject.toml` |
| `tests/*.py` (8 modules, 56 tests) | Automated verification suite | 56 passing tests; enforces 4 SHA-256 baseline locks & zero-fabrication | `pytest`, `pandas`, `app.py` | `test_dashboard_integration.py:107` boolean bug (`"STR" or ...` always True); `test_spatial_aggregation.py:55` tests synthetic `300+400+300`; no tests for `infiltration_proxy` units or GSDA trend extraction | Fix line 107 assertion; add statistical, GSDA-trend, and multi-state schema tests |
| `docs/10..20` & `README.md` | Project technical & academic reports | Comprehensive phase reports | — | Severe factual drift in `docs/15` (5 fake IDs) and `docs/20` (wrong scenarios, weights, CR, counts, gates, Saxton-Rawls formula) | Reconcile `docs/20` against actual code & data before academic submission |

---

## 4. Documented Contradictions (Code vs Reports vs Datasets vs Dashboard)

1. **`village_infiltration_proxy` Formula & Units:** `build_village_integrated_indicators.py:165` computes dimensionless `(sand + 0.5*silt)/(clay + 1.0)` (values ~`0.7–1.6`), whereas `app.py`, `explainability_engine.py`, `generate_dpr_screening_sheets.py`, and `docs/20` label it **`cm/hr`**, and `docs/20:106` prints a fabricated Saxton–Rawls formula never executed in code.
2. **MCDA Weights, Scenarios, & CR in `docs/20_FINAL_PROJECT_REPORT.md` vs Code:** `docs/20` claims `S2=(0.32,0.28,0.22,0.18)` (`CR=0.046`), `S3="Drought Stress"`, `S6="Agrarian Vuln."`, and `S7` 5th/95th trimming. Actual `mcda_sensitivity_engine.py` runs `S2=(0.35,0.30,0.20,0.15)` (`CR=0.0015`), `S3=Shannon_Entropy`, `S6=Robust_Core_Ex_Border`, and `S7` 1st/99th percentile winsorization.
3. **Consensus Tier 1 Rule in `docs/20` vs `consensus_audit_engine.py`:** `docs/20:161-167` claims 7-scenario median `<= 100` & `sigma <= 40`; code actually evaluates 5 scenarios (`S1,S2,S4,S5,S7`) requiring `top20pct_count >= 4` (`<=104`) AND `rank_median_planning <= 104`.
4. **MAR/SWH Gating Thresholds in `docs/20` vs `triangulate_groundwater_and_infrastructure.py`:** `docs/20:218-226` claims MAR Cat A requires `Clay <= 400 & Sand >= 250` and SWH Cat D is `Slope > 15°`. In code, MAR Cat A has **zero soil-texture gate** (basins with `474.9 g/kg` clay are MAR Cat A!), `trend <= 0` goes to Cat C (not Cat D), and SWH Cat D is `<50%` coverage (`4080031450` with `3.54%` coverage), not steep slope.
5. **1 SWH Cat D ID Misattribution (`docs/16:169` & `docs/18:110`):** `docs/16` names `4081066200` as the 1 SWH Cat D basin (`99.999999%` coverage, actually Non-Tier-1 Cat C); `docs/18` calls it `>15°` steep slope. In reality, the sole Tier 1 SWH Cat D basin is **`4080031450`** (`3.54%` `partial_border` coverage).
6. **GSDA Observation Omission:** `triangulate_groundwater_and_infrastructure.py` maps 4,090 GSDA wells into `total_monitoring_well_count`, creating `459` "monitored" basins, yet `gw_depth_trend_median_m_yr` uses ONLY CGWB (`355` basins). `84` GSDA-only basins and `17` CGWB-short basins (`101` total) lack trends even though `3,761` GSDA stations have `>=5yr` May/Jun records on disk.
7. **Raw Data Row Counts & Years (`docs/19`, `docs/20` vs Disk):** `docs/19:60` and `docs/20:63` cite `70,513` GSDA rows (`1,446 + 4,580`), whereas disk has `43,752` CGWB rows (`1,936` stations, 2015–2023, NOT 2024) and `636,605` GSDA rows (`4,571` wells, 1970–2025).
8. **CSV Column Count Drift in `docs/19:54-58`:** Lists wrong column/row counts for 5 of 7 processed files (`rankings` 17 vs 23, `audit` 42 vs 46, `v2` 57 vs 46, `infra` 20 vs 21, `gw` 518 vs 370).
9. **Stale Phase 7 Report (`docs/15`):** Retains the 5 hallucinated catchment IDs (`4081028710`, etc.) and inverted trend sign (`<= -0.15 m/yr`) already disproven in `docs/16` and `test_phase8_scientific_audit.py`.
10. **`docs/10` Indicator Table vs Code:** Lists 14 indicators (including `village_infiltration_proxy`), while MCDA engines use 13; reports `0.0%` missingness for village climate/LULC/terrain when transboundary `4081063690` is `NaN` (`0.19%`).
11. **`S3_Shannon_Entropy` Contradiction:** `consensus_audit_engine.py:54` excludes S3 because it prioritizes high-runoff coastal Konkan (`top50 median rain = 2,471.3 mm` vs `649.2 mm` in S2), yet `app.py` still plots S3 in the 6-scenario breakdown without warning the user why S3 diverges (`rho = 0.4991`).

---

## 5. Duplicated Calculations, Leakage, and Subtle Risks

- **Duplicated Normalization & Scoring Code:** `mcda_framework.py`, `mcda_sensitivity_engine.py`, and `explainability_engine.py` each re-implement min-max scaling and pillar lists independently instead of importing one canonical config module.
- **Potential Model-Validation Circularity (`S4` / Tier 1 vs MAR):** Currently `S4` (MAR scenario) feeds into `rank_median_planning` and `top20pct_count_planning`, which define Tier 1, which then gates MAR Category A (`triangulate_...py`). Meanwhile `validate_independent_evidence.py` tests `score_S4_Managed_Aquifer_Recharge` against `gw_depth_trend_median_m_yr` (`rho = -0.0748`, non-significant) — cleanly avoiding leakage in the correlation test, **but** Tier 1 selection still requires high overall climate/ag/runoff stress (`S1, S2, S5, S7`), which suppresses permeable, less-cropland basins that actually need MAR!
- **Temporal Mismatch Across Inputs:** Static 2000 SRTM (`terrain`), 2001–2020 CHIRPS baseline, 2025 single-year rainfall anomaly, 2021 ESA WorldCover, 1971–2000 WaterGAP `run_mm_syr` (in HydroATLAS), 2015–2023 CGWB, and 2015–2024 GSDA are mixed into one static snapshot without temporal alignment metadata.
- **Boolean Bug in Test (`tests/test_dashboard_integration.py:107`):** `assert "ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE" or ...` evaluates the left string as truthy before checking `in app_code`, rendering the second check dead code.
