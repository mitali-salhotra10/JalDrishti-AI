# JalDrishti-AI — Stage 2 Validation Report (`v3` Agency-Stratified Groundwater Recovery & Conflict Ledger)

**Document ID:** `JD-DOC-STAGE2-VALIDATION`  
**Specification Reference:** `10_JalDrishti_Phase2_Final_Approved_Scope_and_Implementation_Specification.md` (`S2.1`–`S2.2`)  
**Status:** Complete — **Stopped at Approval Gate 2** (Stages 3–5 NOT started)  
**Isolation Policy:** All outputs written exclusively under `data/processed/v3/`; zero modifications to any Phase 3/4/6/7/8 files, MCDA rankings, or MAR/SWH screening categories.

---

## 1. Stage 2 Deliverables & Changed-File List

| Artifact / File | Role | Dimensions / Checksum |
|---|---|---|
| `src/jaldrishti/gw_validation_v3.py` | Agency-stratified CGWB + GSDA Theil-Sen, 95% CI, Seasonal Kendall, and 4-class conflict engine | New module (`S2.1` + `S2.2`) |
| `scripts/run_gw_validation_v3.py` | CLI runner writing isolated `v3` CSV outputs | New runner script |
| `data/processed/v3/jaldrishti_gw_agency_stratified_v3.csv` | Basin-level dual-agency groundwater ledger (`518` basins, zero cross-agency averaging) | `518 rows x 53 cols` (`420,170` bytes; SHA-256 `a8d32f48d198c9624e87f9a0863c532f9e09b40a631364223d3c5a2c6d75ee24`) |
| `data/processed/v3/gw_station_exclusion_ledger_v3.csv` | Complete station-level audit ledger (`4,571` GSDA + `1,936` CGWB) | `6,507 rows x 25 cols` (`2,126,838` bytes; SHA-256 `d6e5a9a4f9472d5eaa4be82f85d9d44c4d7b21472ab2cf1b6b18fdc49e67739a`) |
| `tests/test_stage2_gw_v3.py` | Automated Stage 2 regression tests (`4` test functions) | New test suite |
| `docs/STAGE2_VALIDATION_REPORT.md` | Stage 2 scientific validation report & Approval Gate 2 package | This document |

---

## 2. GSDA Exclusion Waterfall (`4,571` $\rightarrow$ `4,090` $\rightarrow$ `3,761`; `329` Short-Record Retained in Coverage)

Exact accounting verified against `data/processed/v3/gw_station_exclusion_ledger_v3.csv` (`summarize_gsda_waterfall()`):

| Waterfall Step | Filter Criterion | Excluded | Remaining | Notes |
|---|---|---:|---:|---|
| **0. Raw GSDA Archive** | Unique `Well ID` in `ground_water_level_manual_quarterly_maharashtra_1970_2025.csv` | — | **4,571** | 100% Dug Well, Unconfined (`636,605` rows) |
| **1. Temporal Window** | At least 1 observation inside `2015-01-01` to `2024-12-31` | **413** | **4,158** | `EXCLUDED_TEMPORAL_WINDOW` |
| **2. Valid Water Level** | Numeric `Water Level, m bgl >= 0` | **68** | **4,090** | `EXCLUDED_INVALID_WATER_LEVEL` |
| **3. Spatial Polygon Join** | Point `within` 518 Level 8 polygons (`EPSG:32643`) | **0** | **4,090** | Exact match to Phase 7 `gsda_monitoring_well_count` sum (`4,090`) |
| **4a. 0 Pre-Monsoon Years** | `0` May/June years in `2015–2024` | **89** | 4,001 | Retained in `gsda_monitoring_well_count` |
| **4b. 1 Pre-Monsoon Year** | `1` May/June year in `2015–2024` | **90** | 3,911 | Retained in coverage; excluded from slope |
| **4c. 2 Pre-Monsoon Years** | `2` May/June years in `2015–2024` | **60** | 3,851 | Retained in coverage; excluded from slope |
| **4d. 3 Pre-Monsoon Years** | `3` May/June years in `2015–2024` | **55** | 3,796 | Retained in coverage; excluded from slope |
| **4e. 4 Pre-Monsoon Years** | `4` May/June years in `2015–2024` | **35** | **3,761** | Retained in coverage; excluded from slope |
| **Final Trend-Eligible GSDA** | `>= 5` distinct May/June years (`2015–2024`) | **329** *(short-record total)* | **3,761** | Exact identity: `4,090 - 329 = 3,761` (`89+90+60+55+35=329`) |

- **Duplicate-Date Handling:** Duplicate `(Well ID, dt)` observations (`148` rows = `74` station-date pairs) are averaged prior to annual pre/post-monsoon and Seasonal Kendall aggregation.
- **Basin Coverage Gain:** Combining GSDA (`3,761` trend wells across **`449`** basins) and CGWB (`1,488` trend wells out of `1,936` in-basin stations across **`355`** basins) expands valid pre-monsoon trend coverage to **`456 / 518` catchments (`88.03%`)**, exceeding the `>= 450` target without blindly pooling agency slopes.

---

## 3. Agency-Stratified Results, Confidence Intervals & Seasonal Kendall Summary

Both agencies are stored in strictly separated columns (`cgwb_*` vs `gsda_*`) with `trend_aggregation_policy = AGENCY_STRATIFIED_NO_BLIND_AVERAGING`:

| Metric | CGWB (`2015–2023`, `Observation_Well`, `Unknown` aquifer) | GSDA (`2015–2024`, `Dug Well`, `Unconfined`) |
|---|---:|---:|
| **In-Basin Monitoring Coverage (`total = 6,026`)** | **1,936** stations (`0` outside) | **4,090** stations (`3,761` trend + `329` short-record) |
| **Basins With `>= 1` Trend Well (`>= 5` yrs)** | **355 / 518** (`68.53%`) | **449 / 518** (`86.68%`) |
| **Basin Median Pre-Monsoon Depth (`m bgl`)** | `8.04 m` | `7.98 m` *(median well depth `11.22 m`)* |
| **Basin Median Post-Monsoon Depth (`m bgl`)** | `3.93 m` (`Oct/Nov`) | `3.12 m` (`Sep/Oct`) |
| **Basin-Series Sen 95% CI Median Width (`m/yr`)** | `1.5500 m/yr` | `0.5167 m/yr` |
| **Seasonal Kendall Significant Basins (`p < 0.05`)** | `137 / 355` (`38.59%`) | `234 / 449` (`52.12%`) |

### 3.1 CGWB vs. GSDA Concordance Sensitivity (`N = 348` Dual-Agency Catchments)

| Sensitivity Variant | Matched Basins (`N`) | Spearman $\rho$ | $p$-value | Diagnostic Takeaway |
|---|---:|---:|---:|---|
| **Baseline:** CGWB (`2015–23` May/Jun) vs GSDA (`2015–24` May/Jun) | 348 | **0.1492** | `5.28e-03` | Weak agreement driven by terminal year (`2024` vs `2023`), Jun onset, and depth |
| **Matched Window:** CGWB (`2015–23` May/Jun) vs GSDA (`2015–23` May/Jun) | 348 | **0.1739** | `1.12e-03` | Aligning `2015–2023` raises concordance (`+0.0247`) |
| **May-Only Matched:** CGWB (`2015–23` May) vs GSDA (`2015–23` May) | 348 | **0.1995** | `1.79e-04` | Removing `5,636` GSDA June onset readings improves correlation further |
| **May-Only Full GSDA:** CGWB (`2015–23` May) vs GSDA (`2015–24` May) | 348 | **0.1231** | `2.16e-02` | GSDA `2024` wet recovery diverges from CGWB `2023` terminal year |

---

## 4. 4-Class Conflict Classification (`518 / 518` Basins Classified; Zero MAR Auto-Downgrades)

### 4.1 Statewide Classification Breakdown ($N = 518$)
- **`SINGLE_WELL_OR_SPARSE`:** **193 basins (`37.26%`)** — `< 2` trend wells in CGWB or GSDA (`SINGLE_WELL_DUAL_AGENCY`: `85`, `GSDA_ONLY_NON_DEPLETING`: `64`, `GSDA_SINGLE_WELL_ONLY`: `25`, `GSDA_ONLY_DEPLETING`: `12`, `CGWB_SINGLE_WELL_ONLY`: `4`, `CGWB_ONLY_DEPLETING`: `2`, `CGWB_ONLY_NON_DEPLETING`: `1`)
- **`CONCORDANT_NON_DEPLETING`:** **164 basins (`31.66%`)** — both agencies `>= 2` trend wells and $\beta \le 0$
- **`AGENCY_DEPTH_CONFLICT`:** **87 basins (`16.80%`)** — both agencies `>= 2` trend wells with opposing trend signs
- **`UNMONITORED_OR_NO_TREND`:** **62 basins (`11.97%`)** — `0` trend-eligible wells in both agencies (`NO_MONITORING_WELL`: `59`, `SHORT_RECORD_WELLS_ONLY`: `3`)
- **`CONCORDANT_DEPLETING`:** **12 basins (`2.32%`)** — both agencies `>= 2` trend wells and $\beta > 0$

### 4.2 Case-Level Audit of All 12 MAR Category A Basins (Zero Auto-Downgrade Applied)

All `12` Phase 7 MAR Category A catchments remain `Category A: Potential New Infrastructure Assessment (MAR)` (`phase7_mar_preserved_unmodified = True`), with the `8` conflicting basins explicitly flagged via `mar_conflict_flag = True`:

| `HYBAS_ID` | CGWB ($n$, $\beta$, 95% CI, SK $p$) | GSDA ($n$, Well $\beta$, Basin CI, SK $p$) | GSDA Depth (m) | Conflict Classification | `mar_conflict_flag` |
|---:|---|---|---:|---|---:|
| `4081044860` | $n=8$, `+0.2600` (`[-0.0800, 0.8737]`, $p=0.2983$) | $n=16$, `+0.0938` (`[-0.1167, 0.2500]`, $p=0.5904$) | `9.70` | `CONCORDANT_DEPLETING` | `False` |
| `4081078260` | $n=2$, `+0.1108` (`[-0.4900, 0.6500]`, $p=0.1033$) | $n=7$, `+0.0643` (`[-0.0333, 0.1000]`, $p=0.2312$) | `12.30` | `CONCORDANT_DEPLETING` | `False` |
| `4081048280` | $n=4$, `+0.0375` (`[-0.8350, 0.8237]`, $p=0.0123$) | $n=20$, `-0.1167` (`[-0.5125, 0.1750]`, $p=0.0048$) | `10.10` | `AGENCY_DEPTH_CONFLICT` | **`True`** |
| `4081056630` | $n=4$, `+0.1967` (`[-1.5100, 2.2125]`, $p=0.0329$) | $n=19$, `-0.2250` (`[-0.7571, 0.3643]`, $p=0.0141$) | `14.90` | `AGENCY_DEPTH_CONFLICT` | **`True`** |
| `4081066800` | $n=6$, `+0.0265` (`[-0.4900, 0.8775]`, $p=0.1096$) | $n=16$, `0.0000` (`[-0.4583, 0.3500]`, $p=0.1951$) | `12.55` | `AGENCY_DEPTH_CONFLICT` | **`True`** |
| `4081070560` | $n=2$, `+0.3698` (`[-0.2633, 0.9625]`, $p=0.0118$) | $n=2$, `-0.1875` (`[-0.4183, 0.2550]`, $p=0.0520$) | `17.50` | `AGENCY_DEPTH_CONFLICT` | **`True`** |
| `4081072730` | $n=5$, `+0.0100` (`[-0.9100, 1.1100]`, $p=0.0152$) | $n=20$, `0.0000` (`[-0.3000, 0.1250]`, $p=0.0889$) | `15.40` | `AGENCY_DEPTH_CONFLICT` | **`True`** |
| `4081074800` | $n=5$, `+0.0250` (`[-0.2833, 0.0967]`, $p=0.0006$) | $n=13$, `-0.2000` (`[-0.4800, 0.0750]`, $p=0.0106$) | `10.90` | `AGENCY_DEPTH_CONFLICT` | **`True`** |
| `4081080060` | $n=3$, `+0.0575` (`[-0.6283, 0.8500]`, $p=0.4216$) | $n=7$, `-0.0833` (`[-0.2000, 0.0222]`, $p=0.1363$) | `12.20` | `AGENCY_DEPTH_CONFLICT` | **`True`** |
| `4081090230` | $n=4$, `+0.0775` (`[-0.9000, 1.0700]`, $p=0.6781$) | $n=3$, `-0.3000` (`[0.0000, 0.4000]`*, $p=0.9642$) | `13.00` | `AGENCY_DEPTH_CONFLICT` | **`True`** |
| `4081069540` | $n=1$, `+0.3986` (`[-0.3633, 4.0900]`, $p=0.1664$) | $n=6$, `-0.1048` (`[-0.4800, 0.1600]`, $p=0.0108$) | `10.05` | `SINGLE_WELL_OR_SPARSE` | `False` |
| `4081076330` | $n=1$, `+0.8050` (`[-1.9633, 2.5800]`, $p=0.0866$) | $n=1$, `-0.1000` (`[-0.3500, 0.0750]`, $p=0.1257$) | `9.00` | `SINGLE_WELL_OR_SPARSE` | `False` |

*\*Note on `4081090230`: `gsda_trend_median_m_yr` (median of the 3 well slopes) is `-0.3000 m/yr` (median well 95% CI `[-0.4000, 0.0000]`), whereas `gsda_basin_series_slope_m_yr` (slope of the basin annual-median depth series) is `+0.1500 m/yr` (`[0.0000, 0.4000]`) because the 3 GSDA wells span unbalanced subsets of years. Both metrics are stored separately in the `v3` ledger.*

---

## 5. Known Scientific Limitations (Stage 2)
1. **Unbalanced Short-Panel CIs:** Over 9–10 year series (`2015–2023` or `2015–2024`), individual-station and basin-series Theil-Sen 95% CIs frequently straddle zero despite strong seasonal signals (reflecting high inter-annual monsoon amplitude across basalt dugwells).
2. **CGWB Terminal-Year & Missing Metadata Gap:** Harmonized CGWB records terminate in `2023` (lacking `2024`) and tag `aquifer_type = Unknown` without bore/dugwell casing depths, preventing pure borehole-vs-dugwell stratification within CGWB itself until raw metadata is enriched.
3. **Zero Re-Classification Policy:** Per Phase 2 governance, the `8` conflicting MAR Category A basins remain `Category A` until a separate stakeholder decision authorizes threshold or downgrading rules.

---

## 6. Automated Test Results & Protected Baseline Verification

### 6.1 Full `pytest` Run (`python -m pytest tests/ -v`)
- **Result:** **65 passed in 26.10s** (`0` failed, `0` skipped) across all `10` test modules (including all `4` new tests in `tests/test_stage2_gw_v3.py`).

### 6.2 Protected Phase 3/4 Baseline SHA-256 Verification (`verify_locked_baselines()`)
| Asset ID | Protected Baseline Path | Verified SHA-256 Digest | Status |
|---|---|---|---|
| `BASE-01` | `data/processed/jaldrishti_mcda_scenario_rankings.csv` | `692b7dc9b7d56e5a964a452348c3086906f0e1d1630e26a6761306a2f875e982` | **PASS** |
| `BASE-02` | `data/processed/jaldrishti_consensus_priority_audit.csv` | `85bece275a30aca3fd7aca0d81ef226179e6bb702f96a95b81e3f76669696ccb` | **PASS** |
| `BASE-03` | `data/processed/jaldrishti_watersheds_with_village_indicators_v2.csv` | `93585556df7f91825e1efe4664d224e3fc2a4c437317e815efa8c6f9b01a4843` | **PASS** |
| `BASE-04` | `data/processed/jaldrishti_scored_watersheds.shp` | `b600ca7cf8decf872b11cdcc2bb947c6ea9c7748bd2451d90c4b268f0339e372` | **PASS** |

---

**STOPPED AT APPROVAL GATE 2.** Stage 3 (`CRITIC`, VIF ablation, Dirichlet rank uncertainty) has NOT started and awaits explicit review and sign-off from Mitali and ChatGPT.
