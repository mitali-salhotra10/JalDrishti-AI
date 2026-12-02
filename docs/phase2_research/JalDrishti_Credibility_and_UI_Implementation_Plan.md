# JalDrishti-AI: Foolproof Implementation Plan — Prediction Credibility, Rank Proofs & UI Redesign

This plan is built directly from auditing `app.py`, `src/jaldrishti/mcda_sensitivity_engine.py`, `src/jaldrishti/consensus_audit_engine.py`, `scripts/triangulate_groundwater_and_infrastructure.py`, `data/processed/`, and `tests/`.

> [!IMPORTANT]
> **Baseline Immutability Constraint:** `tests/test_dashboard_integration.py` and `tests/test_phase8_scientific_audit.py` enforce SHA-256 bit-for-bit immutability on the 4 Phase 3/4 baseline files (`jaldrishti_mcda_scenario_rankings.csv`, `jaldrishti_consensus_priority_audit.csv`, `jaldrishti_watersheds_with_village_indicators_v2.csv`, `jaldrishti_scored_watersheds.shp`). All new proof/decomposition data **must** be generated into a new derived artifact (e.g., `data/processed/jaldrishti_catchment_proof_ledger.csv`) rather than overwriting those 4 locked baseline files.

---

## 1. Root-Cause Diagnosis: What Is Broken Right Now

### A. Credibility, Proof & "Hallucination" Bugs Found in Code
1. **Broken 0–100 vs 0–1 Chart Clipping (`app.py:1911-1917`):**
   `score_S1_Equal_Pillars` through `score_S7_Winsorized_AHP` are scored on a **0–100** scale (e.g., S1 ranges `25.96–56.14`, S4 ranges `23.37–68.04`), yet `app.py` hardcodes `yaxis_range=[0, 1]` and titles the chart `(0–1 scale)`. Every scenario bar shoots past `1.0` and appears identically maxed out at `1` (visible in `reports/screenshots/3_compare_catchments.png`).
2. **Qualitative Heuristics Instead of Real MCDA Rank Proofs (`app.py:245-385`):**
   `generate_watershed_explanation()` and `generate_simple_recommendation()` use generic `if/else` rules (`drought_yrs >= 4`, `cropland >= 70`, `clay >= 350`), **not** the actual 13-indicator, 4-pillar Weighted Linear Combination (`mcda_sensitivity_engine.py:90-112`) that produced each catchment's rank. The user sees a rank (`#11 of 518`) with **zero mathematical decomposition** showing:
   - Exact Pillar sub-scores (`Climate_Stress`, `Agricultural_Demand`, `Topographic_Runoff`, `Soil_Infiltration_Storage`).
   - Normalized score (`0–100`), state percentile, and weighted point contribution (`w_j * x_ij`) of each of the 13 indicators.
   - How S1, S2, S4, S5, S7 individually ranked the catchment and why it passed/failed the Consensus Tier 1 rule (`top20pct_count_planning >= 4` AND `rank_median_planning <= 104`).
3. **Checklist Hallucinates "0 Existing Structures" (`app.py:401-436`):**
   `generate_field_visit_checklist()` reads `structure_count_total = 0` from `jaldrishti_infrastructure_by_catchment.csv` and prints: *"Database records indicate approx. 0 existing structures (0 check dams, 0 percolation tanks, 0 farm ponds)"* — directly contradicting the project's Zero-Fabrication policy (`INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS` / `ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE`).
4. **Missing Uncertainty, Well-Spread & Coverage Caveats (`app.py:136-173`):**
   - `jaldrishti_groundwater_validation_results.csv` contains `wells_with_trend_count` and `gw_depth_trend_std_m_yr`, but `app.py` never loads them — so a catchment with 1 trend well or huge variance (`std = 0.9 m/yr`) looks identical to one with 25 concordant wells.
   - 62 catchments have `< 50%` village coverage (`village_coverage_pct`) and 115 have `< 90%`, and `rank_S6_Robust_Core_Ex_Border` exists specifically for border-effect auditing, yet border-catchment caveats are not surfaced prominently on the map or rank proof card.
5. **Hardcoded Counts & Currently Failing Test (`app.py:1137, 1456-1459, 1683-1691`):**
   - Map legend hardcodes `(76 areas)`, `(109 areas)`, `(324 areas)` etc., which become wrong whenever sidebar filters are applied.
   - `tests/test_dashboard_integration.py::test_disclaimers_and_zero_fabrication_preservation` currently **fails** (`1 failed, 51 passed`) because `app.py` changed `"STATUTORY PLANNING NOTICE"` to title case and removed `"INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS"`.

### B. UI & Layout Problems Found in `app.py`
1. **Triple Redundant Navigation (`app.py:1034-1166`):**
   The user simultaneously sees: (1) Sidebar radio menu, (2) Dark HTML top navbar with `<a href="/?page=...">` links (which trigger full browser reloads and **wipe sidebar/session state**!), and (3) a 4-button row right below the navbar.
2. **Broken HTML Card Nesting (`app.py:1763-1938`):**
   Opens `<div style="background:#FFFFFF;...">` in one `st.markdown()` call, renders Streamlit widgets (`st.download_button`, `st.selectbox`, `st.expander`) in between, and puts `</div>` at line 1938. Streamlit isolates each markdown block, breaking DOM nesting and misaligning borders.
3. **Hidden Sidebar Toggle & Margin Clipping (`app.py:538, 831`):**
   `header[data-testid="stHeader"] { display: none !important; }` removes Streamlit's native sidebar expand button if collapsed; negative margins on `.jd-unified-navbar` clip content.
4. **Cluttered Overview & Unbalanced Map Workspace:**
   - Overview stacks 8 dense blocks vertically with a large yellow notice banner pushing KPIs below the fold.
   - `Priority Map` crams 10 widgets into `panel_col` next to a `530px` map (`map_col`), leaving dead vertical space under the map, while hiding `Compare Watersheds` inside a bottom expander.
   - `All Results` displays full verbose category strings (`Category C: Mixed or Conflicting Evidence Requiring Field Assessment`), causing horizontal truncation in tables.

---

## 2. Implementation Plan — Part 1: Full-Proof Predictions & Credibility Engine

### Step 1.1: Build an Auditable Per-Catchment Proof & Decomposition Generator
Create `src/jaldrishti/explainability_engine.py` (and a CLI runner or call from `scripts/build_explainability_ledger.py`) that reproduces the exact normalization & weighting math from `src/jaldrishti/mcda_sensitivity_engine.py` on `jaldrishti_watersheds_with_village_indicators_v2.csv` (verified to match `jaldrishti_mcda_scenario_rankings.csv` to `1e-2` rounding tolerance) and outputs **`data/processed/jaldrishti_catchment_proof_ledger.csv`** containing for every `HYBAS_ID`:

1. **4 Pillar Sub-Scores (0–100 scale) under Baseline AHP (`S2`) & Equal (`S1`):**
   - `pillar_score_climate_stress`
   - `pillar_score_agricultural_demand`
   - `pillar_score_topographic_runoff`
   - `pillar_score_soil_infiltration`
2. **All 13 Indicator Normalized Scores (`0–100`), State Percentiles (`0–100`), and Exact Point Contributions (`w_j * norm_ij * 100`)** so the UI can show an exact additive waterfall:
   $$\text{Score}_{S2} = \sum_{j=1}^{13} \text{contrib}_j \quad (\text{exact sum, zero approximation})$$
3. **Top-3 Mathematical Rank Drivers (Data-Derived, Not Hardcoded):**
   - Exact top 3 positive point contributors (e.g., `Drought Years: 8 yrs -> +10.5 pts, top 8% statewide`) and top counter-balancing factors.
4. **Consensus Rule Proof Columns:**
   - `scenarios_in_top20pct` (exact list, e.g., `S1, S2, S4, S5, S7` -> `5/5`)
   - `consensus_rule_passed` (explicit boolean + threshold explanation: `top20 >= 4` & `median_rank <= 104`)
   - `border_edge_caveat_flag` (`village_coverage_pct < 90%`, plus `rank_S6_Robust_Core_Ex_Border` comparison)
5. **Strict Rule-Trace Audit for MAR & SWH Screening:**
   - Exact decision-tree path & threshold comparison for each catchment:
     - e.g. `MAR Gate 1: Coverage 98.4% >= 50% [PASS]` -> `Gate 2: Wells 31 >= 2 [PASS]` -> `Gate 3: Tier 1 [PASS]` -> `Gate 4: GW Trend +0.260 m/yr > 0 [PASS]` -> `Sub-path: Clay 430.5 >= 380 -> Subsurface Recharge Shafts`
     - e.g. `SWH Gate 1: Coverage 98.4% >= 50% [PASS]` -> `Gate 2: Tier 1 [PASS]` -> `Gate 3: Clay 430.5 >= 380 & Cropland 71.2% >= 60% [PASS]`
6. **Empirical Groundwater Reliability Metrics (joined from `jaldrishti_groundwater_validation_results.csv` & raw well files):**
   - `wells_with_trend_count`, `gw_depth_trend_std_m_yr`, `gw_seasonal_recharge_median_m`
   - `gw_reliability_label` (e.g., `Strong (27 trend wells, SD 0.08 m/yr)` vs `Low Sample (1 trend well)` vs `Unmonitored (0 wells)`).

### Step 1.2: Enforce Zero-Fabrication & Eliminate Misleading Text in `app.py`
1. **Fix `generate_field_visit_checklist()` (`app.py:401-436`):**
   Check `row.get("inventory_status")`. When it equals `"INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS"`, render:
   > *"Centralized Digital Inventory Status: **UNAVAILABLE (`INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS`)**. Per JalDrishti Zero-Fabrication Policy, unrecorded digital data must NOT be assumed to mean zero structures exist on the ground. Record all physical structures observed during field inspection below."*
2. **Restore Required Statutory Identifiers (`app.py`):**
   Ensure `"STATUTORY PLANNING NOTICE"`, `"INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS"`, and `"ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE"` are present cleanly so `test_disclaimers_and_zero_fabrication_preservation` passes.
3. **Make All Metrics, Matrix Annotations, and Map Legends 100% Dynamic:**
   - Replace hardcoded `(76 areas)`, `(109 areas)`, `(51 catchments)`, `518 Basins · 35 Districts` with live counts computed from `df` / `gdf_f` / `matrix_counts`.
4. **Fix the Broken `0–1` Scenario Score Chart (`app.py:1911-1917`):**
   - Plot actual `0–100` scores across `[S1, S2, S3, S4, S5, S7]`, set `yaxis_range=[0, 100]`, add a horizontal reference line at the Tier-1 / Top-20% cutoff, and label it `(0–100 MCDA Score)` with exact numeric data labels on bars.

### Step 1.3: Add Explicit "Why This Rank?" Proof Cards on the Map & Inspector
1. **Rich Map Hover Tooltip (`app.py:1645-1649`):**
   Show: `Watershed`, `District`, `Consensus Rank (#X / 518)`, `Tier & Urgency`, `AHP Score (XX.X / 100)`, `Top Driver`, `GW Trend (m/yr + N wells)`, and `Coverage Flag`.
2. **Add a 5th Map Layer Toggle: `Composite Score (0–100)`** alongside `Priority`, `Confidence`, `GW Trend`, and `Soil Type`, plus optional **District Boundary / Centroid Labels** or **Search-to-Zoom** (`m.fit_bounds(...)` when a catchment or district is selected!) so clicking/selecting a catchment visually highlights and centers it.
3. **Structured "Rank & Prediction Proof" Section in the Map Inspector:**
   Instead of burying the math inside a collapsed expander, give the selected catchment clean, scannable tabs right in the Inspector:
   - **Tab 1: Why Ranked #X (Math Proof)**
     - Consensus Rule Verdict box (`Top 20% in K/5 scenarios`, `Median Rank #X`, `Rank IQR ±Y`).
     - Horizontal **4-Pillar Contribution Bar Chart** (Climate Stress + Agricultural Demand + Topographic Runoff + Soil Infiltration = Exact AHP Score vs State Median).
     - **Top Drivers vs State Median** table (raw value, state median, normalized 0–100 score, exact point weight contributed).
   - **Tab 2: Intervention Proof (MAR vs SWH)**
     - Explicit PASS/FAIL Gate Checklist for **both** MAR and SWH showing exact thresholds vs actual catchment values (`clay`, `sand`, `infiltration_proxy`, `cropland_pct`, `gw_depth_trend_median_m_yr`, `wells_with_trend_count`, `village_coverage_pct`).
   - **Tab 3: Groundwater Evidence & Caveats**
     - Monitoring breakdown (`CGWB`, `GSDA`, `wells_with_trend_count`), `Theil-Sen Trend ± SD`, `Seasonal Δh`, plus explicit **Data Gap / Border Coverage Warning** if `village_coverage_pct < 90%` or `wells == 0`.
   - **Tab 4: Field Action & Export**
     - Plain-English summary, validation status tracker, printable Field Checklist, and DPR Screening Dossier download.

---

## 3. Implementation Plan — Part 2: Clean UI & Alignment Overhaul

### Step 2.1: Replace Triple Navigation with One Clean Header + Workspace Bar
1. Remove the HTML `<a href="/?page=...">` navbar links that wipe Streamlit session state on click, AND remove the duplicate sidebar `st.radio` navigation.
2. Keep **one clean top navigation bar** using Streamlit buttons/segmented control (`st.segmented_control` or styled single-row `st.columns`) with **5 clean workspaces** (bringing `Compare` back as a top-level workspace):
   - `Overview`
   - `Priority Map`
   - `District View`
   - `Compare`
   - `All Results & Dossiers`
3. Keep the **Sidebar strictly for Global Filters** (`District`, `Priority Tier`, `Confidence`, `Intervention Type`, `Coverage >= 50%` toggle, `Reset Filters`) and **Compact Statutory Notice** (collapsible or compact footer badge instead of a giant yellow wall at the top of every page!).
4. Remove `header[data-testid="stHeader"] { display: none !important; }` (or style it transparently) so the native sidebar collapse/expand toggle never disappears.

### Step 2.2: Fix CSS Grid, Card Wrapping & Visual Hierarchy
1. **Eliminate Broken Cross-Block HTML `<div>` Wrapping:**
   Use native `st.container(border=True)` for every card that wraps Streamlit widgets (`selectbox`, `plotly_chart`, `dataframe`, `download_button`). Only use `st.markdown(..., unsafe_allow_html=True)` for self-contained pure-HTML KPI tiles/badges.
2. **Consistent Spacing & Typography Scale:**
   - Top bar: compact `52px` brand header (`JalDrishti-AI · Maharashtra Pilot (518 Catchments)`).
   - KPI strip: consistent 4-column equal-height cards (`min-height: 112px`, `display: flex; flex-direction: column; justify-content: space-between;`).
   - Fix `Overview` clutter: reduce from 8 stacked blocks to **3 crisp sections**:
     1. Top 4 KPIs + Priority-Evidence Matrix (2-column balanced row).
     2. Actionable Worklists (`Visit First`, `Check GW`, `Check Dams`, `Recharge`, `Data Gaps`) with clean `st.dataframe` or compact cards.
     3. Geographic/District Breakdown (Top 10 Districts bar chart + Urgency Donut side-by-side).
   - Move the long legal/MRSAC text to a compact 1-line dismissible/expandable banner + bottom footer (still satisfying all statutory test assertions).

### Step 2.3: Balance the `Priority Map` Layout (No Dead Whitespace)
1. Change layout to **`st.columns([12, 12])` (50/50 split)** or **`[13, 11]`** with map height `620px` and compact tabbed inspector (`Why Ranked #X` | `MAR vs SWH Proof` | `GW & Caveats` | `Field Dossier`) so both columns have **matched vertical height** (~650–700px) with zero awkward scrolling or empty space under the map.
2. Add a **"Zoom to Selected Catchment / District"** auto-bounds behavior on the Folium map and clean layer selector (`st.segmented_control` or 5-button pill bar).

### Step 2.4: Clean Up `Compare` and `All Results` Tables
1. **Dedicated `Compare` Workspace (2–4 Catchments):**
   - Fix the 0–100 Scenario Bar Chart (`yaxis_range=[0, 100]`).
   - Add a **4-Pillar Radar / Grouped Bar Chart** comparing the catchments side-by-side so differences are immediately visual.
   - Keep table labels short (`Cat A — Eligible`, `Cat C — Mixed`, `Cat D — Data Gap`) with tooltips/full rationale below, preventing column text clipping.
2. **`All Results & Dossiers` Workspace:**
   - Use shortened badge-style labels in the main table (`Tier 1 (Urgent)`, `Cat A (Eligible)`, `Cat C (Mixed)`, `Cat D (Gap)`) with `column_config` formatting (`NumberColumn`, `ProgressColumn` for AHP Score & Village Coverage %), so **no columns get cut off**.
   - Move bulk DPR index + template downloads into a clean side-by-side action bar.

---

## 4. Verification & Testing Plan

After implementing the changes:
1. **Unit & Scientific Consistency Tests (`tests/test_explainability_proof.py`):**
   - Verify $\sum_{j=1}^{13} \text{contrib}_j == \text{score}_{S2}$ within `0.05` across all 518 catchments.
   - Verify `pillar_score_*` and top drivers match `mcda_sensitivity_engine.py` exactly.
   - Verify zero-fabrication checklist wording (never prints `"approx. 0 existing structures"` when `INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS`).
   - Verify all 4 locked baseline SHA-256 hashes remain **100% unaltered**.
2. **Full Regression Suite:**
   - Run `python -m pytest tests/ -v` and confirm **100% pass rate** (fixing the currently failing `test_disclaimers_and_zero_fabrication_preservation`).
3. **Live Browser UI & Visual Audit:**
   - Launch Streamlit (`BypassSandbox: true` if needed for user viewing, or test + capture fresh screenshots across all 5 workspaces (`Overview`, `Priority Map`, `District View`, `Compare`, `All Results`) to verify alignment, zero clipping, working map click/zoom, and complete rank justification).

---

## 5. Execution Sequence

| Phase | Scope | Files Touched |
|---|---|---|
| **Phase A** | Build `explainability_engine.py` + generate `jaldrishti_catchment_proof_ledger.csv` (13-indicator + 4-pillar math proof, MAR/SWH rule gates, GW reliability) | `src/jaldrishti/explainability_engine.py`, `scripts/build_explainability_ledger.py`, `data/processed/jaldrishti_catchment_proof_ledger.csv` |
| **Phase B** | Fix checklist hallucination, broken 0–1 chart scaling, dynamic counts/legends, and failing statutory test | `app.py`, `tests/test_explainability_proof.py` |
| **Phase C** | UI & alignment overhaul: single clean navigation, `st.container(border=True)` cards, balanced 50/50 Map + Tabbed Proof Inspector, clean `Compare` & `All Results` tables | `app.py` |
| **Phase D** | Run `pytest -v`, verify baseline SHA-256 hashes, run live Streamlit UI check & inspect screenshots | `tests/`, `reports/screenshots/` |
