# JalDrishti-AI — Stage 2 Final Scientific Clarification Audit

**Document ID:** `JD-DOC-STAGE2-CLARIFICATION-AUDIT`  
**Audit Scope:** Verification-only clarification of Stage 2 (`S2.1`–`S2.2`) prior to closing Approval Gate 2  
**Code & Data Audited:** `src/jaldrishti/gw_validation_v3.py`, `data/processed/v3/jaldrishti_gw_agency_stratified_v3.csv` (`518 x 53`), `data/processed/v3/gw_station_exclusion_ledger_v3.csv` (`6,507 x 25`), raw CGWB/GSDA CSVs  
**Restrictions Observed:** Zero changes to baseline datasets, AHP/MCDA methodology, MAR/SWH classifications, groundwater classification logic, or Stage 3/`v3` MCDA modules.

---

## 1. Task 1 — Clarification of Classification Architecture

### 1.1 Is `UNMONITORED_OR_NO_TREND` a Fifth Conflict Class?
- **No — scientifically it is a monitoring-availability / trend-eligibility status**, not a fifth inter-agency hydrogeological conflict category.
- In `src/jaldrishti/gw_validation_v3.py` (`CONFLICT_CLASSES`, lines 21–27, and `classify_agency_conflict()`, lines 465–518), `UNMONITORED_OR_NO_TREND` is placed inside the `conflict_class` column strictly as the residual mutually exclusive bucket (`S2.2`: *"4 conflict classes + unmonitored"*) so that all `518` rows in `jaldrishti_gw_agency_stratified_v3.csv` have a non-null categorical label without overloading `SINGLE_WELL_OR_SPARSE`.
- The companion column `agency_regime_detail` explicitly subdivides those `62` no-trend basins into **`NO_MONITORING_WELL` (`59` catchments)** vs **`SHORT_RECORD_WELLS_ONLY` (`3` catchments that contain `< 5`-year GSDA/CGWB wells in coverage counts but zero trend-eligible wells)**.

### 1.2 Exact Decision Tree (`src/jaldrishti/gw_validation_v3.py:465-518`)
Evaluated strictly from `cgwb_trend_well_count` ($c_n$), `cgwb_trend_median_m_yr` ($\beta_{\text{CGWB}}$), `gsda_trend_well_count` ($g_n$), `gsda_trend_median_m_yr` ($\beta_{\text{GSDA}}$), and `total_monitoring_well_count_v3` ($N_{\text{cov}}$):

1. If $c_n = 0$ **AND** $g_n = 0$ $\rightarrow$ **`UNMONITORED_OR_NO_TREND`** (`62` basins; monitoring-availability status).
2. Else if $c_n < 2$ **OR** $g_n < 2$ $\rightarrow$ **`SINGLE_WELL_OR_SPARSE`** (`193` basins; multi-well dual-agency comparison not available).
3. Else ($c_n \ge 2$ **AND** $g_n \ge 2$):
   - If $\beta_{\text{CGWB}} > 0$ **AND** $\beta_{\text{GSDA}} > 0$ $\rightarrow$ **`CONCORDANT_DEPLETING`** (`12` basins).
   - Else if $\beta_{\text{CGWB}} \le 0$ **AND** $\beta_{\text{GSDA}} \le 0$ $\rightarrow$ **`CONCORDANT_NON_DEPLETING`** (`164` basins).
   - Else (opposing signs across `> 0` boundary) $\rightarrow$ **`AGENCY_DEPTH_CONFLICT`** (`87` basins).

### 1.3 Verified Counts & Baseline Non-Modification Confirmation ($N = 518$)
- **Four Substantive Conflict Classes (`456` monitored trend catchments):**
  - `SINGLE_WELL_OR_SPARSE`: **`193`**
  - `CONCORDANT_NON_DEPLETING`: **`164`**
  - `AGENCY_DEPTH_CONFLICT`: **`87`**
  - `CONCORDANT_DEPLETING`: **`12`**
  - *Subtotal:* `193 + 164 + 87 + 12 = 456`
- **Separate Monitoring-Availability / No-Trend Status (`62` catchments):**
  - `UNMONITORED_OR_NO_TREND`: **`62`** (`NO_MONITORING_WELL`: `59`; `SHORT_RECORD_WELLS_ONLY`: `3`)
- **Total Partition Check:** `456 + 62 = 518 / 518` unique `HYBAS_ID` rows accounted for **exactly once** (no overlaps, no missing values).
- **Baseline MAR / SWH Preservation:** Row-wise comparison against `data/processed/jaldrishti_phase7_evidence_assessment.csv` confirms **`provisional_action_category_MAR` unchanged (`518/518 == True`)** and **`provisional_action_category_SWH` unchanged (`518/518 == True`)**.

---

## 2. Task 2 — Trend Aggregation Estimands & Case Investigation of `HYBAS_ID 4081090230`

### 2.1 Controlling Metrics & Estimand Comparability
1. **GSDA Metric Controlling `classify_agency_conflict`:** `gsda_trend_median_m_yr` (`-0.3000 m/yr` in `4081090230`) — the **spatial median of individual trend-eligible GSDA well slopes** (`gw_validation_v3.py:394, 548`).
2. **CGWB Metric Compared Against It:** `cgwb_trend_median_m_yr` (`+0.0775 m/yr` in `4081090230`) — the **spatial median of individual trend-eligible CGWB well slopes** (`gw_validation_v3.py:394, 547`), matching Phase 6/7 `gw_depth_trend_median_m_yr`.
3. **Why These Two Estimands Are Comparable:** Both compute the exact same two-stage estimand: **(a)** fit Theil-Sen slope independently within each continuous station hydrograph ($\ge 5$ Pre-Monsoon years), then **(b)** take the spatial median of those within-station slopes across the catchment. In contrast, `*_basin_series_slope_m_yr` reverses the order of operations by first taking the spatial median of raw depths across heterogeneous wells in each year, then fitting one slope to that annual cross-sectional median series.

### 2.2 Exact Diagnosis of `HYBAS_ID 4081090230`
Inspecting `gw_station_exclusion_ledger_v3.csv` and raw `2015–2024` May/June depths (`m bgl`) for `4081090230` reveals **both agencies** invert sign when moving from well-level slope medians to annual-basin-median series:

| Agency | Station / Series Level | Pre-Monsoon Metric | Value (`m/yr`) | 95% Sen CI |
|---|---|---|---:|---|
| **GSDA** (`n=3` dugwells, 10 yrs each) | Well `W165455074365301` | Individual Theil-Sen | `+0.1583` | `[-0.0333, +0.3800]` |
| GSDA | Well `W165736074391201` | Individual Theil-Sen | **`-0.3000`** | `[-0.4000, 0.0000]` |
| GSDA | Well `W170017074431201` | Individual Theil-Sen | `-0.3750` | `[-0.7400, -0.0714]` |
| **GSDA (Classifier Input)** | **Median of 3 well slopes** | `gsda_trend_median_m_yr` | **`-0.3000`** | `[-0.4000, 0.0000]` *(med well CI)* |
| **GSDA (Alternative)** | **Slope of annual `median(3 wells)`** | `gsda_basin_series_slope_m_yr` | `+0.1500` | `[0.0000, +0.4000]` |
| **CGWB** (`n=4` stations, `5–7` yrs) | 4 individual stations | Individual Theil-Sen | `+0.1750, -0.1313, +0.2625, -0.0200` | Wide (`[-1.59, +2.72]`) |
| **CGWB (Classifier Input)** | **Median of 4 well slopes** | `cgwb_trend_median_m_yr` | **`+0.0775`** | `[-1.2033, +1.5333]` *(med well CI)* |
| **CGWB (Alternative)** | **Slope of annual `median(avail wells)`** | `cgwb_basin_series_slope_m_yr` | `-0.0667` | `[-0.9000, +1.0700]` |

- **Why `gsda_basin_series_slope_m_yr` turned `+0.1500` while 2 of 3 GSDA wells strongly recover:**
  In `4081090230`, the three GSDA wells occupy non-overlapping vertical baselines (`W170017...`: shallowest `7.5 -> 4.6 m`; `W165455...`: middle `8.2 -> 11.5 m`; `W165736...`: deepest `13.0 -> 10.6–12.8 m`). Consequently, taking `median(3 wells)` per year tracks the **single middle-ranked deepening well (`W165455...`)** (`8.20, 10.30, 10.05, 10.20, 10.60, 10.10, 8.00, 10.30, 10.60, 11.50` in `2015–2024`), mathematically discarding the two stronger recovering wells at the upper and lower depth ranks.
- **Why `4081090230` is `AGENCY_DEPTH_CONFLICT`:** First, the classifier accurately compares **`cgwb_trend_median_m_yr` (`+0.0775 > 0`) vs `gsda_trend_median_m_yr` (`-0.3000 <= 0`)**—note that `cgwb_basin_series_slope_m_yr` is actually **`-0.0667`**, not positive! Second, the classifier's reliance on `*_trend_median_m_yr` (station-first slopes) is **statistically superior** to pooling raw well water levels into an annual cross-sectional median prior to trend estimation, which suffers from rank-tracking artifacts (`GSDA`) and unbalanced-year composition shifts (`CGWB`).

### 2.3 Statewide Within-Agency Aggregation Divergence & Recommendation
- **Statewide Scope:** Within-agency sign divergence (`(well_med > 0) != (basin_series_slope > 0)`) occurs in **`71 / 355` CGWB basins** (including `6` of `12` MAR Category A basins: `4081048280`, `4081072730`, `4081074800`, `4081078260`, `4081080060`, `4081090230`) and **`65 / 449` GSDA basins** (including `2` of `12` MAR Category A basins: `4081078260`, `4081090230`).
- **Recommendation:** Do **not** alter `classify_agency_conflict`'s estimand (`*_trend_median_m_yr` remains scientifically appropriate and Phase-6/7-consistent). For future Stage 3/5 `v3` metadata refinement (requiring separate review before implementation), add diagnostic flag **`within_agency_aggregation_disagreement_flag`** whenever `trend_median_m_yr` and `basin_series_slope_m_yr` disagree in sign, signaling high intra-basin well heterogeneity or unbalanced sampling years.

---

## 3. Task 3 — Statistical Compatibility of Seasonal Kendall (`p < 0.05`) vs. Sen 95% Confidence Intervals

### 3.1 Input Series, Estimands, Grouping & Implementation Details
1. **Sen Slope & 95% CI (`*_sen_ci_low_m_yr`, `*_sen_ci_high_m_yr`, `gw_validation_v3.py:32-58, 419-426`):**
   - Operates on a **single-season annual basin-median time series** (**May/June pre-monsoon ONLY**: $n \le 9$ years `2015–2023` for CGWB; $n \le 10$ years `2015–2024` for GSDA; note `well_ci_*_median_m_yr` reports the median of individual station Pre-Monsoon Sen CIs).
   - Uses `scipy.stats.theilslopes(y_arr, x_arr, alpha=0.95, method='separate')`, inverting the distribution-free Kendall confidence rank interval over $\binom{n}{2}$ pairwise annual slopes.
2. **Seasonal Kendall (`*_seasonal_kendall_tau`, `*_seasonal_kendall_p`, `gw_validation_v3.py:61-118, 428-433`):**
   - Operates on **all 4 hydrological seasons per year** computed from catchment `(season, year)` medians of all available station readings after `(station_id, dt)` duplicate-date averaging:
     - **CGWB seasons:** `Winter (Jan–Feb)`, `PreMonsoon (May–Jun)`, `Monsoon (Aug)`, `PostMonsoon (Oct–Nov)` (`<= 36` season-years).
     - **GSDA seasons:** `Winter (Jan–Feb)`, `Summer (Mar–Apr)`, `PreMonsoon (May–Jun)`, `PostMonsoon (Sep–Oct)` (`<= 40` season-years).
   - Computes tie-corrected Mann-Kendall $S_m$ and $\text{Var}(S_m)$ within each season having $\ge 3$ years (`min_total_obs = 8`), sums $S = \sum_m S_m$ and $V = \sum_m \text{Var}(S_m)$ (Hirsch, Slack & Smith, 1982), and applies continuity-corrected normal approximation $Z = (S - \text{sgn}(S))/\sqrt{V}$.

### 3.2 Exact Case Audit of the Five Requested Catchments

| `HYBAS_ID` | Agency (`SK p < 0.05` case) | Pre-Monsoon Well Med vs Basin Slope [Sen 95% CI] | 4-Season SK ($\tau$, $p$) | Per-Season $(n, S_m, \text{slope})$ Breakdown | Exact Statistical Reason for Divergence |
|---|---|---|---|---|---|
| **`4081048280`** | **CGWB** (`p=0.0123`) & **GSDA** (`p=0.0048`) | CGWB: `+0.0375` / `-0.6300` `[-0.8350, +0.8237]`<br>GSDA: `-0.1167` / `-0.1938` `[-0.5125, +0.1750]` | CGWB: `-0.3978`, `0.0123`<br>GSDA: `-0.3556`, `0.0048` | CGWB: Mon `(7,-16,-0.533)`, Post `(6,-5,-0.150)`, Pre `(7,-11,-0.630)`, Win `(9,-5,-0.079)`<br>GSDA: Post `(10,-19,-0.238)`, Pre `(10,-13,-0.194)`, Sum `(10,-15,-0.380)`, Win `(10,-17,-0.409)` | All 4 seasons recover negatively (`S < 0`); 4-season SK accumulates `4x` sample power (`29`–`40` pts), while 1-season Pre-Monsoon Sen CI (`n=7`–`10`) lacks width power. |
| **`4081056630`** | **CGWB** (`p=0.0329`) & **GSDA** (`p=0.0141`) | CGWB: `+0.1967` / `+0.0317` `[-1.5100, +2.2125]`<br>GSDA: `-0.2250` / `-0.1600` `[-0.7571, +0.3643]` | CGWB: `-0.3333`, `0.0329`<br>GSDA: `-0.3158`, `0.0141` | CGWB: Mon `(7,-5,-0.399)`, Post `(7,-13,-0.286)`, **Pre `(7,+1,+0.032)`**, Win `(9,-16,-0.367)`<br>GSDA: Post `(10,-14,-0.200)`, Pre `(10,-5,-0.160)`, Sum `(9,-18,-0.391)`, Win `(10,-17,-0.289)` | **In CGWB, Pre-Monsoon alone is slightly positive (`+0.032`)** so its Sen CI cleanly spans `0`, whereas Monsoon/Post/Winter decline strongly, making overall 4-season SK negative (`p=0.0329`). |
| **`4081070560`** | **CGWB** (`p=0.0118`) | CGWB: `+0.3698` / `+0.1900` `[-0.2633, +0.9625]` *(GSDA SK `p=0.0520`)* | CGWB: `-0.4118`, `0.0118` | CGWB: Mon `(7,-15,-0.950)`, Post `(6,-7,-0.594)`, **Pre `(7,+5,+0.190)`**, Win `(8,-18,-0.450)` | **Opposite seasonal behavior:** CGWB Pre-Monsoon deepens (`S=+5, +0.190 m/yr`), while Monsoon, Post-Monsoon, and Winter strongly recover (`S=-15, -7, -18`). |
| **`4081072730`** | **CGWB** (`p=0.0152`) | CGWB: `+0.0100` / `-0.1900` `[-0.9100, +1.1100]` *(GSDA SK `p=0.0889`)* | CGWB: `-0.3871`, `0.0152` | CGWB: Mon `(7,-9,-0.500)`, Post `(6,-8,-0.545)`, Pre `(7,-5,-0.190)`, Win `(9,-14,-0.392)` | Small Pre-Monsoon sample (`n=7`) gives wide Sen CI (`2.02 m/yr` width), whereas consistent negative slopes across all 4 quarters (`29` pts) reach `p=0.0152`. |
| **`4081074800`** | **CGWB** (`p=0.0006`) & **GSDA** (`p=0.0106`) | CGWB: `+0.0250` / `-0.0750` `[-0.2833, +0.0967]`<br>GSDA: `-0.2000` / `-0.2119` `[-0.4800, +0.0750]` | CGWB: `-0.5306`, `0.0006`<br>GSDA: `-0.3222`, `0.0106` | CGWB: Mon `(8,-20,-0.821)`, Post `(7,-11,-0.236)`, Pre `(7,-7,-0.075)`, Win `(8,-14,-0.433)`<br>GSDA: Post `(10,-5,-0.100)`, Pre `(10,-17,-0.212)`, Sum `(10,-23,-0.400)`, Win `(10,-13,-0.300)` | Pre-Monsoon recovery is modest (`-0.075` CGWB / `-0.212` GSDA) so Pre-Monsoon Sen CI spans zero, while all 4 quarters move downward monotonically (`S=-52` CGWB, `S=-58` GSDA). |

### 3.3 Statewide Context, Serial-Covariance Limitation & Compatibility Verdict
- **Statewide Prevalence:** Across all catchments with valid metrics, **`128 / 137` CGWB** basins and **`200 / 234` GSDA** basins with Seasonal Kendall $p < 0.05$ have Pre-Monsoon Sen 95% CIs crossing zero (`9 / 137` CGWB and `34 / 234` GSDA exclude zero).
- **Compatibility Verdict:** The results are **statistically compatible** because they measure two distinct hypotheses on two different series: **(1)** Pre-Monsoon annual Sen 95% CI tests **dry-season (May/June) magnitude precision** on `7–10` years, whereas **(2)** Seasonal Kendall tests **directional shift pooled across 4 annual seasons** (`28–40` season-years).
- **Important Unadjusted-SK Limitation:** `compute_seasonal_kendall` sums season variances independently ($\text{Var}(S) = \sum_m \text{Var}(S_m)$, Hirsch, Slack & Smith 1982) without the inter-season serial covariance term $2\sum_{m<l}\text{Cov}(S_m, S_l)$ (Hirsch & Slack 1984). Because consecutive groundwater quarters share positive hydrologic persistence, unadjusted SK $p$-values are **anti-conservative (optimistically small)** and must be interpreted as unadjusted screening $p$-values alongside the Pre-Monsoon Sen 95% CIs—never forced into agreement.

---

## 4. Protected Asset Verification & Unresolved Limitations

- **Protected Phase 3/4 SHA-256 Locks:** Re-verified via `verify_locked_baselines()`: `BASE-01` (`692b7dc...`), `BASE-02` (`85bece2...`), `BASE-03` (`9358555...`), `BASE-04` (`b600ca7...`) — **`4 / 4 PASS`**.
- **Unresolved Limitations Recorded Explicitly:**
  1. Unadjusted 1982 Seasonal Kendall variance omits Hirsch & Slack (1984) intra-year cross-season autocorrelation, yielding anti-conservative $p$-values relative to Pre-Monsoon CIs.
  2. Intra-basin spatial heterogeneity causes `within-agency` sign flips between station-slope medians and annual-basin-median series slopes (`71/355` CGWB, `65/449` GSDA), notably `HYBAS_ID 4081090230`.
  3. `UNMONITORED_OR_NO_TREND` (`62` basins) shares the `conflict_class` CSV column with the 4 conflict classes despite semantically being a monitoring-availability status (`agency_regime_detail` preserves the split).

---

## 5. Final Clarification Audit Classification Table

| Audit Item | Classification | Basis |
|---|---|---|
| **Task 1: 4 Conflict Classes + Separate Monitoring Status (`518/518`)** | **PASS** | Exact counts verified (`193 + 164 + 87 + 12 = 456` conflict classes; `62` unmonitored/no-trend); zero MAR/SWH baseline modifications. *(Terminology refinement: document `UNMONITORED_OR_NO_TREND` clearly as monitoring status.)* |
| **Task 2: `4081090230` Estimand Comparison & Conflict Logic** | **PASS** *(with future metadata flag recommendation)* | Classifier cleanly compares well-slope medians (`+0.0775` vs `-0.3000`), avoiding basin-median rank-tracking artifact (`+0.1500`); optional future `within_agency_aggregation_disagreement_flag` recommended for heterogeneous basins. |
| **Task 3: Sen 95% CI vs. Seasonal Kendall Compatibility** | **CONDITIONAL** | Mathematically compatible (different input series/seasons & finite-sample power); marked `CONDITIONAL` strictly as a documented statistical caveat because unadjusted 1982 SK variance omits 1984 inter-season serial covariance. |
| **Baseline & Phase 7 Preservation + Stage 3 Isolation** | **PASS** | All `4/4` locked baseline SHA-256 hashes unchanged; zero Stage 3 modules or MCDA changes created. |

---

**STOPPED AT APPROVAL GATE 2.** Awaiting explicit Approval Gate 2 sign-off from Mitali and ChatGPT before closing Stage 2 or starting Stage 3.
