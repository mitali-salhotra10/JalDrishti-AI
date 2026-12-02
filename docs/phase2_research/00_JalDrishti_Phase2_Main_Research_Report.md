# JalDrishti-AI: Phase 2 — Independent Scientific Validation, Authoritative Source Expansion & Implementation Plan

**Project:** JalDrishti-AI — An India-Wide Watershed Prioritization and Water Conservation Decision-Support System  
**Current Pilot:** Maharashtra, India (`518` HydroATLAS Level 8 catchments, `307,713 km²`)  
**Stage:** Research, Independent Audit, Validation & Implementation Planning (**Zero Code/Data Mutations Performed**)  
**Companion Package:** Documents `01` through `08` in this artifact workspace, unified by `07_Research_Evidence_Register.md` (`SRC-01`..`SRC-30`).

---

## 1. Executive Summary

An exhaustive, strictly read-only audit of the JalDrishti-AI repository, processed datasets, automated tests, and Phase 1 overhaul confirms strong engineering foundations alongside **six critical scientific vulnerabilities** that must be resolved before field deployment or national scaling:

1. **Overhaul Verification:** The `518 × 66` proof ledger (`jaldrishti_catchment_proof_ledger.csv`), 5-workspace Streamlit UI, `56/56` passing tests, and 4 SHA-256-locked Phase 3/4 baseline files are **verified intact**. Exact 13-indicator AHP score reconstruction holds within `<= 0.0100`.
2. **Unmined GSDA Groundwater Data & Agency Divergence (`Workstream 5`):** Although `4,090` GSDA wells (`636,605` raw rows, `1970–2025`) sit in `data/raw/`, the trend pipeline (`validate_independent_evidence.py`) ingested **only CGWB (`1,936` wells, `2015–2023`)**, leaving **`101` monitored basins** with `gw_depth_trend = NaN`. In-memory testing of `3,761` GSDA trend wells (`2015–2024`) lifts trend coverage from **`355` (68.5%) to `456` basins (88.0%)**—and reveals a critical divergence: CGWB vs GSDA basin-median trends correlate at only **`rho = 0.1493` (`p = 0.0053`, `N = 348`)**, with **8 of 12 current MAR Category A basins showing non-depleting/recovering GSDA shallow dugwell trends**.
3. **Hydrogeologically Incomplete MAR & SWH Gates (`Workstream 6`):** MAR Category A currently checks **zero** soil permeability, lithology, vadose-zone depth (`>3 m` post-monsoon), or water quality criteria (`47.5%` clay basins pass). SWH Category A (`75/76` Tier 1 basins) checks `clay >= 280 g/kg` only—lacking slope ceilings (`>15°`), monsoon runoff surplus, and existing waterbody saturation context.
4. **Multicollinearity, Unit Mislabeling & Scenario Redundancy (`Workstream 4`):** `cropland_pct` vs `natural_veg_pct` (`r = -0.967`, VIF `38.1`/`33.6`) and `rainfall` vs `run_mm_syr` (`r = 0.896`, VIF `21.6`/`17.8`) double-count factors; `S2` and `S7` (`rho = 0.9936`) give AHP two votes out of five in Consensus Tier 1; `village_infiltration_proxy` (dimensionless ratio) is mislabeled **`cm/hr`** in the UI, proof ledger, and DPR sheets; and Tier 1 includes border sliver `4080031450` (`3.54%` village coverage).
5. **Severe Documentation Drift:** `docs/20_FINAL_PROJECT_REPORT.md` contradicts actual code across scenario definitions, AHP weights (`0.32..` vs `0.35..`), CR (`0.046` vs `0.0015`), consensus rules, MAR/SWH gates, and raw GSDA counts (`70,513` vs `636,605`).
6. **Authoritative Source Expansion & India-Wide Architecture (`Workstreams 2, 3, 7, 8`):** We verified `30` primary sources (`SRC-01`..`SRC-30`), identifying high-value open/registered upgrades (GSDA trends, CGWB chemical quality, IN-GRES extraction stage, First Census of Water Bodies `97k` MH structures, GSI Bhukosh lithology, MOD16A2/SSEBop ETa, ERA5-Land, JRC 30m water, Sentinel-1 SAR, IMD `0.25°`, GLO-30 DEM, SHRUG/LGD) while explicitly excluding coarse `~300–400 km` GRACE from catchment scoring.

---

## 2. Project Background and Objectives

JalDrishti-AI aims to replace administrative-boundary water planning with hydrological catchment prioritization across India, piloted on **Maharashtra's `518` HydroATLAS Level 8 basins**. Its seven core objectives are: (1) prioritize basins transparently, (2) explain exact rank drivers, (3) screen MAR vs SWH suitability separately, (4) integrate independent evidence lines, (5) quantify uncertainty and data quality, (6) support planners via auditable tools, and (7) scale across India's diverse hydrogeological provinces without blindly transferring Maharashtra assumptions.

---

## 3. Existing System Architecture

The current architecture spans six layers (full file inventory in [01_Existing_Project_Audit.md](file:///C:/Users/MITALI%20SALHOTRA/.gemini/antigravity/brain/d63dc8f1-9b78-4b73-8266-3d7dec64e268/01_Existing_Project_Audit.md)):
1. **Raw & GEE Extraction:** `scripts/export_village_terrain_soil_gee.py` (SRTMGL1 + SoilGrids 250m), `scripts/harmonize_cgwb_observations.py` (`43,752` CGWB rows), raw CHIRPS/WorldCover/GSDA CSVs.
2. **Village Integration & Polygon Overlay:** `scripts/build_village_integrated_indicators.py` (`44,468 × 69`) → `src/jaldrishti/spatial_aggregation.py` (`EPSG:32643` area-weighted overlay onto `518` Level 8 polygons).
3. **MCDA & Consensus:** `src/jaldrishti/mcda_sensitivity_engine.py` (`S1..S7`) → `src/jaldrishti/consensus_audit_engine.py` (`Tier 1 = 76`, `Tier 2 = 109`, `Tier 3 = 333`).
4. **Groundwater & Screening:** `scripts/validate_independent_evidence.py` (CGWB-only trends) → `scripts/triangulate_groundwater_and_infrastructure.py` (`MAR = 12`, `SWH = 75`, `MRSAC = unavailable`).
5. **Explainability & Field Outputs:** `src/jaldrishti/explainability_engine.py` (`518 × 66` proof ledger) + `scripts/generate_dpr_screening_sheets.py` (`87` dossiers).
6. **Dashboard & QA:** `app.py` (5 Streamlit workspaces) + `tests/*.py` (`8` modules, `56` tests).

---

## 4. Existing Data and Methodology Audit

*(Detailed tables and all 11 contradictions are in [01_Existing_Project_Audit.md](file:///C:/Users/MITALI%20SALHOTRA/.gemini/antigravity/brain/d63dc8f1-9b78-4b73-8266-3d7dec64e268/01_Existing_Project_Audit.md).)*

Key verified audit findings:
- **Code vs Docs Contradictions:** `docs/20_FINAL_PROJECT_REPORT.md` states wrong scenario weights, wrong `S3`/`S6` names, wrong consensus rule (`median <= 100, sd <= 40` vs actual `top20 >= 4/5 & median <= 104`), wrong Saxton–Rawls formula, wrong MAR/SWH threshold rules, and wrong GSDA row count (`70,513` vs actual `636,605`). `docs/16` & `docs/18` misidentify the single Tier 1 SWH Cat D basin (`4081066200` / steep slope) when the actual basin is **`4080031450` (`3.54%` coverage)**.
- **Unit Mislabeling:** `village_infiltration_proxy = (sand + 0.5*silt)/(clay + 1.0)` is a dimensionless ratio (`0.7–1.6`) labeled **`cm/hr`** across `app.py`, `explainability_engine.py`, `generate_dpr_screening_sheets.py`, and `docs/20`.
- **Test Gap:** `tests/test_dashboard_integration.py:107` contains a boolean bug (`assert "STR" or ...`), and `docs/19` lists stale column counts for 5 processed CSVs.

---

## 5. Authoritative Data Source Expansion

*(Complete 20-field catalogue in [02_Authoritative_Data_Source_Expansion_and_Feasibility.md](file:///C:/Users/MITALI%20SALHOTRA/.gemini/antigravity/brain/d63dc8f1-9b78-4b73-8266-3d7dec64e268/02_Authoritative_Data_Source_Expansion_and_Feasibility.md) and Register in [07_Research_Evidence_Register.md](file:///C:/Users/MITALI%20SALHOTRA/.gemini/antigravity/brain/d63dc8f1-9b78-4b73-8266-3d7dec64e268/07_Research_Evidence_Register.md).)*

High-priority verified additions by evidence gap:
- **Groundwater & Extraction:** `SRC-05` (local GSDA 1970–2025 CSV), `SRC-01` (NWIC NWDP APIs), `SRC-03` (CGWB Chemical Quality: EC, Nitrate, Fluoride), `SRC-04` (IN-GRES 2024 block extraction stage).
- **Geology & Aquifers:** `SRC-11` (GSI Bhukosh 1:50K/250K Lithology & Geomorphology—single-user non-commercial, derived-% only), `SRC-09` (Bhuvan WMS / Bhuvan-Bhujal lineaments).
- **Crop Water Demand & Water Balance:** `SRC-19` (MOD16A2 500m / SSEBop 1km ETa), `SRC-17` (ERA5-Land 0.1° runoff/ET/soil moisture), `SRC-25` (UPAg / ICRISAT irrigated & crop stats).
- **Existing Infrastructure & Surface Water:** `SRC-06` (First Census of Water Bodies + NWDP MH Waterbodies GeoJSON), `SRC-18` (JRC 30m Surface Water), `SRC-30` (Sentinel-1 10m SAR monsoon water), `SRC-10` (Yuktdhara/PMKSY MIS contextual).
- **National Rainfall, Terrain & Village Backbone:** `SRC-08` (IMD `0.25°` via `imdlib`), `SRC-07` (CWC discharge gauges), `SRC-22` (Copernicus GLO-30 DEM), `SRC-24` (SHRUG & LGD).

---

## 6. Source Reliability and Feasibility Assessment

- **Lineage & Independence:** ESA WorldCover (`SRC-16`) and Dynamic World (`SRC-23`) share Sentinel-2 optical lineage (not independent). HydroATLAS `run_mm_syr` (`SRC-13`) is WaterGAP 1971–2000 modeled runoff (`r=0.896` with rainfall), requiring CWC (`SRC-07`) and ERA5-Land (`SRC-17`) for physical validation.
- **Explicit Exclusions from Level 8 Scoring:**
  - `SRC-21` **NASA GRACE** (`~300–400 km` native footprint) is **unsuitable** for `594 km²` Level 8 basins and restricted strictly to regional macro-basin validation (`Godavari`/`Krishna`/`Tapi`).
  - `SRC-20` **SMAP** (`9–10 km`) and `SRC-26` **WRI Aqueduct** are supporting/contextual only.
  - `SRC-09`/`SRC-12` (Bhuvan 50K / NBSS&LUP raw vectors) and `MRSAC` remain gated behind registration/institutional requests.

---

## 7. Indicator and Normalization Validation

*(Full statistical tables in [03_Independent_Scientific_Validation_Report.md](file:///C:/Users/MITALI%20SALHOTRA/.gemini/antigravity/brain/d63dc8f1-9b78-4b73-8266-3d7dec64e268/03_Independent_Scientific_Validation_Report.md).)*

- **Severe Redundancy (`VIF > 10`):** `village_cropland_pct` (`VIF=38.10`), `village_natural_veg_pct` (`VIF=33.57`, `r=-0.967`), `village_rainfall_baseline_mean_mm` (`VIF=21.59`), and `run_mm_syr` (`VIF=17.81`, `r=0.896`).
- **Flawed Indicators:**
  - `village_rainfall_anomaly_2025_pct` is a single-year wet snapshot (`median +21.33%`) unsuitable as a permanent climate stress weight.
  - `village_built_up_pct` (`skew=6.88`, `CRITIC=2.81%`) compresses 95% of rural basins near zero without winsorization/log transform.
  - `village_soc_0_5cm_dg_kg` correlates strongly with wet Western Ghats (`r=0.787` with rainfall) so `Benefit` rewards forested ridges over arid farms.
  - `village_slope_mean_deg` rewards `>15°` escarpments linearly instead of using an impoundment suitability curve (`1°–8°`).
- **Recommendation:** Prune `natural_veg_pct`, replace single-year 2025 anomaly with multi-year deficit & `ETa/P` (`SRC-19`), replace `SOC` benefit weighting or invert for degradation, and separate **national absolute thresholds** from **within-state relative scaling**.

---

## 8. AHP and MCDA Validation

- **AHP Audit:** Pairwise matrix `A` yields `CR = 0.0015 < 0.10`, `W = [0.35, 0.30, 0.20, 0.15]`, but fractional entries (`1.25, 1.75, 2.25`) indicate reverse-engineering rather than authentic multi-expert `1–9` elicitation (`SRC-29`). Within-pillar weights lack pairwise matrices.
- **Scenario Audit:** `S2` and `S7` correlate at `rho = 0.9936` (duplicate); `S1` and `S5` at `rho = 0.9541`; `S3_Shannon_Entropy` (`rho = 0.4991` vs S2) selects wet coastal Konkan (`top50 median rain = 2,471.3 mm/yr` vs `649.2 mm` in S2) due to skew. **CRITIC** weighting (`SRC-29`) avoids this distortion (`cropland 10.58%`, `drought 8.40%`, `built_up 2.81%`).

---

## 9. Ranking and Consensus Validation

- **Vote-Stacking Flaw:** Consensus Tier 1 (`top20 >= 4/5` of `[S1, S2, S4, S5, S7]`) counts `S2` and `S7` as 2 separate votes for the same AHP weights while forcing MAR (`S4`) and SWH (`S5`) to agree.
- **Border Leakage:** `4080031450` (`3.54%` village coverage) enters Tier 1 (`76` basins).
- **Recommendation:** Deduplicate consensus scenarios, bar `<50%` coverage basins from Tier 1 (until cross-border villages are ingested), and add **Monte Carlo Dirichlet Rank Probabilities (`P_top20`) & 90% Rank CIs**.

---

## 10. Groundwater Evidence Validation

- **Critical Gap Fixed by Existing Data:** `validate_independent_evidence.py` uses ONLY CGWB (`1,936` wells, `2015–2023` -> `355` basins), ignoring `3,761` trend-capable GSDA dugwells (`2015–2024`) on disk (+`101` basins -> `456` total, `88.0%`).
- **Inter-Agency & Intra-Basin Uncertainty:** CGWB vs GSDA basin-median trends correlate at only **`rho = 0.1493` (`N=348`, `p=0.0053`)**; `81` of `370` CGWB basins rely on a single trend well; intra-basin SD averages `0.26 m/yr` (max `2.40 m/yr`).
- **Recommendation:** Stratify shallow dugwells (`GSDA`) vs piezometers/mixed (`CGWB`), compute **Seasonal Kendall + Sen 95% CI**, require `CI_low > 0` for depletion claims, and keep groundwater evidence separate from physical MAR suitability (`rho = -0.0748` reflects pumping vs shallow-well uncoupling).

---

## 11. MAR and SWH Intervention Validation

*(Full gate evaluation in [04_MAR_SWH_Intervention_Validation_Report.md](file:///C:/Users/MITALI%20SALHOTRA/.gemini/antigravity/brain/d63dc8f1-9b78-4b73-8266-3d7dec64e268/04_MAR_SWH_Intervention_Validation_Report.md).)*

- **MAR Upgrade:** Decouple from `S5` Tier 1; enforce 5 hydrogeological gates (`M1` CI-confirmed depletion or IN-GRES OE, `M2` post-monsoon depth `>= 3.0 m bgl`, `M3` GSI lithology + Saxton-Rawls `Ksat`, `M4` CGWB chemical quality caution, `M5` `>= 3` dispersed wells & `>= 50%` coverage).
- **SWH Upgrade:** Enforce slope window (`1°–8°` check dams, `8°–15°` contour trenches, exclude `>15°`), monsoon runoff surplus (`P - ETa`), clay retention (`>=280 g/kg`), and First Census of Water Bodies (`SRC-06`) + JRC/S1-SAR (`SRC-18`, `SRC-30`) saturation context while keeping `ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE`.

---

## 12. Explainability and Uncertainty Assessment

- **Verified:** `jaldrishti_catchment_proof_ledger.csv` mathematically reconciles 4-pillar & 13-indicator sums (`max diff = 0.0100 <= 0.05`) and accurately reflects current rule gates.
- **Required Upgrades:** Fix `cm/hr` unit label; propagate **Sen 95% trend CI**, **CGWB vs GSDA conflict flags**, **Dirichlet Rank CIs**, and **Source-Lineage Confidence Score (0–100)** into the proof ledger and UI so poor-evidence basins cannot masquerade as high certainty.

---

## 13. India-Wide Scalability

*(Detailed province analysis in [05_India_Wide_Scalability_Proposal.md](file:///C:/Users/MITALI%20SALHOTRA/.gemini/antigravity/brain/d63dc8f1-9b78-4b73-8266-3d7dec64e268/05_India_Wide_Scalability_Proposal.md).)*

- Maharashtra's Deccan Basalt + Vertisol rules fail in **Indo-Gangetic Alluvium** (flat `<0.5°`, waterlogging risks), **Peninsular Crystalline Shield** (Alfisols, fracture lineaments), **Arid Rajasthan** (high evaporation, salinity), **Himalayas** (`>15°` springsheds), and **Coastal Deltas** (saline intrusion).
- Scaling requires: (1) replacing hardcoded `EPSG:32643` & MH lat/lon bounds with `EPSG:7755` India LCC, (2) ingesting full cross-border **SHRUG/LGD** villages (`SRC-24`) before basin overlay, (3) `config/hydro_zones.yaml` calibration profiles, and (4) dual **Within-State Relative** + **National Absolute** scoring.

---

## 14. Proposed Technical Architecture

```mermaid
flowchart TB
    RAW["Authoritative Sources (SRC-01..30) + YAML Registry & SHA-256"] --> ING["Ingestion & Cross-Border Equal-Area Overlay (EPSG:7755)"]
    ING --> GW["Stratified GW Engine (CGWB+GSDA Seasonal Kendall + 95% CI + Quality)"]
    ING --> WB["Physical Water Balance & Geology (ETa/P, ERA5, GSI Lithology, Ksat, Water Bodies Census)"]
    GW --> MCDA["v3 Pruned MCDA (AHP + CRITIC + Dirichlet Uncertainty)"]
    WB --> MCDA
    GW --> GATE["Zone-Calibrated MAR / SWH / Springshed Gates (hydro_zones.yaml)"]
    WB --> GATE
    MCDA --> LEDGER["Explainability & Uncertainty Ledger v2 (Rank CIs, Source Agreement, Gate Traces)"]
    GATE --> LEDGER
    LEDGER --> UI["Multi-State Streamlit Workbench & DPR Screening Sheets"]
```

---

## 15. File-by-File Implementation Roadmap

The full 14-column file-by-file matrix across **Stages A–F** is documented in [06_Prioritized_Implementation_Roadmap.md](file:///C:/Users/MITALI%20SALHOTRA/.gemini/antigravity/brain/d63dc8f1-9b78-4b73-8266-3d7dec64e268/06_Prioritized_Implementation_Roadmap.md):
- **Stage A (Critical):** `config/data_sources_registry.yaml`, GSDA+CGWB+Quality harmonizer, open Waterbodies/ETa/Lithology ingestion, fix `infiltration_proxy` `cm/hr` & hardcoded Windows paths.
- **Stage B (High):** `mcda_v3_engine.py` (`VIF < 5.0`), CRITIC + deduplicated scenarios, authentic multi-expert AHP review, IMD/CWC cross-validation.
- **Stage C (Critical):** Seasonal Kendall + Sen 95% CI, 5-gate MAR & slope/runoff/saturation-gated SWH (`intervention_screening_v2.py`).
- **Stage D (High):** `uncertainty_engine.py` (Dirichlet Rank CIs + decoupled Evidence Confidence score).
- **Stage E (High):** `hydro_zones.yaml`, `EPSG:7755`, cross-border SHRUG/LGD onboarding tested on a 2nd contrasting state.
- **Stage F (High):** Uncertainty-aware UI updates (`app.py`), updated DPR templates, and reconciled `docs/20`.

---

## 16. Testing and Acceptance Strategy

1. **Preserve Legacy Baseline Locks:** Keep the 4 Phase 3/4 SHA-256 locks intact; place upgraded outputs in `*_v3.csv` / `*_v2.csv` tracks until explicit cutover.
2. **Automated Scientific Gatekeepers (`pytest`):**
   - `max(VIF) < 5.0` across pruned `v3` indicators.
   - `100%` exact reconstruction of `v3` scores (`atol = 0.05`) and `rank_ci_5 <= median <= rank_ci_95`.
   - Synthetic Seasonal Kendall + 95% CI tests + GSDA+CGWB agency stratification checks.
   - MAR `depth >= 3.0 m` and SWH `slope <= 15°` invariants; `0` raw GSI polygon redistribution.
   - Fix `test_dashboard_integration.py:107` boolean bug; verify all Streamlit pages via `AppTest`.

---

## 17. Risks and Dependencies

| Risk / Dependency | Severity | Mitigation |
|---|---|---|
| NWIC / India-WRIS API geofencing or schema changes | High | Cache raw snapshots with SHA-256; support offline CSV ingestion |
| GSI Bhukosh single-user non-redistribution license (`SRC-11`) | High | Commit derived basin-% lithology classes only; never redistribute raw GSI shapefiles |
| Rank shifts between Phase 4 (`v2`) and `v3` models | Medium | Retain `v2` side-by-side and publish an auditable Rank-Delta & Justification Ledger |
| Incomplete post-2019 small farm ponds in Water Bodies Census | Medium | Pair `SRC-06` with `JRC 30m` (`SRC-18`) + `Sentinel-1 SAR` (`SRC-30`), preserving MRSAC policy |
| Expert AHP elicitation bottleneck | Medium | Conduct structured worksheet with faculty/GSDA reviewers; benchmark against CRITIC |

---

## 18. Prioritized Recommendations

1. **Immediate Critical Fixes (Stages A4, A2, C1, C2):** Fix `cm/hr` unit mislabeling; unlock `3,761` GSDA trend wells already on disk (`355 -> 456` basins); compute Seasonal Kendall + Sen 95% CI with CGWB/GSDA conflict flags; enforce real hydrogeological MAR (`>3 m` vadose, lithology, water quality) and SWH (`1°–8°` slope, runoff, Water Bodies Census) gates.
2. **High-Priority Modeling Upgrades (Stages A3, B1, B2, D1):** Prune `natural_veg_pct` & `2025` single-year anomaly; integrate `MOD16 ETa`, `GSI Lithology`, `IN-GRES`, and `First Census of Water Bodies`; deduplicate `S2/S7`, add `CRITIC` + `Dirichlet` Rank CIs.
3. **National Expansion & Documentation Integrity (Stages E1, F1):** Decouple `hydro_zones.yaml`, switch to `EPSG:7755`, test on a 2nd contrasting state, and fully reconcile `docs/20`.

---

## 19. Unresolved Questions and Decisions Required

1. **Versioned Cutover vs In-Place Update:** Should `v3` (pruned indicators, GSDA+CGWB trends, upgraded MAR/SWH) run as a parallel versioned pipeline preserving Phase 3/4 SHA-256 baselines, or replace `v2` after updating the baseline hash tests?
2. **MAR Category A Strictness:** Should basins where CGWB depletes (`>0`) but GSDA shallow dugwells recover (`<0`) — currently **8 of 12** MAR Cat A basins — be downgraded to `Category C (Agency/Depth Conflict — Piezometer vs Dugwell Check)`?
3. **Expert AHP Elicitation:** Will Mitali/faculty/external hydrologists complete a formal Saaty `1–9` pairwise worksheet for Stage B2, or rely on literature-grounded + CRITIC sensitivity bounds?
4. **Second Pilot State for Stage E:** Which contrasting hydrogeological state should validate national onboarding (e.g., **Rajasthan** arid/sedimentary, **Telangana/Karnataka** crystalline shield, or **Uttar Pradesh/Punjab** Indo-Gangetic alluvium)?
5. **Academic Report (`docs/20`) Cleanup Timing:** Should `docs/20_FINAL_PROJECT_REPORT.md` be reconciled immediately for current Phase 1 consistency or updated alongside `v3`?

---

## 20. References and Evidence Register

All 30 primary sources (`SRC-01` through `SRC-30`)—including official URLs, organizations, versions, access types, licenses, lineage dependencies, reliability ratings, and access date (`2026-12-01`)—are consolidated in **[07_Research_Evidence_Register.md](file:///C:/Users/MITALI%20SALHOTRA/.gemini/antigravity/brain/d63dc8f1-9b78-4b73-8266-3d7dec64e268/07_Research_Evidence_Register.md)**.
