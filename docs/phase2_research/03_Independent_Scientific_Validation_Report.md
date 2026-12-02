# Document 3 — Independent Scientific and Mathematical Validation Report

**Verification Basis:** Read-only in-memory mathematical & statistical audit of `data/processed/*`, `data/raw/*`, `src/jaldrishti/mcda_sensitivity_engine.py`, `src/jaldrishti/consensus_audit_engine.py`, `src/jaldrishti/explainability_engine.py`, and `scripts/validate_independent_evidence.py`.

---

## 1. Catchment Framework Assessment (`HydroATLAS Level 8`)

- **Scale & Geometry:** `518` Level 8 catchments cover Maharashtra (`307,713 km²`, mean `594 km²`, range `12.4–3,112.5 km²` per HydroATLAS; `SRC-13`). Geometries are 100% valid `EPSG:4326` polygons matching UTM Zone 43N areas (`r > 0.999`).
- **Planning Suitability:** Appropriate for **district/state macro-screening** (Phase 1 budget prioritization across basins), **NOT** suitable for micro-siting individual check dams or borewell recharge shafts (which require Level 10–12 micro-watersheds or SLUSI micro-watersheds `5–25 km²`, `SRC-12`).
- **Transboundary & Edge-Effect Risk:** `402` basins have `full_coverage` (`>=90%`), `53` `substantial_coverage` (`50–90%`), `62` `partial_border` (`<50%`), and `1` `transboundary_uncovered` (`4081063690`). Currently, **`4080031450` has only `3.54%` village coverage yet sits in Consensus Tier 1** — distorting state rankings because metrics from a tiny border sliver are extrapolated to represent the whole basin.
- **National Expansion Suitability:** HydroATLAS is globally consistent (`SRC-13`), enabling seamless multi-state Level 8 indexing, though transboundary river basins (e.g., Godavari, Krishna, Tapi, Narmada) **must** ingest villages across state borders rather than clipping at a single state's administrative boundary!

---

## 2. Indicator Selection & Multicollinearity Audit (All 13 MCDA Indicators)

### Observed In-Memory Statistics Across 518 Basins

| Pillar | Indicator | Source & Unit | Dir. | Missing (`4081063690`) | Min / Median / Max | Skew | VIF | CRITIC Wt | Key Scientific Limitation |
|---|---|---|---|---|---|---|---|---|---|
| **P1 Climate** | `village_rainfall_baseline_mean_mm` | CHIRPS 2001–20 (mm) | Cost (-) | 1 (`0.19%`) | 518.6 / 983.3 / 3,082.5 | +1.73 | **21.59** | 7.55% | Extreme collinearity with `run_mm_syr` (`r=0.896`) & `SOC` (`r=0.787`); smooths cloudbursts. |
| **P1 Climate** | `village_rainfall_cv_pct` | CHIRPS 2001–20 (%) | Benefit (+) | 1 (`0.19%`) | 11.91 / 20.45 / 27.87 | -0.13 | **6.25** | 8.20% | High correlation with drought count (`r=0.804`); misses intra-monsoon dry spells. |
| **P1 Climate** | `village_drought_years_count` | CHIRPS 2001–25 (yrs <75%) | Benefit (+) | 1 (`0.19%`) | 0.00 / 2.00 / 5.25 | +0.18 | **4.80** | 8.40% | Meteorological deficit only; lags agricultural/hydrological drought. |
| **P1 Climate** | `village_rainfall_anomaly_2025_pct` | CHIRPS 2025 vs base (%) | Cost (-) | 1 (`0.19%`) | -6.94 / +21.33 / +67.51 | +0.67 | 1.93 | 7.76% | **Weak justification:** Single-year wet snapshot (median `+21.3%`) creates arbitrary noise in long-term planning. |
| **P2 Ag Demand** | `village_cropland_pct` | ESA WorldCover 2021 (%) | Benefit (+) | 1 (`0.19%`) | 1.79 / 61.79 / 93.98 | -0.49 | **38.10** | 10.58% | **Severe redundancy** with `natural_veg_pct` (`r=-0.967`); ignores sugarcane vs millet water draft. |
| **P2 Ag Demand** | `village_natural_veg_pct` | ESA WorldCover 2021 (%) | Cost (-) | 1 (`0.19%`) | 2.42 / 32.93 / 98.02 | +0.63 | **33.57** | 9.82% | Near-exact algebraic complement (`100 - cropland`) — double-counts land cover in Pillar 2! |
| **P2 Ag Demand** | `village_built_up_pct` | ESA WorldCover 2021 (%) | Benefit (+) | 1 (`0.19%`) | 0.00 / 1.53 / 41.64 | **+6.88** | 1.89 | **2.81%** | Extreme urban skew (Mumbai/Pune `41.6%` compresses 95% of rural basins near `0.04`). |
| **P3 Runoff** | `village_slope_mean_deg` | SRTM 30m (deg) | Benefit (+) | 1 (`0.19%`) | 0.78 / 3.14 / 18.93 | +2.03 | 3.35 | 5.96% | Monotonic `Benefit` rewards `>15°` escarpments that actually cause dam scour & failure! |
| **P3 Runoff** | `run_mm_syr` | HydroATLAS / WaterGAP (mm) | Benefit (+) | 0 | 70.0 / 271.5 / 2,711.0 | +2.27 | **17.81** | 9.19% | Modeled 1971–2000 runoff, `r=0.896` with rainfall; rewards wet Konkan while P1 penalizes high rainfall. |
| **P3 Runoff** | `village_elevation_mean_m` | SRTM 30m (m) | Benefit (+) | 1 (`0.19%`) | 0.81 / 410.38 / 847.08 | +0.01 | 2.83 | 7.51% | Weak hydrological rationale as a monotonic stress indicator (`docs/10` calls it "Contextual" yet MCDA weights it `4%`). |
| **P4 Soil** | `village_clay_0_5cm_g_kg` | SoilGrids 2.0 (g/kg) | Benefit (+)* | 1 (`0.19%`) | 261.9 / 404.2 / 510.4 | -0.19 | 4.48 | 6.42% | Double-counts `sand` (`r=-0.720`) via mass closure; `0–5 cm` ignores deeper vadose rock. |
| **P4 Soil** | `village_sand_0_5cm_g_kg` | SoilGrids 2.0 (g/kg) | Cost (-)* | 1 (`0.19%`) | 119.5 / 288.5 / 471.3 | -0.08 | 5.12 | 6.47% | Inverted in `S4` (`Benefit`); complementary to clay (`r=-0.720`). |
| **P4 Soil** | `village_soc_0_5cm_dg_kg` | SoilGrids 2.0 (dg/kg) | Benefit (+) | 1 (`0.19%`) | 88.93 / 145.99 / 364.22 | +1.34 | 8.68 | 9.34% | **Direction error risk:** In MH, high SOC correlates strongly with wet Western Ghats forests (`r=0.787` with rain, `r=0.823` with runoff, `r=-0.798` with cropland) — so `Benefit` rewards forested wet ridges rather than degraded drought plains! |

### Missing Hydrological Dimensions
1. **Actual Evapotranspiration / Crop Water Deficit (`ETa - P` or `ETa/P`)** (`SRC-19`): Distinguishes sugarcane/banana/grape belts from rainfed pulses.
2. **Hydrogeology / Aquifer Storage (`Specific Yield`, Lineament Density, Bedrock Lithology)** (`SRC-11`, `SRC-09`).
3. **Groundwater Extraction Pressure / Stage of Development** (`SRC-04`).

---

## 3. Normalization Validation

- **Current Method:** Standard min-max (`S1..S5`) and 1st–99th percentile winsorized min-max (`S7`).
- **Strength:** Preserves relative distance; winsorization curbs skew in `village_built_up_pct` (`6.88`) and `run_mm_syr` (`2.27`).
- **Flaws Identified:**
  1. **Skew Compression:** Unwinsorized `village_built_up_pct` (`max 41.64%`, `median 1.53%`) compresses almost all rural basins into `[0.00, 0.08]`, wasting `6%` of AHP weight.
  2. **Non-Linear Physical Thresholds Ignored:** `village_slope_mean_deg` uses monotonic linear scaling, rewarding `18.9°` slopes that exceed safe check-dam design (`1°–8°`). Needs a **trapezoidal / unimodal suitability curve** for SWH slope.
  3. **Statewide Scaling vs National Scaling:** Statewide min-max (`518.6–3,082.5 mm` in MH) cannot be transferred unchanged across India (`100 mm` Thar Desert vs `>4,000 mm` Meghalaya) — a national model must separate **absolute biophysical thresholds** (e.g., FAO/IMD aridity) from **within-state relative priority rankings**.

---

## 4. AHP & Seven-Scenario MCDA Validation

- **Saaty AHP Matrix (`test_mcda_sensitivity.py:40-45`):**
  - Matrix `A` produces `CR = 0.0015 < 0.10` and `W = [0.35, 0.30, 0.20, 0.15]`.
  - **Critique:** A `CR` of `0.0015` (and fractional entries `1.25, 1.75, 2.25` instead of Saaty's discrete `1–9` scale) indicates the pairwise matrix was **reverse-engineered from pre-chosen percentages** (`35/30/20/15`), not elicited from an independent multi-expert Delphi/hydrologist panel (`SRC-29`). Moreover, **within-pillar weights** (e.g., `0.50/0.30/0.20`) have no pairwise matrix at all.
- **Scenario Redundancy & Distortion (`S1..S7`):**
  - `S2_AHP_Expert` vs `S7_Winsorized_AHP`: **Spearman `rho = 0.9936`** (practically identical!).
  - `S1_Equal_Pillars` vs `S5_Surface_Water_Harvesting`: **Spearman `rho = 0.9541`**.
  - `S3_Shannon_Entropy`: **Spearman `rho = 0.4991`** vs S2; top-50 median rainfall is **`2,471.3 mm/yr`** (vs `649.2 mm/yr` in S2) because Shannon Entropy assigns massive weight to skewed coastal runoff/slope/built-up features—making Entropy unsuitable as a priority weighting method here without log/quantile pre-transformation.
  - **CRITIC Comparison (computed in-memory):** Unlike Shannon Entropy, **CRITIC** accounts for *both* contrast intensity (SD) and conflict (`1 - r`), naturally down-weighting redundant/skewed `built_up_pct` (`2.81%`) and balancing `cropland` (`10.58%`), `drought_years` (`8.40%`), and `rainfall_cv` (`8.20%`)—making CRITIC a superior objective benchmark for Stage B validation (`SRC-29`).

---

## 5. Consensus & Ranking Robustness Audit

- **Vote-Counting Bias in Current Consensus Rule:** `consensus_audit_engine.py` defines Tier 1 as `top20pct_count_planning >= 4` out of `[S1, S2, S4, S5, S7]` AND `median <= 104`. Because `S2` and `S7` correlate at `rho = 0.9936`, AHP receives **2 out of 5 votes**, and `S1` + `S5` (`rho = 0.9541`) correlate strongly—while `S4` (MAR) is penalized when sand/low-clay conflicts with SWH!
- **Priority vs Confidence Conflation Check:** Urgency (`Tier 1/2/3`) and Confidence (`High/Med/Low`) ARE tracked separately in `app.py` (good!), **except** that border basin `4080031450` (`3.54%` coverage) sits in Tier 1 (`URGENT`), and `8` Tier 1 basins have `Low` confidence (`0` or `<2` wells).
- **Recommended Robustness Upgrade:** Replace fixed single-threshold `top20 >= 4` with **Dirichlet / Monte Carlo Weight Perturbation** (`N = 1,000` Dirichlet draws around baseline weights) yielding a continuous **Top-20% Selection Probability (`P_top20` in `[0, 1]`)** and **90% Rank Confidence Interval (`[R_5%, R_95%]`)** per catchment (`SRC-29`).

---

## 6. Explainability Ledger Verification (`jaldrishti_catchment_proof_ledger.csv`)

- **Verified Accurate:** `518 × 66`; 13-indicator `contrib_s2_*` and 4-pillar `pillar_contrib_s2_*` sum to `score_S2_AHP_Expert` within `<= 0.0100` (`atol=0.05` passes). Consensus verdicts, top-3 drivers, statewide percentiles, imputation flags, and border flags all reconcile with `mcda_sensitivity_engine.py` and `consensus_audit_engine.py`.
- **Inherited Defects Requiring Stage D Fix:**
  1. Labels `village_infiltration_proxy` with `"cm/hr"` (`explainability_engine.py:114`).
  2. `mar_gate_trace` and `swh_gate_trace` accurately mirror current `triangulate_...py` gates, which lack hydrogeological/slope/waterbody rules (Document 4).
  3. `gw_reliability_label` reflects CGWB-only trend counts (`355` basins), missing `3,761` GSDA trend wells (`101` extra basins).

---

## 7. Groundwater Evidence Validation (`Workstream 5`)

### Major Empirical Audit Findings (Observed In-Memory)
1. **Unmined GSDA Trend Dataset:** `data/raw/ground_water_level_manual_quarterly_maharashtra_1970_2025.csv` contains **4,158 unique wells in 2015–2024** (`153,047` observations), of which **3,761 wells have `>= 5` May/June pre-monsoon years**. Combining CGWB + GSDA increases trend-monitored catchments from **355 (68.5%) to 456 (88.0%)** (+`101` catchments!).
2. **Alarming Inter-Agency Trend Divergence (`rho = 0.1493`):**
   - While raw water levels at `48` collocated pairs (`<100 m`) correlate strongly (`rho = 0.8469`, `docs/16`), catchment-median **decadal slopes ($\beta$)** between CGWB (`2015–2023`) and GSDA (`2015–2024`) across `348` shared basins correlate at only **`rho = 0.1493` (`p = 0.0053`)**!
   - Among the **12 current MAR Category A basins**, only **2** (`4081044860`, `4081078260`) show depletion in GSDA dugwells; **2** are flat (`0.000 m/yr`), and **8 show apparent recovery** in GSDA (`-0.08` to `-0.30 m/yr` across `1–20` dugwells)!
   - **Why:** (a) CGWB dataset cuts off at **2023** (missing 2024's post-2023 water levels), (b) GSDA is 100% shallow unconfined dugwells (median depth `11.4 m`, `SRC-05`), whereas CGWB mixes piezometers/dugwells, and (c) intra-basin trend variance is large (`mean SD = 0.26 m/yr`, `max SD = 2.40 m/yr`), with **81 of 370 basins relying on a single trend well**!
3. **Statistical Recommendations for Stage C:**
   - Process GSDA and CGWB separately *and* combined (`2015–2024` aligned window, stratified by `well_type` / depth where known).
   - Replace single-season May-only Theil-Sen with **Seasonal Kendall / Sen's Slope across both pre-monsoon (May) and post-monsoon (Nov)**, plus **Modified Mann-Kendall (`Hamed-Rao` / `Yue-Wang` autocorrelation check)** and **Sen's 95% Confidence Interval (`theilslopes` `low_slope, high_slope`)** so trends overlapping `0` are labeled `Statistically Indistinguishable from Zero` rather than forcing noisy `+0.010 m/yr` into MAR Cat A!
   - Enforce minimum **spatial representativeness** (e.g., `>= 3` wells AND nearest-neighbor/grid-cell dispersion check, downgrading 1-well basins from `High` to `Low/Moderate` confidence regardless of well count).
