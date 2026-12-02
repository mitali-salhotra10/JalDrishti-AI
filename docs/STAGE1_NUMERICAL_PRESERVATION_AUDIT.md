# JalDrishti-AI — Stage 1 Numerical Preservation Audit and Final Gate Review

**Document ID:** `JD-DOC-STAGE1-AUDIT`  
**Audit Scope:** Read-only post-Stage-1 verification of `S1.1`–`S1.4` against `10_JalDrishti_Phase2_Final_Approved_Scope_and_Implementation_Specification.md`  
**Gate Status:** **PAUSED AT APPROVAL GATE 1** (Stage 2 not started; zero `v3` modules or outputs created; zero baseline modifications)

---

## 1. Executive Audit Verdict

Stage 1 (`S1.1`–`S1.4`) introduced **zero changes** to Maharashtra watershed indicators, AHP MCDA scores, scenario rankings, consensus priority tiers, or MAR/SWH screening categories. All four SHA-256-locked Phase 3/4 baseline files match the pre-Stage-1 `git HEAD` manifest bit-for-bit (`4/4 PASS`).

Two transparency findings explain the reported `max S2 diff=0.0100` and the `1e-6` vs `atol=0.05` question without concealing limitations:
1. **No separately archived pre-Stage-1 copy of `data/processed/jaldrishti_catchment_proof_ledger.csv` exists on disk or in git `HEAD`**, because the file was untracked prior to Stage 1 regeneration. Direct two-file diffing between an archived pre-Stage-1 `.csv` and the post-Stage-1 `.csv` on disk is therefore **not independently possible**. However, reverting only the 12 unit-label substrings (`Perm. Index X.XX ratio)` $\rightarrow$ `Infil X.XX cm/hr)`) in memory on the regenerated CSV (`686,690` bytes) reproduces the exact pre-Stage-1 byte count (`686,618` bytes) and SHA-256 digest (`7084d0aceff9777e0f9763d5b8f70fe27c8315c3108f4b93a0ed44b8317c223a`) recorded before `S1.2`.
2. **The `0.0100` maximum difference was NOT a Stage 1 numeric change**; it is a pre-existing 2-decimal rounding-boundary artifact between `explainability_engine.py` (which rounds each of the 13 `contrib_s2_*` terms to 4 decimal places before summing and rounding to 2 decimals) and `mcda_sensitivity_engine.py` (which rounds the unrounded `float64` weighted sum once to 2 decimals). When recomputed in full `float64` precision from `PILLAR_SPEC` without intermediate 4-decimal rounding, `round(unrounded_s2, 2)` matches the locked Phase 4 `score_S2_AHP_Expert` to **`0.000000000000e+00`** across all **518** catchments (`0` differences $> 10^{-6}$).

---

## 2. Task 1 — Investigation of the `S2` Score Discrepancy

### 2.1 Availability of Pre-Stage-1 Proof Ledger
- **Git / Backup Inspection (`git ls-files`, `backup_original/`, repo & artifact search):** `data/processed/jaldrishti_catchment_proof_ledger.csv` is **untracked in git** (`?? data/processed/jaldrishti_catchment_proof_ledger.csv`), and no separate pre-Stage-1 backup copy exists on disk.
- **Implication:** Direct cell-by-cell comparison between two separately preserved pre- and post-Stage-1 proof-ledger files cannot be independently performed from disk alone.
- **Cryptographic & Baseline Corroboration Available:**
  - Pre-Stage-1 session manifest recorded `jaldrishti_catchment_proof_ledger.csv` as `686,618` bytes, SHA-256 `7084d0aceff9777e0f9763d5b8f70fe27c8315c3108f4b93a0ed44b8317c223a`.
  - Post-`S1.2` file is `686,690` bytes (`+72` bytes), SHA-256 `01ce9afa286f5dde70c22bd6f74d859c212c4d9734485169a987a67223f07621`.
  - Replacing the 12 occurrences of `Perm. Index (\d+\.\d{2}) ratio)` with `Infil \1 cm/hr)` (`+6` bytes $\times$ `12` MAR Category A rows $= +72$ bytes) in memory reproduces `686,618` bytes and exact SHA-256 `7084d0aceff9777e0f9763d5b8f70fe27c8315c3108f4b93a0ed44b8317c223a` (`Match = True`).

### 2.2 Exact Comparison Method & Source Columns
All calculations were executed in memory in `float64` across all `518` catchments (`HYBAS_ID` inner join):
- **Locked Phase 4 S2 Baseline (`mcda_r`):** `score_S2_AHP_Expert` in `data/processed/jaldrishti_mcda_scenario_rankings.csv` (verified identical to `jaldrishti_phase7_evidence_assessment.csv::score_S2_AHP_Expert`, `max |diff| = 0.0`). Computed by `src/jaldrishti/mcda_sensitivity_engine.py:261-281` and stored rounded to 2 decimal places (`np.round(score_final, 2)`).
- **Regenerated Proof Ledger S2 (`ledger`):** `reconstructed_s2_score` in `data/processed/jaldrishti_catchment_proof_ledger.csv`, computed by `src/jaldrishti/explainability_engine.py:210, 219-221` by rounding each of 13 `contrib_s2_*` columns to 4 decimal places (`np.round(w_global * n_arr * 100.0, 4)`), summing across all 13 indicators, and rounding to 2 decimals (`np.round(..., 2)`).
- **Full-Precision Unrounded S2 (`unrounded_s2`):** Direct `float64` sum $\sum_{i=1}^{13} (W_{\text{pillar},i} \cdot w_{\text{within},i} \cdot n_i \cdot 100.0)$ recomputed from `PILLAR_SPEC` in `explainability_engine.py` on `jaldrishti_watersheds_with_village_indicators_v2.csv`, plus its single 2-decimal rounding `round2(unrounded_s2) = np.round(unrounded_s2, 2)`.

### 2.3 Full-Precision Numerical Comparison Results ($N = 518$)

| Comparison Pair | Max Abs Diff (`float64`) | Mean Abs Diff (`float64`) | Count $> 10^{-6}$ | Count $> 10^{-4}$ | Count $> 10^{-3}$ | Interpretation |
|---|---:|---:|---:|---:|---:|---|
| **`round2(unrounded_s2)` vs Locked Phase 4 `score_S2_AHP_Expert`** | **`0.000000000000e+00`** | **`0.000000000000e+00`** | **0** | **0** | **0** | **Exact 518/518 identity** with locked Phase 4 computation |
| **`ledger::reconstructed_s2_score` vs Locked Phase 4 `score_S2_AHP_Expert`** | `1.000000000001e-02` | `7.722007722008e-05` | **4** | **4** | **4** | 4 half-cent rounding-tie flips (`0.01`) from 4-dec intermediate rounding |
| **`ledger::reconstructed_s2_score` vs `round2(unrounded_s2)`** | `1.000000000001e-02` | `7.722007722008e-05` | **4** | **4** | **4** | Identical 4 boundary rows; 514/518 match at `0.0` |
| **Unrounded `unrounded_s2` vs Stored 2-dec Locked `score_S2_AHP_Expert`** | `4.999851036395e-03` | `2.426370476061e-03` | **518** | **512** | **404** | Purely reflects 2-decimal CSV storage precision (`<= 0.005`) of locked Phase 4 file |
| **Post-Stage-1 Ledger (in-memory string revert) vs Pre-Stage-1 Hash `7084d0...`** | `0.0` *(exact bytes)* | `0.0` | `0` | `0` | `0` | Cryptographic match after reverting 12 `mar_gate_trace` substrings |

### 2.4 Exact Case Listing of the 4 Rounding-Boundary Catchments (`diff = ±0.01`)
All `4` rows with `|reconstructed_s2_score - score_S2_AHP_Expert| > 1e-6` lie strictly at `.XX50` half-cent rounding boundaries caused by 4-decimal rounding of the 13 `contrib_s2_*` terms:

| `HYBAS_ID` | Locked Phase 4 `score_S2_AHP_Expert` | Ledger `reconstructed_s2_score` | Exact `unrounded_s2` | `round2(unrounded_s2)` | Sum of 4-dec `contrib_s2_*` | Signed Diff |
|---:|---:|---:|---:|---:|---:|---:|
| `4081047590` | `39.63` | `39.62` | `39.625020` | `39.63` | `39.6250` | `-0.01` |
| `4081081100` | `53.31` | `53.32` | `53.314976` | `53.31` | `53.3150` | `+0.01` |
| `4081030200` | `51.44` | `51.43` | `51.435000` | `51.44` | `51.4350` | `-0.01` |
| `4080031090` | `43.95` | `43.96` | `43.954999` | `43.95` | `43.9551` | `+0.01` |

### 2.5 Root-Cause & Scope Answers (Task 1 Questions 8–9)
- **Are the differences attributable exclusively to rounding/formatting?** Yes. `score_S2_AHP_Expert` is stored in Phase 4 rounded to 2 decimals, and `reconstructed_s2_score` rounds intermediate indicator contributions to 4 decimals before summing and rounding to 2 decimals. Stage 1 did **not** introduce this behavior (`atol=0.05` in `test_explainability_proof.py` predated Stage 1 precisely to tolerate this `0.01` 4-decimal rounding boundary, and cannot satisfy a literal `1e-6` threshold against `reconstructed_s2_score` on those 4 boundary rows without removing the 4-decimal intermediate rounding).
- **Did any score, rank, indicator contribution, or explanation value change in Stage 1?** Every numeric column (`reconstructed_s2_score`, `score_S2_AHP_Expert`, all 13 `contrib_s2_*`, all 4 `pillar_score_*` and `pillar_contrib_s2_*`, all 7 scenario ranks, consensus metrics) and every non-MAR-tech explanation field remained **bit-for-bit identical**. Only 12 `mar_gate_trace` text strings changed `Infil X.XX cm/hr` $\rightarrow$ `Perm. Index X.XX ratio` (`+72` bytes total).

---

## 3. Task 2 — Unit Correction Verification (`village_infiltration_proxy`)

1. **Formula Unchanged:** Verified directly on `data/processed/maharashtra_village_integrated_indicators_v1.csv` (`44,468` villages):
   $$\max_{i=1..44468} \left|\text{infiltration\_proxy}_i - \frac{\text{sand\_0\_5cm}_i + 0.5 \cdot \text{silt\_0\_5cm}_i}{\text{clay\_0\_5cm}_i + 1.0}\right| = 6.6613 \times 10^{-16}$$
   (`float64` machine epsilon). `scripts/build_village_integrated_indicators.py` was **not** re-run in Stage 1, and only line 9 (`WORKSPACE = Path(__file__).resolve().parent.parent`) was modified.
2. **Catchment Indicator Unchanged:** `jaldrishti_watersheds_with_village_indicators_v2.csv` (`BASE-03`) is cryptographically unchanged, preserving all aggregated `village_infiltration_proxy` values identically.
3. **Zero Impact on MCDA Weights, Normalization, Scoring Directions, or Screening Gates:** Code inspection of `src/jaldrishti/mcda_framework.py`, `src/jaldrishti/mcda_sensitivity_engine.py`, `src/jaldrishti/consensus_audit_engine.py`, and `src/jaldrishti/explainability_engine.py` confirms that `village_infiltration_proxy` is **not** one of the 13 MCDA scoring indicators (Pillar 4 uses `village_clay_0_5cm_g_kg`, `village_sand_0_5cm_g_kg`, and `village_soc_0_5cm_dg_kg`). Only display unit strings (`"cm/hr"` $\rightarrow$ dimensionless Soil Permeability Index / ratio) changed in `explainability_engine.py:114,116`, `app.py:1275-1277,1680`, `scripts/generate_dpr_screening_sheets.py:165`, `reports/dpr_screening_sheets/DPR_SCREENING_TEMPLATE.md:36`, and the 87 generated `DPR_*_HYBAS_*.md` files. Numeric gate comparisons (`infil >= 1.0` in `explainability_engine.py:113`, unused local variable in `triangulate_groundwater_and_infrastructure.py:178`, and map color bins `> 1.30`, `>= 1.00` in `app.py:1201-1206`) remain untouched.

---

## 4. Task 3 — Protected Phase 3/4 Asset Verification

Current on-disk SHA-256 digests were recomputed and verified directly against the pre-Stage-1 manifest committed in `git show HEAD:tests/test_dashboard_integration.py`:

| Protected Baseline Asset | Pre-Stage-1 `git HEAD` SHA-256 | Current On-Disk SHA-256 | Result |
|---|---|---|---|
| `data/processed/jaldrishti_mcda_scenario_rankings.csv` | `692b7dc9b7d56e5a964a452348c3086906f0e1d1630e26a6761306a2f875e982` | `692b7dc9b7d56e5a964a452348c3086906f0e1d1630e26a6761306a2f875e982` | **PASS** |
| `data/processed/jaldrishti_consensus_priority_audit.csv` | `85bece275a30aca3fd7aca0d81ef226179e6bb702f96a95b81e3f76669696ccb` | `85bece275a30aca3fd7aca0d81ef226179e6bb702f96a95b81e3f76669696ccb` | **PASS** |
| `data/processed/jaldrishti_watersheds_with_village_indicators_v2.csv` | `93585556df7f91825e1efe4664d224e3fc2a4c437317e815efa8c6f9b01a4843` | `93585556df7f91825e1efe4664d224e3fc2a4c437317e815efa8c6f9b01a4843` | **PASS** |
| `data/processed/jaldrishti_scored_watersheds.shp` | `b600ca7cf8decf872b11cdcc2bb947c6ea9c7748bd2451d90c4b268f0339e372` | `b600ca7cf8decf872b11cdcc2bb947c6ea9c7748bd2451d90c4b268f0339e372` | **PASS** |

---

## 5. Task 4 — Documentation Integrity Verification

Reviewed `git diff` across all four modified documentation files:
1. **`docs/20_FINAL_PROJECT_REPORT.md` (`v1.1-reconciled`):** Reconciles implemented methodology (`(0.35, 0.30, 0.20, 0.15)` AHP weights, `CR=0.0015`, 5-scenario consensus rules, actual `S1`–`S7` definitions and Spearman correlations, dimensionless Soil Permeability Index formula, `1,936` CGWB + `4,090` in-basin GSDA wells, actual Phase 7 MAR/SWH gate rules, `4080031450` SWH Cat D, 5-workspace `app.py`) and adds a clear note distinguishing the historical Phase 10 `52`-test snapshot from the expanded post-overhaul/Stage-1 test suite. Future/experimental Stage 2–4 proposals (GSDA trend recovery, CRITIC, Dirichlet CI, new thresholds) are **not** mixed into implemented methodology.
2. **`docs/16_PHASE8_SCIENTIFIC_AUDIT_REPORT.md` (line 169):** Correctly identifies `4080031450` (`3.54%` partial border coverage) and **explicitly preserves an erratum note** citing the superseded reference (`4081066200`) rather than silently rewriting history.
3. **`docs/18_PHASE9_FINAL_AUDIT_REPORT.md` (line 110+) & `docs/19_PHASE10_RELEASE_READINESS_REPORT.md` (Table 3, lines 54–62):** Both now include explicit inline Stage 1 erratum notes quoting the superseded Phase 9/10 text (`"steep slope barrier > 15°"`, `"high clay/low infiltration"`, stale Table 3 dimensions `518x17`, `518x42`, `518x57`, `518x20`, `518x6`, and `70,513x11` / `01b972e...`), explaining the verified implementation causes, preserving historical context, and cleanly separating baseline behavior from deferred Phase 2B / future `v3` proposals.

---

## 6. Unresolved Limitations & Final Criterion Classification

| Acceptance Criterion | Classification | Basis / Unresolved Limitation |
|---|---|---|
| **Protected Phase 3/4 Baseline SHA-256 Immutability (4 assets)** | **PASS** | `4/4` on-disk hashes match `git HEAD` manifest bit-for-bit. |
| **Zero Numeric Change to MCDA Scores, Ranks, Contributions, or Categories** | **PASS** | `round2(unrounded_s2)` matches Phase 4 `score_S2_AHP_Expert` to `0.0` across 518 basins; reverting 12 unit strings in memory reproduces pre-Stage-1 ledger SHA-256 `7084d0...` and `686,618` bytes (`True`). |
| **Strict Pre- vs Post-Stage-1 Proof Ledger File-to-File Equivalence ($\le 10^{-6}$)** | **CONDITIONAL** | Two unresolved constraints: (1) untracked pre-Stage-1 `jaldrishti_catchment_proof_ledger.csv` was not archived separately on disk before regeneration, preventing independent two-file CSV diffing; (2) `reconstructed_s2_score` differs from Phase 4 `score_S2_AHP_Expert` by `±0.01` on `4/518` `.XX50` boundary basins due to pre-existing 4-decimal `contrib_s2_*` rounding (`max=1.0e-2`, `mean=7.72e-5`; `atol=0.05` cannot establish `1e-6` on those 4 rows). |
| **Unit Correction (`village_infiltration_proxy` Formula & Labels)** | **PASS** | Formula `(Sand + 0.5*Silt)/(Clay + 1.0)` preserved (`max diff = 6.66e-16`), unused in MCDA weights/directions, and `"cm/hr"` removed across UI/code/proof ledger/87 DPR sheets. |
| **Source Registry (`config/data_sources_registry.yaml`) & Provenance** | **PASS** | `39/39` raw, processed, and baseline entries verified against disk sizes and SHA-256 checksums. |
| **Portable Script Paths & Test Assertion Fix (`S1.3`)** | **PASS** | Zero hardcoded `MITALI SALHOTRA` paths in `scripts/*.py`; boolean test bug fixed (`test_dashboard_integration.py:107`). |
| **Documentation Integrity & Historical Claim Preservation (`S1.4`)** | **PASS** | `docs/20` (`v1.1-reconciled`), `docs/16`, `docs/18`, and `docs/19` all preserve historical context via inline erratum notes and cleanly separate implemented baseline logic from deferred research and Stage 2/`v3` proposals. |
| **Stage 2 Isolation & Approval Gate 1 Enforcement** | **PASS** | Zero Stage 2 modules, zero `data/processed/v3/` outputs, zero methodology changes performed. |

---

**FINAL AUDIT DECISION:** No scientific results changed in Stage 1, and all Stage 1 documentation erratum notes are now complete. The single remaining `CONDITIONAL` entry reflects the documented, accepted finding on pre-Stage-1 CSV archiving and pre-existing `0.01` 4-decimal contribution rounding. **Stopped at Approval Gate 1 awaiting explicit authorization before Stage 2.**
