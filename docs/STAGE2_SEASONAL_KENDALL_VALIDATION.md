# JalDrishti-AI — Stage 2 Final Seasonal Kendall Statistical Validation

**Document ID:** `JD-DOC-STAGE2-SK-VALIDATION`  
**Audit Scope:** Formulation audit, standalone Hirsch & Slack (1984) covariance-adjusted validation, synthetic calibration, and CGWB/GSDA sensitivity analysis  
**Isolation Guarantee:** Original Stage 2 outputs (`jaldrishti_gw_agency_stratified_v3.csv`, `gw_station_exclusion_ledger_v3.csv`), `src/jaldrishti/gw_validation_v3.py`, Phase 3/4 baselines, MCDA weights, and MAR/SWH categories remain **100% unmodified**.

---

## 1. Exact Changed-File List (Additive Experimental Audit Artifacts Only)

| File | Purpose | Checksum / Dimensions |
|---|---|---|
| `src/jaldrishti/seasonal_kendall_cov_audit.py` | Standalone Hirsch & Slack (1984) covariance-adjusted Seasonal Kendall & synthetic validation module | New standalone module (`gw_validation_v3.py` untouched) |
| `data/processed/v3/experimental_sk_covariance_sensitivity_v3.csv` | Side-by-side 1982 vs. 1984 SK sensitivity results across `355` CGWB + `449` GSDA catchments | `804 rows x 17 cols` (`225,213` bytes; SHA-256 `1f612024c53ec7b24116818825de0b49e021306876c1268b24581069b2c9a295`) |
| `tests/test_stage2_sk_covariance_audit.py` | Synthetic dependence, exact diagonal parity, and baseline-preservation tests (`3` tests) | New test module |
| `docs/STAGE2_SEASONAL_KENDALL_VALIDATION.md` | This validation report | Audit deliverable |

---

## 2. Task 1 — Statistical Formulation Audit of `compute_seasonal_kendall()`

Inspected `src/jaldrishti/gw_validation_v3.py` (`_mann_kendall_season_stats` lines 61–77, `compute_seasonal_kendall` lines 80–118, and basin aggregation lines 428–433):

1. **Seasonal Grouping & Input Series:**
   - Observations are averaged per `(station_id, dt)`, then aggregated per catchment into seasonal-year medians `(season, year)`:
     - **CGWB (`2015–2023`, $\le 9$ yrs):** `Winter` (months 1–2), `PreMonsoon` (5–6), `Monsoon` (8), `PostMonsoon` (10–11).
     - **GSDA (`2015–2024`, $\le 10$ yrs):** `Winter` (1–2), `Summer` (3–4), `PreMonsoon` (5–6), `PostMonsoon` (9–10).
2. **Exact Seasonal Kendall Statistic ($\tau_{\text{SK}}, S$):**
   Within each season $g \in \{1, \dots, m\}$ containing $n_g \ge 3$ years (`min_total_obs = 8`), chronological year pairs yield Mann-Kendall score:
   $$S_g = \sum_{1 \le i < j \le n_g} \text{sgn}(x_{jg} - x_{ig}), \qquad P_g = \binom{n_g}{2}$$
   Summed across valid seasons:
   $$S = \sum_{g=1}^{m} S_g, \qquad \tau_{\text{SK}} = \frac{S}{\sum_{g=1}^{m} P_g}$$
3. **Variance Calculation & Treatment of Ties (Hirsch, Slack & Smith, 1982):**
   Within-season tie-group sizes $\{t_{gp}\}$ (equal rounded/float depth values within season $g$) adjust within-season variance:
   $$\text{Var}_{1982}(S_g) = \frac{1}{18}\left[n_g(n_g - 1)(2n_g + 5) - \sum_{p} t_{gp}(t_{gp} - 1)(2t_{gp} + 5)\right]$$
   $$\text{Var}_{1982}(S) = \sum_{g=1}^{m} \text{Var}_{1982}(S_g)$$
   Two-sided normal $p$-value uses continuity correction:
   $$Z = \begin{cases} \dfrac{S - 1}{\sqrt{\text{Var}_{1982}(S)}} & S > 0 \\[8pt] \dfrac{S + 1}{\sqrt{\text{Var}_{1982}(S)}} & S < 0 \\[8pt] 0 & S = 0 \end{cases}, \qquad p = 2\bigl(1 - \Phi(|Z|)\bigr)$$
4. **Missing-Season Handling:** Any season with $n_g < 3$ years is skipped without breaking the remaining seasons; missing years inside retained seasons are simply omitted from pairwise sums.
5. **Independence Assumption & Hydrological Validity:**
   - **Critical Violation:** Summing $\sum_g \text{Var}(S_g)$ assumes **zero serial / intra-year cross-season correlation** between quarters within the same year (Hirsch, Slack & Smith, 1982).
   - **Groundwater Reality:** Shallow weathered Deccan basalt dugwells (`GSDA`) and observation wells (`CGWB`) exhibit **strong hydrological memory across consecutive seasons** within the same water year (a strong monsoon recharge peak in Sep–Nov carries directly into shallower Jan, Mar, and May levels). Therefore, intra-year cross-season covariances $\text{Cov}(S_g, S_h) > 0$ are systematically positive, meaning the unadjusted 1982 variance underestimates true sampling variance and yields **anti-conservative (artificially small) $p$-values**.

---

## 3. Task 2 — Experimental Hirsch & Slack (1984) Covariance-Adjusted Sensitivity Analysis

Implemented in `src/jaldrishti/seasonal_kendall_cov_audit.py::compute_seasonal_kendall_hirsch_slack_1984()` per **Hirsch & Slack (1984, *Water Resources Research*, 20(6), 727–732)** and **Dietz & Killeen (1981)** without altering original Stage 2 modules or CSVs:

$$\text{Var}_{1984}(S) = \sum_{g=1}^{m} \text{Var}_{1982}(S_g) + 2 \sum_{1 \le g < h \le m} \widehat{\text{Cov}}(S_g, S_h)$$

$$\widehat{\text{Cov}}(S_g, S_h) = \frac{K_{gh} + 4 \sum_{i=1}^{N} R_{ig} R_{ih} - N(n_g + 1)(n_h + 1)}{3}$$

where $K_{gh} = \sum_{i < j} \text{sgn}\big((x_{jg} - x_{ig})(x_{jh} - x_{ih})\big)$ summed over mutually observed year pairs $(i,j)$, and $R_{ig}$ equals the within-season average rank for observed year $i$ and missing mid-rank $(n_g + 1)/2$ for unobserved cells (preserving mean rank $\frac{n_g+1}{2}$ across the full union span $N$).

### 3.1 Synthetic Benchmark Validation (`seed = 42`, $n_{\text{mc}} = 500$, 10 Years $\times$ 4 Quarters)

| Synthetic Benchmark Scenario | Unadjusted 1982 Reject Rate ($p<0.05$) | HS 1984 Cov-Adjusted Reject Rate ($p<0.05$) | Median VIF ($\text{Var}_{84}/\text{Var}_{82}$) | Median $\tau_{\text{SK}}$ | Interpretation |
|---|---:|---:|---:|---:|---|
| **Independent Null** ($\text{AR(1) } \rho=0.0$, slope $=0$) | `0.040` (`4.0%`) | `0.022` (`2.2%`) | `0.968` | `0.000` | Under true independence, 1984 VIF centers near `1.0` with no power loss penalty |
| **Strongly Dependent Null** ($\text{AR(1) } \rho=0.75$, slope $=0$) | **`0.416` (`41.6%`)** | **`0.148` (`14.8%`)** | `2.537` | `0.000` | 1982 test suffers `>8x` false-positive inflation under strong carryover; HS 1984 removes most excess Type I error *(finite-$N=10$ normal residual remains above `0.05`)* |
| **Dependent Positive Trend** ($\text{AR(1) } \rho=0.70$, slope $=+0.4\text{/yr}$) | `0.994` (`99.4%`) | **`0.944` (`94.4%`)** | `3.283` | `+0.644` | Genuine trends retain `94.4%` power after covariance adjustment |

### 3.2 Real-Data Agency Sensitivity Summary (Maharashtra Basins)

All `355` CGWB and `449` GSDA catchments reproduced `recomputed_p_unadjusted` against Stage 2 CSVs to machine epsilon (`max diff = 1.11e-16`), and **zero** catchments exhibited non-positive adjusted variance ($\text{Var}_{1984} > 0$ on `804 / 804` series):

| Agency Dataset | Valid Basins ($N$) | Median VIF ($\text{Var}_{84}/\text{Var}_{82}$) [IQR] | Significant 1982 ($p<0.05$) | Significant HS 1984 ($p<0.05$) | Lost Significance (`sig -> non-sig`) | Gained Significance (`non-sig -> sig`) | Net Shift |
|---|---:|---:|---:|---:|---:|---:|---:|
| **CGWB (`2015–2023`)** | **355** | **`1.481`** `[0.827]` | `137` (`38.59%`) | **`92`** (`25.92%`) | **`47`** | `2` | `-45` (`-12.68 pp`) |
| **GSDA (`2015–2024`)** | **449** | **`1.994`** `[1.036]` | `234` (`52.12%`) | **`112`** (`24.94%`) | **`124`** | `2` | `-122` (`-27.17 pp`) |

*Physical insight:* Shallow unconfined GSDA dugwells (`median depth 11.22 m`) exhibit almost **2× variance inflation** (`median VIF = 1.994`), causing more than half of previously flagged Stage 2 GSDA Seasonal Kendall $p<0.05$ basins (`124 / 234`) to become statistically non-significant once seasonal carryover is accounted for. Meanwhile, `2` basins per agency gained significance where negative cross-season oscillation (wet monsoon rebound vs dry-season drawdown) yielded negative $\text{Cov}(S_g, S_h)$.

### 3.3 Comparison on All 12 MAR Category A Catchments (Focus on the 5 Clarified `p < 0.05` Basins)

| `HYBAS_ID` | CGWB $\tau_{\text{SK}}$ | CGWB $p_{1982}$ $\rightarrow$ $p_{1984}$ (VIF) | CGWB Status Shift | GSDA $\tau_{\text{SK}}$ | GSDA $p_{1982}$ $\rightarrow$ $p_{1984}$ (VIF) | GSDA Status Shift |
|---:|---:|---|---|---:|---|---|
| **`4081048280`** | `-0.3978` | `0.0123 -> 0.0528` (`1.670`) | **`LOST_SIGNIFICANCE`** | `-0.3556` | `0.0048 -> 0.1101` (`3.109`) | **`LOST_SIGNIFICANCE`** |
| **`4081056630`** | `-0.3333` | `0.0329 -> 0.1296` (`1.981`) | **`LOST_SIGNIFICANCE`** | `-0.3158` | `0.0141 -> 0.0841` (`2.020`) | **`LOST_SIGNIFICANCE`** |
| **`4081070560`** | `-0.4118` | `0.0118 -> 0.0418` (`1.530`) | `RETAINED_SIGNIFICANT` | `-0.2515` | `0.0520 -> 0.1365` (`1.704`) | `RETAINED_NON_SIGNIFICANT` |
| **`4081072730`** | `-0.3871` | `0.0152 -> 0.1173` (`2.401`) | **`LOST_SIGNIFICANCE`** | `-0.2167` | `0.0889 -> 0.2786` (`2.466`) | `RETAINED_NON_SIGNIFICANT` |
| **`4081074800`** | `-0.5306` | `0.0006 -> 0.0293` (`2.495`) | `RETAINED_SIGNIFICANT` | `-0.3222` | `0.0106 -> 0.1121` (`2.585`) | **`LOST_SIGNIFICANCE`** |
| `4081044860` | `-0.1720` | `0.2983 -> 0.1098` (`0.423`) | `RETAINED_NON_SIGNIFICANT` | `+0.0722` | `0.5904 -> 0.6542` (`1.444`) | `RETAINED_NON_SIGNIFICANT` |
| `4081066800` | `-0.2525` | `0.1096 -> 0.2177` (`1.684`) | `RETAINED_NON_SIGNIFICANT` | `-0.1696` | `0.1951 -> 0.3335` (`1.795`) | `RETAINED_NON_SIGNIFICANT` |
| `4081069540` | `+0.2537` | `0.1664 -> 0.1535` (`0.940`) | `RETAINED_NON_SIGNIFICANT` | `-0.3222` | `0.0108 -> 0.0838` (`2.173`) | **`LOST_SIGNIFICANCE`** |
| `4081076330` | `-0.3585` | `0.0866 -> 0.1121` (`1.163`) | `RETAINED_NON_SIGNIFICANT` | `-0.1944` | `0.1257 -> 0.2414` (`1.709`) | `RETAINED_NON_SIGNIFICANT` |
| `4081078260` | `-0.2706` | `0.1033 -> 0.2601` (`2.093`) | `RETAINED_NON_SIGNIFICANT` | `-0.1500` | `0.2312 -> 0.3150` (`1.420`) | `RETAINED_NON_SIGNIFICANT` |
| `4081080060` | `-0.1313` | `0.4216 -> 0.3950` (`0.892`) | `RETAINED_NON_SIGNIFICANT` | `-0.1889` | `0.1363 -> 0.2973` (`2.044`) | `RETAINED_NON_SIGNIFICANT` |
| `4081090230` | `-0.0753` | `0.6781 -> 0.5067` (`0.391`) | `RETAINED_NON_SIGNIFICANT` | `+0.0111` | `0.9642 -> 0.9731` (`1.776`) | `RETAINED_NON_SIGNIFICANT` |

---

## 4. Task 3 — Statistical Qualification & Metric Distinction Matrix

### 4.1 Interpretive Qualification of Existing Stage 2 Seasonal Kendall $p$-Values
- **Verdict:** Existing Stage 2 `*_seasonal_kendall_p` values are **NOT suitable for primary confirmatory inferential hypothesis testing** (`H0: zero trend`) on raw $p < 0.05$ claims; they are valid **strictly as unadjusted exploratory seasonal-direction diagnostics requiring explicit serial-dependence qualification**, because omitting Hirsch & Slack (1984) seasonal covariance turns `124` GSDA basins and `47` CGWB basins falsely significant at $\alpha = 0.05$.

### 4.2 Conceptual Distinction Across Project Evidence Layers

| Metric / Construct | What It Actually Measures | Statistical / Decision Role |
|---|---|---|
| **Pre-Monsoon Theil-Sen Slope & 95% CI** | Inter-annual dry-season (`May/June`) water-table trend magnitude ($\text{m/yr}$) and non-parametric precision over `7–10` years | **Primary dry-season trend estimand** (`trend_median_m_yr`) controlling conflict checks (`CONCORDANT` vs `AGENCY_DEPTH_CONFLICT`) |
| **4-Season Seasonal Kendall ($\tau_{\text{SK}}, p_{1982}, p_{1984}$)** | Pooled ordinal monotonic direction across all 4 hydrological quarters (`Winter, Pre/Summer, Monsoon, Post`) | **Exploratory multi-season corroboration**; $p_{1984}$ (Hirsch–Slack 1984) should be preferred over $p_{1982}$ for significance claims |
| **Agency-Stratified Groundwater Evidence (`CGWB` vs `GSDA`)** | Separate piezometric/mixed (`2015–23`) vs shallow unconfined dugwell (`2015–24`) responses | Preserves depth/aquifer compartment separation; prevents masking opposing vertical hydraulic behavior |
| **Evidence Confidence** *(Stage 3 decoupled)* | Station density, monitoring spatial spread, agency agreement, and village coverage (`%`) | Measures **empirical observational support**, never confounded with slope size or ranking stability |
| **Ranking Robustness** *(Stage 3 Dirichlet CIs)* | Sensitivity of MCDA priority rank (`[rank_ci_5, rank_ci_95]`, `P_top20`) to policy weight uncertainty | Measures **MCDA weighting sensitivity** completely independently of hydrological trend uncertainty |

---

## 5. Task 4 & 5 — Preservation Verification, Limitations & Recommendations

### 5.1 Test Results & Baseline SHA-256 Verification
- **Full Automated Suite (`python -m pytest tests/ -v`):** **`68 passed in 13.77s`** (`0` failed, `0` skipped) across all `11` test modules (including `3` new tests in `tests/test_stage2_sk_covariance_audit.py`).
- **Protected Phase 3/4 Baseline SHA-256 Verification (`verify_locked_baselines()`):**
  - `BASE-01` (`jaldrishti_mcda_scenario_rankings.csv`): `692b7dc9b7d56e5a964a452348c3086906f0e1d1630e26a6761306a2f875e982` — **PASS**
  - `BASE-02` (`jaldrishti_consensus_priority_audit.csv`): `85bece275a30aca3fd7aca0d81ef226179e6bb702f96a95b81e3f76669696ccb` — **PASS**
  - `BASE-03` (`jaldrishti_watersheds_with_village_indicators_v2.csv`): `93585556df7f91825e1efe4664d224e3fc2a4c437317e815efa8c6f9b01a4843` — **PASS**
  - `BASE-04` (`jaldrishti_scored_watersheds.shp`): `b600ca7cf8decf872b11cdcc2bb947c6ea9c7748bd2451d90c4b268f0339e372` — **PASS**
- **Stage 2 CSV Immutability Verified Byte-for-Byte:**
  - `data/processed/v3/jaldrishti_gw_agency_stratified_v3.csv`: `a8d32f48d198c9624e87f9a0863c532f9e09b40a631364223d3c5a2c6d75ee24` (**UNCHANGED**)
  - `data/processed/v3/gw_station_exclusion_ledger_v3.csv`: `d6e5a9a4f9472d5eaa4be82f85d9d44c4d7b21472ab2cf1b6b18fdc49e67739a` (**UNCHANGED**)

### 5.2 Unresolved Limitations & Recommendations
1. **Small-$N$ Asymptotic Normal Approximation:** Even with Hirsch & Slack (1984) covariance adjustment, 10-year seasonal records (`N = 10`) show residual finite-sample Type I elevation (`14.8%` vs nominal `5%` at $\text{AR(1) } \rho = 0.75$); permutation/block-bootstrap calibration would be needed if strict $p < 0.05$ thresholding were ever required operationally.
2. **Recommended Governance Decision for Stage 5 / Next Review (Not Silently Applied):** Retain Stage 2 CSVs untouched now, explicitly label `*_seasonal_kendall_p` as `Unadjusted Exploratory (1982)`, and consider approving `p_cov_adjusted_hs1984` (`experimental_sk_covariance_sensitivity_v3.csv`) as the companion Stage 5 dashboard column (`HS 1984 Cov-Adjusted p`) rather than displaying unadjusted `p` alone.

---

**STOPPED AT APPROVAL GATE 2.** Awaiting explicit Approval Gate 2 sign-off from Mitali and ChatGPT before closing Stage 2 or beginning Stage 3.
