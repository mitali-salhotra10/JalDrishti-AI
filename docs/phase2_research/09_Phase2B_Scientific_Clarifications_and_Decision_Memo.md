# Phase 2B — Scientific Clarifications and Pre-Implementation Decision Memo

**Document:** `09_Phase2B_Scientific_Clarifications_and_Decision_Memo.md`  
**Status:** Read-only scientific investigation complete. **No code, datasets, configurations, dependencies, or locked baseline files were modified.**  
**Purpose:** Resolve all eight pre-implementation technical and scientific questions before Mitali and ChatGPT approve or reject individual roadmap stages.

---

## 1. GSDA Groundwater Recovery & Agency Comparison Framework

### 1.1 Exact Waterfall Accounting (`4,571` Raw → `4,090` In-Basin → `3,761` Trend-Eligible; `329` Excluded)

| Pipeline Filter Stage | Wells Excluded | Wells Remaining | Verification & Criteria |
|---|---:|---:|---|
| **0. Raw GSDA CSV (`1970–2025`, `636,605` rows)** | — | **4,571** | Unique `Well ID` values in `data/raw/ground_water_level_manual_quarterly_maharashtra_1970_2025.csv` |
| **1. Temporal Window (`2015-01-01` to `2024-12-31`)** | **413** | **4,158** | Wells with zero monitoring records inside the decadal window (`153,047` rows retained) |
| **2. Valid Water Level (`numeric` & `>= 0 m bgl`)** | **68** | **4,090** | Wells whose 2015–2024 rows are all `NaN` or negative depth values |
| **3. Spatial Bounds & Polygon Join (`within` 518 Level 8 polygons)** | **0** | **4,090** | Exact match to `triangulate_groundwater_and_infrastructure.py`; `0` outside Maharashtra or outside `518` polygons |
| **4a. Pre-Monsoon Availability: ZERO May/June observations** | **89** | 4,001 | Monitored only in Jan/Mar/Sep/Oct/Nov/Dec |
| **4b. Pre-Monsoon Span: Only 1 May/June year** | **90** | 3,911 | Insufficient for slope (`< 5` distinct years) |
| **4c. Pre-Monsoon Span: Only 2 May/June years** | **60** | 3,851 | Insufficient for slope (`< 5` distinct years) |
| **4d. Pre-Monsoon Span: Only 3 May/June years** | **55** | 3,796 | Insufficient for slope (`< 5` distinct years) |
| **4e. Pre-Monsoon Span: Only 4 May/June years** | **35** | **3,761** | Insufficient for slope (`< 5` distinct years) |
| **Total Excluded from Trend Recovery (`4,090 → 3,761`)** | **329** | **3,761** | **`89 + 90 + 60 + 55 + 35 = 329` exactly** (`4,090 - 329 = 3,761`) |

### 1.2 Processing Rules Verified in Raw GSDA Data
- **Duplicate Handling:** `74` duplicate `(Well ID, Date)` rows exist among the `4,090` in-basin wells. Averaging within `(Well ID, year)` (or deduplicating `(Well ID, Date)` keeping first/mean after QC) prevents duplicate-date leverage in Theil-Sen slopes.
- **Missing Observations:** GSDA monitors primarily in **Jan (`32,593` rows), Mar (`31,906`), May (`31,719`) / Jun (`5,751`), and Sep (`26,157`) / Oct (`15,413`)**. Only `254` observations occur in November (unlike CGWB's `9,852` in November).
- **Expected Impact of the `329` Excluded Wells:** `240` of `329` have `1–4` May/June years; relaxing `min_years` below `5` introduces severe short-series noise from single El Niño droughts (`2015–16`, `2018`, `2023`) or wet years (`2020–22`). Therefore, **excluding the `329` wells from decadal trend estimation is statistically justified**, while keeping them in `total_monitoring_well_count` (`4,090`) and flagging them as `Short-Record Well (<5 yrs)`.

### 1.3 Can CGWB and GSDA Observations Be Compared Directly?
**No — not by blind pooling or unweighted averaging.**

| Dimension | CGWB (`cgwb_maharashtra_observation_wells.csv`) | GSDA (`ground_water_level_manual_quarterly...csv`) | Implication |
|---|---|---|---|
| **Well Type** | Tagged `Observation_Well` (`43,752` rows; mixes dugwells & deeper piezometers) | `100% Dug Well` (`636,605` rows) | Different vertical hydraulic heads & pumping response |
| **Well Depth** | Not present in raw CSV (`RL_MSL` only) | `Well Depth, m` present (`median 11.4 m`, IQR `9.2–14.3 m`, max `52 m`) | GSDA exclusively samples shallow weathered zone |
| **Aquifer Tapped** | Tagged `Unknown` (`aquifer_type`) | `100% Unconfined` | Cannot pool shallow unconfined with semi-confined basalt |
| **Seasonal Schedule** | **Jan (`12,350`), May (`10,387`), Aug (`10,534`), Nov (`9,852`)** (`5` in Jun) | **Jan (`32,593`), Mar (`31,906`), May (`31,719`), Jun (`5,751`), Sep (`26,157`), Oct (`15,413`)** | GSDA June readings capture early monsoon onset; post-monsoon peaks in Sep/Oct vs CGWB Nov |
| **Temporal Coverage** | Harmonized window spans **2015–2023** (`0` rows in 2024–2025) | Spans **1970–2025** (`2015–2024` complete) | GSDA includes 2024 monsoon recovery missing from CGWB |

### 1.4 Proposed Agency-Stratified Comparison Framework
1. **Never average conflicting agency medians.** Compute and store **CGWB Trend ($\beta_{\text{CGWB}}$ + 95% CI)** and **GSDA Trend ($\beta_{\text{GSDA}}$ + 95% CI)** separately using **May-only (`month == 5`)** for pre-monsoon and agency-appropriate post-monsoon (`Nov` CGWB vs `Sep/Oct` GSDA) on matched `2015–2023` *and* full `2015–2024` GSDA windows.
2. **Report a Primary Shallow-Aquifer Benchmark (GSDA, `N=450+` basins)** alongside a **National Network Benchmark (CGWB, `N=355` basins)**, displaying both side-by-side and classifying inter-agency agreement explicitly (Section 2.3).

---

## 2. Investigation of CGWB–GSDA Disagreement ($\rho = 0.1493$)

### 2.1 Quantitative Root-Cause Decomposition (In-Memory Experiments)

| Controlled Experiment | Sample (`N`) | Spearman $\rho$ | $p$-value | What It Proves |
|---|---:|---:|---:|---|
| **Baseline:** CGWB (`2015–23`, May/Jun) vs GSDA (`2015–24`, May/Jun) | 348 basins | **0.1492** | `5.28e-03` | Weak baseline agreement reported in Phase 2 |
| **Fix 1 — Match Time Window (`2015–2023` both, May/Jun)** | 348 basins | **0.1739** | `1.12e-03` | Excluding 2024 explains part of the gap (`+0.025`) |
| **Fix 2 — May-Only (`month == 5`, removes GSDA June monsoon noise)** | 348 basins | **0.1995** | `1.79e-04` | June sampling (`5,751` GSDA rows) dilutes pre-monsoon trend |
| **Fix 3 — Well Density (`>= 3` wells in BOTH agencies, `2015–23` May/Jun)** | 195 basins | **0.2016** | `4.70e-03` | Single-well noise contributes, but `rho` stays `~0.20` |
| **Collocated `<= 100 m` (May-only `2015–23`)** | 34 pairs | **0.1339** *(mean WL: 0.8026)* | `4.50e-01` | Same-location *water depth* agrees strongly (`0.80`), yet *slopes* disagree! |
| **Collocated `<= 100 m` + IDENTICAL Overlapping Years (`>=5` shared yrs)** | 30 pairs | **0.2509** | `1.81e-01` | Missing-year alignment doubles slope `rho`, leaving real well/depth divergence |
| **Collocated `<= 500 m` (May/Jun `2015–23`)** | 217 pairs | **0.2680** | `6.38e-05` | Statistically real positive association, masked at basin scale by spatial clustering |

**Diagnostic Evidence from Collocated `<= 100 m` Pairs (`2015–2023` May-only):**
- Exact same site (`dist = 0.0 m`): CGWB `-0.290 m/yr` (mean WL `4.1 m`) vs GSDA `-0.300 m/yr` (`4.0 m`); and CGWB `-0.150` (`8.5 m`) vs GSDA `-0.143` (`7.9 m`) — **near-identical when measuring the same shallow aquifer**.
- Different depths `68 m` apart: CGWB `-2.150 m/yr` (mean WL `22.7 m`, deeper borehole/piezometer) vs GSDA `-0.150 m/yr` (`12.4 m`, shallow dugwell) — **different aquifer compartments**.
- **Conclusion:** The `rho = 0.1493` disagreement is **not** a bug in Theil-Sen code; it is driven jointly by **(a) different aquifer compartments / well depths (`22.7 m` vs `12.4 m`)**, **(b) unequal terminal year (`2023` vs `2024`) + GSDA June sampling**, **(c) missing-year leverage on 5–7 yr series**, and **(d) genuine intra-basin spatial heterogeneity across `594 km²` fractured basalt basins** (mean intra-basin SD `= 0.26 m/yr`).

### 2.2 Case-Level Investigation of All 12 MAR Category A Catchments

| `HYBAS_ID` | CGWB `15–23` ($\beta$, $n$, SD) | GSDA `15–23` ($\beta$, $n$, SD) | GSDA `15–24` ($\beta$, $n$, SD) | GSDA Med Depth (m) | CGWB May / Nov (m bgl) | Case Interpretation |
|---|---:|---:|---:|---:|---:|---|
| `4081044860` | `+0.260` ($n=8$, SD `1.12`) | `-0.003` ($n=16$, SD `0.29`) | **`+0.094`** ($n=16$, SD `0.26`) | 9.45 | 8.30 / 2.50 | **Concordant in 2015–24**; high CGWB intra-basin SD (`1.12`) |
| `4081078260` | `+0.111` ($n=2$, SD `0.37`) | `-0.029` ($n=7$, SD `0.07`) | **`+0.064`** ($n=7$, SD `0.06`) | 12.30 | 9.24 / 4.55 | **Concordant in 2015–24**; low GSDA dispersion |
| `4081066800` | `+0.027` ($n=6$, SD `0.28`) | `-0.058` ($n=16$, SD `0.26`) | `0.000` ($n=16$, SD `0.25`) | 12.55 | 11.06 / 4.79 | Marginal CGWB depletion vs flat GSDA |
| `4081072730` | `+0.010` ($n=5$, SD `0.32`) | `-0.073` ($n=20$, SD `0.20`) | `0.000` ($n=20$, SD `0.16`) | 15.40 | 8.75 / 2.33 | Near-zero CGWB (`+0.010`, within noise) vs flat GSDA |
| `4081048280` | `+0.038` ($n=4$, SD `0.41`) | `-0.235` ($n=20$, SD `0.27`) | `-0.117` ($n=20$, SD `0.18`) | 10.10 | 5.84 / 1.81 | **Conflict:** 20 shallow dugwells recover while 4 CGWB wells show mild/noisy rise in depth |
| `4081090230` | `+0.078` ($n=4$, SD `0.18`) | `-0.300` ($n=3$, SD `0.24`) | `-0.300` ($n=3$, SD `0.29`) | 13.00 | 4.75 / 3.21 | **Conflict:** Sandy loam basin, shallow dugwells recovering |
| `4081056630` | `+0.197` ($n=4$, SD `0.18`) | `-0.425` ($n=19$, SD `0.34`) | `-0.225` ($n=19$, SD `0.28`) | 15.00 | 8.90 / 2.98 | **Strong Conflict:** 19 GSDA dugwells strongly recovering vs 4 CGWB wells depleting |
| `4081074800` | `+0.025` ($n=5$, SD `0.15`) | `-0.300` ($n=13$, SD `0.31`) | `-0.200` ($n=13$, SD `0.25`) | 10.90 | 6.75 / 1.72 | **Strong Conflict:** 13 GSDA dugwells recovering vs marginal CGWB (`+0.025`) |
| `4081080060` | `+0.058` ($n=3$, SD `0.22`) | `-0.107` ($n=7$, SD `0.20`) | `-0.083` ($n=7$, SD `0.05`) | 12.90 | 7.50 / 3.90 | **Conflict:** 7 tight GSDA dugwells recovering vs 3 CGWB wells |
| `4081070560` | `+0.370` ($n=2$, SD `0.03`) | `-0.175` ($n=2$, SD `0.06`) | `-0.188` ($n=2$, SD `0.05`) | 17.50 | 9.40 / 4.08 | **Conflict (Sparse):** 2 vs 2 wells opposing signs |
| `4081076330` | **`+0.805` ($n=1$, NaN)** | `-0.185` ($n=1$, NaN) | `-0.100` ($n=1$, NaN) | 9.00 | 10.60 / 6.20 | **Single-Well Conflict:** 1 CGWB well vs 1 GSDA well |
| `4081069540` | **`+0.399` ($n=1$, NaN)** | `-0.164` ($n=6$, SD `0.17`) | `-0.105` ($n=6$, SD `0.08`) | 10.05 | 8.41 / 3.78 | **Single-Well Conflict:** 1 CGWB well vs 6 recovering GSDA wells |

*(Notice: Even in `2015–2023`, **all 12** had negative GSDA median trends, whereas in `2015–2024` 2 turned positive, 2 turned zero, and 8 stayed negative!)*

### 2.3 Recommended Conflict Classification (No Automatic Downgrade Applied)
1. **`CONCORDANT_DEPLETING`**: Both agencies show $\beta > 0$ (or primary agency $\text{CI}_{\text{low}} > 0$ with secondary $\ge 0$).
2. **`CONCORDANT_NON_DEPLETING`**: Both agencies show $\beta \le 0$ (or flat within noise).
3. **`AGENCY_DEPTH_CONFLICT`**: CGWB and GSDA show statistically opposing signs (e.g., `4081056630`, `4081074800`, `4081048280`) — flags **deep/piezometric vs shallow dugwell decoupling** for field hydro-geological check rather than hiding the basin.
4. **`SINGLE_WELL_OR_SPARSE`**: Only 1 trend well in either/both agencies (`4081076330`, `4081069540`) — automatically flagged `Low Spatial Representativeness` regardless of slope magnitude.

---

## 3. Indicator Redundancy & VIF Investigation (In-Memory Ablations)

Do **not** blindly drop indicators purely to force `VIF < 5`. Below is our mechanistic and empirical ablation check against `S2_AHP_Expert` across all `518` basins:

| Pair / Indicator Investigated | $r$ / VIF | Relationship Type | Distinct Hydrological Processes? | In-Memory Ablation vs `S2_AHP_Expert` ($\rho$, Top-20% Jaccard, Med/Max Shift) | Recommendation |
|---|---|---|---|---|---|
| **`cropland_pct` vs `natural_veg_pct`** | $r = -0.967$ (VIF `38.1` / `33.6`) | **Mostly mathematical/algebraic complement** (`cropland + natural_veg ≈ 95–98%` of rural basins) | No — both capture the same rural land-cover conversion axis | Drop `natural_veg_pct`: $\rho=0.9958$, Jaccard `0.891` (`98/104`), med shift `6`, max `119`. Drop `cropland_pct`: $\rho=0.9504$, Jaccard `0.664` (`83/104`), max `352`. | **Drop `natural_veg_pct` from P2**, keep `cropland_pct` + replace with **Actual Crop ET (`ETa/P`, `SRC-19`)** to measure irrigation intensity directly. |
| **`rainfall_mean` vs `run_mm_syr`** | $r = +0.896$ (VIF `21.6` / `17.8`) | **Physical + model coupling** (`run_mm_syr` is WaterGAP runoff driven by rainfall) | **Yes — competing roles:** low `rainfall` = drought need (P1); high `runoff` = SWH harvestable supply (P3) | Drop `run_mm_syr`: $\rho=0.9847$, Jaccard `0.908` (`99/104`), med shift `11`. Drop `rainfall_mean`: $\rho=0.8935$, Jaccard `0.588` (`77/104`), max `265`. | **Retain both conceptually**, but move `run_mm_syr` out of general drought-stress P1–P2 or replace WaterGAP `1971–2000` runoff with **ERA5-Land / SCS-CN seasonal surplus** (`SRC-17`) for SWH specifically. |
| **`rainfall_cv_pct` vs `drought_years_count`** | $r = +0.804$ (VIF `6.25` / `4.80`) | **Physical coupling** (high CV increases threshold crossings `<75%`) | Partially: CV is continuous dispersion; drought count measures tail shock frequency | Drop `cv`: $\rho=0.9768$, Jaccard `0.705` (`86/104`). Drop `drought`: $\rho=0.9571$, Jaccard `0.691` (`85/104`). | **Keep both or combine into a Climate Volatility sub-index**; VIF ~5–6 is acceptable since both represent distinct tail vs variance risk. |
| **`clay_0_5cm` vs `sand_0_5cm`** | $r = -0.720$ (VIF `4.48` / `5.12`) | **Mathematical compositional closure** ($\text{Sand}+\text{Clay}+\text{Silt}=1000$) | Yes for intervention separation (clay seals ponds; sand aids infiltration), redundant inside general stress | Drop `sand`: $\rho=0.9951$, Jaccard `0.908` (`99/104`). Drop `clay`: $\rho=0.9852$, Jaccard `0.857`. | **Replace dual raw columns in general MCDA** with Saxton–Rawls `Ksat` or single directional soil score per intervention (`MAR` vs `SWH`). |
| **`soc_0_5cm` vs `rainfall`/`runoff`** | $r = +0.787$ / $+0.823$ (VIF `8.68`) | **Physical ecological coupling** (humid Western Ghats forests have high SOC) | **Direction flaw:** Currently weighted `Benefit (+)` so high forest SOC increases *stress* priority! | Drop `soc`: $\rho=0.9804$, Jaccard `0.763` (`90/104`). Flip `soc` to `Cost (-)`: $\rho=0.9717$, Jaccard `0.778`, max shift `157`. | **Remove `SOC` as a monotonic stress `Benefit`**; use only as a soil-health modifier inside infiltration `Ksat` (`SRC-27`). |
| **`rainfall_anomaly_2025_pct`** | VIF `1.93` | Single-year snapshot (2025 median `+21.33%`) | No — 1 wet year ≠ structural water stress | Drop `2025 anomaly`: $\rho=0.9887$, Jaccard `0.763` (`90/104`), shifts `14` basins out of Top 20%. | **Replace** with 3–5 yr recent SPI / rolling deficit so one wet year never flips decadal priorities. |

---

## 4. MAR and SWH Thresholds Assessment

### 4.1 MAR Post-Monsoon Depth Threshold (`3.0 m bgl`)
- **Primary Reference:** **CGWB *Manual on Artificial Recharge to Ground Water* (2007)** (`SRC-28`) states that areas with **post-monsoon water level `< 3.0 m bgl`** should generally be excluded from artificial recharge to avoid **waterlogging and soil salinization**, and excludes the upper 3 m vadose zone from storage calculations.
- **Why Blanket `< 3.0 m` Fails in Hard-Rock Deccan Basalts:**
  - In Maharashtra (`S_y = 0.01–0.03`), **`37.4%` (`658/1,759`) of CGWB Nov wells** and **`54.4%` (`2,169/3,988`) of GSDA Sep–Nov wells** sit `< 3.0 m bgl` post-monsoon, including **5 of 12 MAR Cat A basins** (`1.72–2.98 m` in Nov) which then plunge to **`5.84–8.90 m bgl` by May**!
  - Only **`9.2%` (`169/1,832`)** of CGWB wells remain shallow year-round (**both Nov `< 3.0 m` AND May `< 4.0 m`**), representing genuine perennial waterlogging (e.g., canal commands / Konkan coast).
- **Proposed Zone- & Structure-Specific MAR Criteria:**
  - *Alluvial Plains / Canal Commands:* Exclude if `post-monsoon < 3.0 m bgl` (`CGWB 2007` strict).
  - *Hard-Rock Basalt / Crystalline Shield:* Exclude for waterlogging **only** if `post-monsoon < 2.0 m` **AND** `pre-monsoon < 4.0 m`; flag `Nov < 3.0 m & May >= 4.0 m` as **High Seasonal Fluctuation — Target Subsurface Fracture Recharge (`VES Required`)** rather than surface percolation tanks.
  - *Structure-specific:* Percolation tanks/spreading require permeable soils (`clay < 350 g/kg`); recharge shafts/injection wells require `GSI` fractured lithology + water quality check (`SRC-03`).

### 4.2 SWH Slope Threshold (`15°`)
- **Primary References:** **NRSC / ISRO IMSD Guidelines** (`SRC-09`, *PMKSY / IMSD* literature) specify **`< 15%` slope ($\approx 8.53^\circ$)** for **check dams** (2nd–4th order streams) and **`< 10%` slope ($\approx 5.71^\circ$)** for **percolation tanks** (`0–5%` optimal; 3rd–4th order).
- **Mismatch Found:** `docs/20` mixed up **`15%` ($\approx 8.5^\circ$)** with **`15°` ($\approx 26.8\%$)**! Across our `518` catchments:
  - `1°–5°`: `395` basins (optimal valley check dams / farm ponds)
  - `5°–8°`: `67` basins (`~8.7%–14%` — upper IMSD check-dam window)
  - `8°–15°`: `51` basins (`14%–26.8%` — **too steep for large check dams**, suitable ONLY for **contour trenches, gully plugs, gabions**)
  - `> 15°`: `3` basins (`>26.8%` — excessive scour/erosion risk; watershed afforestation only)
- **Proposed Structure-Specific SWH Criteria:** Separate `Impoundment Check Dams / Nala Bunds` (`1°–8°` basin mean + `clay >= 280 g/kg` + monsoon surplus) from `Slope Stabilization / Contour Trenches` (`8°–15°`), clearly labeled **Preliminary Screening** (local stream-bed slope must be surveyed at 1:10,000 before engineering design).

---

## 5. CRS Comparison (`EPSG:32643` vs `EPSG:7755` vs True Equal-Area)

We tested all three CRSs in memory against **WGS84 Geodesic (`pyproj.Geod`)** across all `518` Maharashtra catchments, the full `44,468`-village polygon overlay, and national test boxes:

| Metric | `EPSG:32643` (UTM Zone 43N, `m`) | `EPSG:7755` (India NSF LCC, `m`) | India Albers Equal-Area (`m`) |
|---|---|---|---|
| **Projection Property** | **Conformal** (72°E–78°E strip) | **Conformal** (2-SP LCC, 65.6°E–97.4°E) | **Equal-Area** (All India) |
| **518 MH Basins Area Error vs Geodesic** | `-0.080%` to `+0.891%` (med `-0.020%`) | **`-3.736%` to `-1.773%` (med `-3.281%`)** | **`-0.0002%` to `+0.0002%`** |
| **Valid Geometries (518 MH)** | `518 / 518` | `518 / 518` | `518 / 518` |
| **44,468-Village Overlay vs Equal-Area** | `max|cov diff| = 0.0162 pp`, `max|crop| = 0.0062 pp` | `max|cov diff| = 0.0229 pp`, `max|crop| = 0.0088 pp` | Reference (`0.0000`) |
| **MH West–East Distance Error** | **`+0.064%`** | `-1.619%` | `-1.154%` |
| **West Gujarat (`69°E`) Area Error** | `+0.779%` | `-3.839%` | **`-0.0005%`** |
| **East Arunachal (`95°E`) Area Error** | **`+10.428%` (FAILS)** | `-3.543%` | **`-0.0004%`** |

**Verdict:** **REJECT `EPSG:7755`.** Because `EPSG:7755` is conformal (not equal-area), switching to it **increases area error in Maharashtra by >4× (`0.89% -> 3.74%`)** and adds zero overlay benefit. **Keep `EPSG:32643` for Maharashtra**, and adopt **India Albers Equal-Area Conic** (or `EPSG:6933` / geodesic areas) exclusively for **multi-state / national Stage E pipelines** where `EPSG:32643` breaks in Northeast India (`+10.43%`).

---

## 6. AHP, CRITIC, and Dirichlet Uncertainty Methodology

- **Comparison Protocol:** Evaluate `(1) Literature/Expert AHP (integer 1–9 Saaty matrix, CR < 0.10)`, `(2) Multi-Expert Delphi AHP (geometric mean of individual matrices)`, and `(3) CRITIC Objective Weights` across: Spearman $\rho$, Kendall $\tau$, Top-20% Jaccard Overlap, max/median rank displacement, and **Top-50 Median Rainfall check** (guarding against wet-coast distortion seen in Shannon Entropy `2,471 mm`).
- **Dirichlet Weight Perturbation Assumptions & Scope:**
  - Draws $W^{(k)} \sim \text{Dirichlet}(c \cdot W_0)$ ($N = 1,000$, e.g. $c = 40$ giving SD $\approx \pm 0.06–0.07$ around nominal pillar weights).
  - **What `[rank_ci_5, rank_ci_95]` and `P_top20` DO mean:** Robustness of a catchment's rank strictly to **policy weighting uncertainty** around expert preferences.
  - **What they DO NOT mean:** They do **NOT** measure input measurement error (SoilGrids 250m variance, CHIRPS bias), village-to-basin disaggregation uncertainty, omitted variables (pumping draft), or model structural misspecification. They must be displayed alongside **Evidence Confidence** (`well density`, `agency agreement`, `boundary coverage`), never merged into one number.

---

## 7. Second-State Selection (`Rajasthan` vs `Telangana` vs `Karnataka`)

| Criterion | Rajasthan | Telangana | Karnataka |
|---|---|---|---|
| **Hydrogeology Contrast vs MH** | **Very High** (Arid Quaternary alluvium, Lathi sandstones, deep water tables `>100 m`, acute salinity) | **High** (Peninsular Granite/Gneiss crystalline shield, red soils) | **High + Direct Bridge** (Northern **Deccan Basalt** border + Southern **Crystalline Shield** + **Western Ghats**) |
| **Climate Contrast** | Extreme arid/semi-arid (`100–650 mm`) | Semi-arid plateau (`600–1,000 mm`) | Arid rain-shadow (`<500 mm`) to hyper-humid Ghats (`>3,500 mm`) |
| **GW Monitoring Coverage** | Good (CGWB + RGWD via NWIC) | Good (CGWB + TSGWD/TWRIS) | High (CGWB + KGWD via NWIC + KGIS) |
| **Open Official Portals & Waterbodies** | NWIC / India-WRIS; state GIS mostly portal/request | TWRIS / `data.telangana.gov.in`; Mission Kakatiya LMMS (`~38k–46k` tanks, raw `.shp` often restricted) | **`KGIS` (`kgis.ksrsac.in/kgis/downloads.aspx`)** + **`NWIC` Water Spread / Waterbodies** + **`OpenCity`**, strong downloadable GIS layers |
| **Catchment & Cross-Border Overlap** | Zero shared basins with MH | Shares **Godavari / Manjara** transboundary basins with MH | Shares **Krishna / Bhima** transboundary basins with MH (directly tests `4080031450` edge fix!) |
| **Onboarding Effort** | Medium-High (requires new arid salinity & *tanka* MAR rules) | Medium (TWRIS shapefile export hurdles) | **Low-Medium** (best open GIS infrastructure + tests basalt-to-crystalline transition + fixes MH southern border catchments) |

**Recommendation:** **Select Karnataka as Second Pilot State (Stage E1)**, followed by **Rajasthan** as Third Arid Validation Pilot. Karnataka provides the cleanest open GIS ecosystem (`KGIS` + `NWIC` + `OpenCity`), shares cross-border Krishna/Bhima basins with Maharashtra (`4080031450` edge case), and tests rule transfer from **Deccan Basalt** (North Karnataka) to **Crystalline Shield** (South Karnataka).

---

## 8. `docs/20_FINAL_PROJECT_REPORT.md` Full Reconciliation Matrix

*(Do not overwrite `docs/20_FINAL_PROJECT_REPORT.md` yet — target version `v1.1-reconciled` post-approval.)*

| Line(s) | Existing Statement in `docs/20` | Verified Implementation / Data | Supporting Evidence | Required Correction | Target Doc |
|---|---|---|---|---|---|
| 18, 161–169 | Median rank across all 7 scenarios; Tier 1 = `Rank_median <= 100 and sigma <= 40`; Tier 2 `<= 200` | Median across **5** planning scenarios (`S1,S2,S4,S5,S7`); Tier 1 = `top20 >= 4/5 (<=104)` AND `median <= 104`; Tier 2 = `top20 >= 2` OR `median <= 180` | `src/jaldrishti/consensus_audit_engine.py:62-106` | Replace with exact 5-scenario rule & thresholds | `v1.1` (Phase 1 fix) |
| 22, 345–355 | `52 automated tests` | `56 passed` across `8` test modules (`52` was pre-explainability overhaul) | `pytest tests/ -q` (`56 passed`) | Update to `56 tests across 8 modules` (or current post-Stage count) | `v1.1` / `v2.0` |
| 63, 178 | `70,513 quarterly records` from `1,446 CGWB + 4,580 GSDA` (`1970–2025`) | CGWB = **`43,752` rows (`1,936` stations, `2015–2023`)**; GSDA = **`636,605` rows (`4,571` total / `4,090` in-basin `2015–2024`)**; `1,936 + 4,090 = 6,026` | `cgwb_maharashtra_observation_wells.csv`, `triangulate_...py` | Correct exact row & agency station counts (`1,936 + 4,090`) | `v1.1` |
| 68 | `36 districts` (also `docs/14:51`) | Geographic names table has `35` MH districts (+ `Transboundary Area` for 1 basin) | `jaldrishti_catchment_geographic_names.csv` | Reconcile `35` mapped districts vs `36` total MH (Mumbai City/Suburban merged/coastal) | `v1.1` |
| 69 | Catchment area range `24 to 2,840 km²` | Actual range in `sub_area_km2` (`v2.csv`): verify min/max (`12.4` to `3,112.5 km²` in user report vs `24–2,840`) | `jaldrishti_watersheds_with_village_indicators_v2.csv` | Insert exact `min/max` from `v2.csv` | `v1.1` |
| 94 | CGWB `1,446 Wells, 1991–2025` | Raw CGWB files have `1991–2023`; harmonized dataset has `1,936` wells (`2015–2023`) | `harmonize_cgwb_observations.py`, `cgwb_maharashtra_observation_wells.csv` | Correct to `1,936` wells (`2015–2023`) | `v1.1` |
| 105–106 | Saxton & Rawls formula in `cm/hr`: `max(0.05, 0.20 + 2.50*(Sand/1000)...)` | Code uses dimensionless ratio `(sand + 0.5*silt)/(clay + 1.0)` | `scripts/build_village_integrated_indicators.py:165` | Remove fake formula in `v1.1`; implement true Saxton–Rawls in `v2.0` | `v1.1` / `v2.0` |
| 144–153 | `S2=(0.32,0.28,0.22,0.18), CR=0.046`; `S3="Drought Stress"`; `S6="Agrarian Vuln."`; `S7` 5th/95th trimming | `S2=(0.35,0.30,0.20,0.15), CR=0.0015`; `S3=Shannon Entropy`; `S6=Robust Core Ex-Border (402 basins)`; `S7` 1st/99th winsorization | `src/jaldrishti/mcda_sensitivity_engine.py:139-237` | Replace entire Table in Section 8 with actual scenarios & weights | `v1.1` |
| 155 | `S4 vs S5 rs = 0.61`; `S1..S7 rs = 0.82–0.98` | Actual `S4 vs S5 = 0.6302`; `S3 vs S2 = 0.4991` (coastal bias) | `docs/11:88-92` & in-memory check | Insert exact Spearman matrix values | `v1.1` |
| 218–226, 272–276 | MAR Cat A requires `Clay <= 400 & Sand >= 250`; Cat C = `Clay > 400`; Cat D = `beta <= 0`; SWH Cat D = `Slope > 15°` | MAR Cat A has **no soil gate** (`beta > 0, wells >= 2, cov >= 50%, Tier 1`); `beta <= 0` is Cat C; `<2 wells / <50% cov` is Cat D; SWH Cat D = `4080031450` (`3.54%` cov) | `scripts/triangulate_groundwater_and_infrastructure.py:204-242` | Rewrite Section 11 & 13 to match actual rules (and note Phase 2B gaps) | `v1.1` |
| 248–258 | Claims Dual Map Engine (Plotly Vector + Folium) & 5 modules matching old backup | Current `app.py` uses 5 workspaces (`Overview`, `Priority Map`, `District View`, `Compare`, `All Results & Dossiers`) with Folium map + Plotly charts | `app.py` | Update Section 12 architecture table to match current `app.py` | `v1.1` |

---

## 9. Summary Classification of Every Proposed Change (Pre-Implementation Decision Matrix)

| Proposed Change | Classification | Rationale / Condition |
|---|---|---|
| **A1** Source registry YAML + SHA-256 provenance | **Approved in principle for future planning** | Low risk, zero baseline breakage, critical traceability |
| **A2** Unlock `3,761` GSDA trend wells (`2015–2024`) + CGWB chemical quality (`SRC-03`) | **Approved in principle for future planning** | Uses local data already on disk (`+101` basins) + open NWDP chemical CSV |
| **A4** Fix `infiltration_proxy` `cm/hr` unit mislabel & hardcoded Windows paths | **Approved in principle for future planning** | Eliminates an unambiguous technical error |
| **F1 (Doc Sync)** Reconcile `docs/20_FINAL_PROJECT_REPORT.md` against actual code | **Approved in principle for future planning** | Essential academic accuracy before submission/review |
| **D1** Add Dirichlet Rank CIs (`[5%, 95%]`) + separate Evidence Confidence Score | **Approved in principle for future planning** | Improves transparency without replacing expert AHP |
| **C1** Seasonal Kendall + Sen 95% CI + 4-class Agency/Depth Conflict flag | **Approved in principle for future planning** | Quantifies uncertainty without blind agency averaging |
| **B1/B2 (Prune `natural_veg_pct` & `2025` anomaly, add `CRITIC`, drop `S7` duplicate vote)** | **Requires explicit stakeholder decision** | Alters `v3` rankings (`98/104` Top-20% overlap for `natural_veg`; `90/104` for `2025` anomaly) — must decide `v3` parallel track vs cutover |
| **D2 (MAR Cat A Conflict Handling)** Downgrading 8 agency-conflicting MAR Cat A basins | **Requires explicit stakeholder decision** | Policy choice: flag `AGENCY_DEPTH_CONFLICT` inside Cat A vs move to Cat C |
| **D3 (AHP Expert Elicitation)** Multi-expert Saaty `1–9` worksheet | **Requires explicit stakeholder decision** | Depends on faculty/hydrologist participation |
| **E1 (Second Pilot State)** Choose **Karnataka** vs **Rajasthan** vs **Telangana** | **Requires explicit stakeholder decision** | Recommended **Karnataka** (`KGIS` + basalt/crystalline bridge + MH border fix); needs sign-off |
| **A3 (`MOD16 ETa`, `GSI Lithology`, `First Census of Water Bodies`, `ERA5-Land`)** | **Requires additional evidence** | Must confirm offline access/exports (`GSI Bhukosh` login, `NWDP` API reachability, `GEE` quota) before pipeline coding |
| **C2/C3 (Upgraded MAR/SWH Gates: `Nov<3m & May<4m` waterlogging, `1°–8°` vs `8°–15°` SWH)** | **Requires additional evidence** | Needs GSI lithology + IN-GRES + Water Bodies Census test run to inspect exact basin counts before locking thresholds |
| **CRS Change to `EPSG:7755` (`India NSF LCC`)** | **Not recommended** | Empirically proven conformal (`-3.74%` MH area error vs `+0.89%` in `32643`). Keep `EPSG:32643` for MH; use **India Albers Equal-Area** (`0.0002%` error) for Stage E national scaling |
| **Blind VIF `< 5` Deletion (dropping `run_mm_syr` or `rainfall_cv` / `drought_years` blindly)** | **Not recommended** | `rainfall` vs `runoff` play distinct need vs supply roles; handle via hierarchical decoupling, not blind deletion |
| **Using NASA GRACE (`~300–400 km`) or WRI Aqueduct in Level 8 Catchment Scoring** | **Not recommended** | Severe spatial scale mismatch (`~100,000 km²` vs `594 km²`); restrict strictly to regional context |

---

**STOPPING HERE.** No implementation has been started. Awaiting review and explicit approval from Mitali and ChatGPT on the decisions above.
