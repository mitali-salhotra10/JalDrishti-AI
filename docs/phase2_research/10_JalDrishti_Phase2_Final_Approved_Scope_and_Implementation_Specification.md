# 10 — JalDrishti-AI: Phase 2 Final Approved Scope and Implementation Specification

**Document ID:** `JD-DOC-PHASE2-FINAL-SPEC`  
**Status:** Specification Ready for Review — **No Implementation Authorized Yet**  
**Baseline Constraint:** All four Phase 3/4 SHA-256-locked baseline files remain **100% immutable**. All future scientific improvements execute on a **parallel, versioned `v3` track** (`data/processed/v3/` and `*_v3.py` modules).

---

## 1. Binding Governance Decisions (Locked Invariants)

1. **Baseline Immutability:** Preserve the four SHA-256-locked Phase 3/4 files (`jaldrishti_mcda_scenario_rankings.csv`, `jaldrishti_consensus_priority_audit.csv`, `jaldrishti_watersheds_with_village_indicators_v2.csv`, `jaldrishti_scored_watersheds.shp`) bit-for-bit.
2. **Parallel Versioned `v3` Track:** New scientific outputs are written under `data/processed/v3/` and separate `*_v3` modules so Phase 4 baseline rankings remain reproducible side-by-side.
3. **GSDA Recovery Without Coverage Loss:** Recover all **3,761 eligible GSDA trend wells** (`>= 5` May/Jun years, `2015–2024`), while retaining all **329 short-record wells** in `total_monitoring_well_count` (`4,090` GSDA + `1,936` CGWB = `6,026`).
4. **Agency Separation & Conflict Classification:** Keep CGWB (`Observation_Well`, `2015–2023`) and GSDA (`Dug Well`, `Unconfined`, `2015–2024`) trends strictly separate with explicit conflict classifications (`CONCORDANT_DEPLETING`, `CONCORDANT_NON_DEPLETING`, `AGENCY_DEPTH_CONFLICT`, `SINGLE_WELL_OR_SPARSE`). Never blindly average conflicting agencies.
5. **Unit & Documentation Integrity:** Correct the dimensionless `village_infiltration_proxy` mislabeling (`"cm/hr"` → dimensionless Soil Permeability Index) and reconcile inaccurate claims in `docs/20_FINAL_PROJECT_REPORT.md` (plus `docs/19` & `docs/16`/`18`).
6. **Maharashtra CRS Retained:** Retain **`EPSG:32643`** for Maharashtra. **Do NOT migrate to `EPSG:7755`** (proven conformal with `-3.74%` max area error in MH).
7. **India-Wide Equal-Area Evaluation:** Evaluate a properly parameterized equal-area projection (e.g., **India Albers Equal-Area Conic** vs `EPSG:6933` / geodesic areas) strictly for future multi-state aggregation.
8. **Experimental Separation of Alternative Weighting & Uncertainty:** Treat **CRITIC**, **indicator ablation**, and **Dirichlet rank uncertainty** as separate `v3` experiments—never silently replacing AHP or Phase 4 rankings.
9. **No Auto-Downgrade of 8 MAR Conflict Basins:** Keep the 8 agency-conflicting MAR Category A basins intact; attach conflict flags in `v3` rather than downgrading them automatically.
10. **No Universal MAR/SWH Threshold Enforcement Yet:** Document scientific and field-validation requirements across hydrogeological zones before applying any new MAR/SWH cutoffs.
11. **Second-State Comparative Pre-Check:** Formally compare **Karnataka** (preferred candidate), **Rajasthan**, and **Telangana** before locking the second-state pilot.
12. **Confidence vs Robustness Separation:** Keep **Evidence Confidence** (station density, spatial dispersion, agency agreement, boundary coverage) strictly separate from **Ranking Robustness** (Dirichlet weight-perturbation CIs).

---

## 2. Scope Boundary: Authorized Planning Stages vs. Deferred Out-of-Scope Work

| Category | Items Included | Governance Rule |
|---|---|---|
| **Authorized Architecture (Stages 1–5)** | Stage 1: Unit/path/doc reconciliation & provenance registry<br>Stage 2: `v3` agency-stratified GSDA+CGWB trend recovery<br>Stage 3: `v3` experimental CRITIC, ablation & Dirichlet ledger<br>Stage 4: India Albers CRS benchmark, MAR/SWH validation standard & 2nd-state benchmark<br>Stage 5: `v3` opt-in UI & DPR updates | Executed **one stage at a time**, gated by an explicit Validation Report and approval from Mitali & ChatGPT. |
| **Out-of-Scope / Deferred (Requires Additional Evidence or Stakeholder Decision)** | • Replacing Phase 4 AHP rankings with `v3` pruned/CRITIC weights<br>• Enforcing new MAR/SWH thresholds (`Nov<3m & May<4m`, `1°–8°` check-dam slope) or downgrading the 8 MAR Cat A conflict basins<br>• Live ingestion of external credentialed/API datasets (`GSI Bhukosh`, `MOD16 ETa`, `ERA5-Land`, `CGWB Chemical Quality`, `IN-GRES`, `Water Bodies Census`) into MCDA scoring<br>• Multi-expert Saaty `1–9` Delphi AHP elicitation<br>• Executing full pipeline onboarding for the 2nd state | Explicitly excluded from Stages 1–5 implementation until evidence/access verification and formal decision sign-off. |

---

## 3. Global Backup, Versioning, and Rollback Architecture

- **Git Baseline Tagging:** Before Stage 1 begins, record current `HEAD` commit + SHA-256 manifest of `data/processed/*` (`BASELINE_HASHES` + `jaldrishti_phase7_evidence_assessment.csv` + `jaldrishti_infrastructure_by_catchment.csv`).
- **Directory Isolation:** All new `v3` datasets go into `data/processed/v3/` (never overwriting `data/processed/*.csv` or `.shp`/`.gpkg`).
- **Atomic Stage Rollback:** Because every stage writes to versioned `*_v3` modules/CSVs or non-destructive doc/UI updates, rolling back any stage requires only `git checkout` of modified stage files + removing `data/processed/v3/<stage_artifact>` without touching Phase 3–9 outputs.

---

## 4. Stage-by-Stage Implementation Specification

### STAGE 1 — Provenance Registry, Unit & Path Corrections, Test Bugfix & Documentation Reconciliation

**Goal:** Eliminate unit mislabeling, hardcoded user paths, test dead-code, and `docs/20` factual contradictions with **zero changes to any MCDA score, rank, or intervention category**.

| Change ID | Sequence | Files Affected | Data Dependencies | Backup / Versioning Strategy | Automated Tests (`pytest`) | Measurable Acceptance Criteria | Rollback Strategy |
|---|---|---|---|---|---|---|---|
| **S1.1** Source Registry & Provenance Module | 1 | New: `config/data_sources_registry.yaml`, `src/jaldrishti/provenance.py` | Existing `data/raw/*` & `data/processed/*` checksums | Purely additive files; zero existing files altered | `tests/test_stage1_provenance.py`: verifies YAML schema, all 4 locked baseline SHA-256 hashes, and lineage tags | 100% of active repo raw/processed files verified with SHA-256 & source ID | Delete new YAML/module |
| **S1.2** Fix `infiltration_proxy` Unit Mislabeling | 2 | Modify: `src/jaldrishti/explainability_engine.py`, `app.py`, `scripts/generate_dpr_screening_sheets.py` | `jaldrishti_catchment_proof_ledger.csv` (re-export with unit label `"index"` instead of `"cm/hr"`, zero numeric change) | Backup `jaldrishti_catchment_proof_ledger.csv` hash; regenerate 87 DPR sheets only for unit label fix | `tests/test_explainability_proof.py` + grep assertion: `"cm/hr"` zero occurrences next to `infiltration_proxy` | `0` occurrences of `"cm/hr"` on `village_infiltration_proxy`; all `reconstructed_s2_score` identical to `1e-6` | `git checkout` modified files & regenerated DPR `.md` |
| **S1.3** Portable Paths & Test Bugfix | 3 | Modify: `scripts/build_village_integrated_indicators.py`, `scripts/verify_watershed_indicators_v2.py`, `tests/test_dashboard_integration.py` (line 107) | None (code-only path helper `get_project_root()` + table header fix + boolean assertion fix) | Git diff only; do NOT re-run `build_village_integrated_indicators.py` over locked `v1` | `tests/test_dashboard_integration.py` & `py_compile` on scripts | Zero hardcoded `C:\Users\MITALI...` in `scripts/`; line 107 asserts actual substring containment | `git checkout` the 3 files |
| **S1.4** Reconcile `docs/20`, `docs/19`, `docs/16`/`18` | 4 | Modify: `docs/20_FINAL_PROJECT_REPORT.md` (header bumped to `v1.1-reconciled`), `docs/19_PHASE10_RELEASE_READINESS_REPORT.md` | Verified Phase 4/6/7/8 CSV row/col counts & `4080031450` audit facts | Archive pre-edit SHA-256 or git tag of `docs/20` | Doc-consistency script/test checking cited row/col counts, weights `(0.35,0.30,0.20,0.15)`, `CR=0.0015`, `56` tests, and `636,605` GSDA rows | Zero contradictions between `docs/20` (`v1.1`) and actual code/datasets across all 14 matrix rows | `git checkout docs/20... docs/19...` |

- **Stage 1 Validation Report:** `docs/STAGE1_VALIDATION_REPORT.md` (full `pytest` log + unit-label audit + doc-reconciliation diff).
- **Approval Gate 1:** Mitali & ChatGPT sign off before Stage 2 begins.

---

### STAGE 2 — Agency-Stratified GSDA Trend Recovery & Conflict Ledger (`v3` Track)

**Goal:** Recover all `3,761` eligible GSDA trend wells (`2015–2024`), retain all `329` short-record wells in coverage counts (`4,090`), and build a dual-agency comparison ledger **without averaging conflicting trends or downgrading the 8 MAR Cat A basins**.

| Change ID | Sequence | Files Affected | Data Dependencies | Backup / Versioning Strategy | Automated Tests (`pytest`) | Measurable Acceptance Criteria | Rollback Strategy |
|---|---|---|---|---|---|---|---|
| **S2.1** Dual-Agency Station & Basin GW Engine | 1 | New: `src/jaldrishti/gw_validation_v3.py`, `scripts/run_gw_validation_v3.py` | `data/raw/cgwb_maharashtra_observation_wells.csv`, `data/raw/ground_water_level_manual_quarterly_maharashtra_1970_2025.csv`, `data/processed/jaldrishti_scored_watersheds.shp` | Writes ONLY to `data/processed/v3/jaldrishti_gw_agency_stratified_v3.csv` & `gw_station_exclusion_ledger_v3.csv`; Phase 6/7/8 CSVs untouched | `tests/test_stage2_gw_v3.py`: verifies exact GSDA waterfall (`4571 -> 4158 -> 4090 -> 3761` + `329` excluded breakdown), May-only vs May+Jun sensitivity, Sen 95% CI, Seasonal Kendall, and `0` agency averaging | `>= 450` basins with valid pre-monsoon trend; `4,090` GSDA + `1,936` CGWB preserved in coverage; `4` locked SHA-256 hashes unaltered | Delete `v3` GW files & new module |
| **S2.2** 4-Class Conflict Classifier & MAR Context Overlay | 2 | Same (`gw_validation_v3.py` outputs appended columns) + `data/processed/jaldrishti_phase7_evidence_assessment.csv` (read-only join!) | `S2.1` output + `jaldrishti_phase7_evidence_assessment.csv` | Read-only join onto `v3` CSV; Phase 7/8 `provisional_action_category_MAR` preserved untouched (no auto-downgrade of 8 conflict basins!) | Verify all 12 MAR Cat A basins remain Cat A in `v3` ledger while carrying explicit `conflict_class` (`CONCORDANT_DEPLETING`, `AGENCY_DEPTH_CONFLICT`, `SINGLE_WELL_OR_SPARSE`) | 100% of `518` basins classified into 4 conflict classes + unmonitored; `rho` sensitivity (`2015-23` May-only vs `2015-24`) logged | Remove `v3` output CSV |

- **Stage 2 Validation Report:** `docs/STAGE2_VALIDATION_REPORT.md` (GSDA exclusion verification, CGWB vs GSDA `2015–2023` May-only vs `2015–2024` concordance stats, 12 MAR Cat A conflict breakdown, Seasonal Kendall vs Theil-Sen CI summary).
- **Approval Gate 2:** Mitali & ChatGPT sign off before Stage 3 begins.

---

### STAGE 3 — `v3` Experimental MCDA Ablation, CRITIC & Decoupled Dirichlet Robustness

**Goal:** Run CRITIC, VIF-pruned indicator experiments, deduplicated scenario consensus, and Dirichlet rank uncertainty as **strictly isolated `v3` experiments**—preserving Phase 4 AHP rankings untouched and keeping **Evidence Confidence strictly separate from Ranking Robustness**.

| Change ID | Sequence | Files Affected | Data Dependencies | Backup / Versioning Strategy | Automated Tests (`pytest`) | Measurable Acceptance Criteria | Rollback Strategy |
|---|---|---|---|---|---|---|---|
| **S3.1** Separate `CRITIC` & Pruned `v3` Experiments | 1 | New: `src/jaldrishti/mcda_experiments_v3.py`, `scripts/run_mcda_experiments_v3.py` | `data/processed/jaldrishti_watersheds_with_village_indicators_v2.csv`, `jaldrishti_mcda_scenario_rankings.csv` (read-only) | Writes ONLY to `data/processed/v3/jaldrishti_mcda_experiments_v3.csv` & `v3_rank_shift_audit.csv`; Phase 3/4 baselines untouched | `tests/test_stage3_mcda_v3.py`: checks `VIF < 5.0` on pruned experimental subset, CRITIC weight sum = `1.0`, exact score reconstruction `atol=0.05`, and Phase 4 hashes intact | Pruned experiment achieves `max(VIF) < 5.0`; CRITIC weights & rank-delta table vs `S2_AHP_Expert` published for all `518` basins | Delete `v3` MCDA experiment files & module |
| **S3.2** Dirichlet Weight-Perturbation & Decoupled Evidence Confidence | 2 | New: `src/jaldrishti/uncertainty_v3.py` (called by `run_mcda_experiments_v3.py`) | `S3.1` + `S2.1` (`gw_validation_v3.csv`) | Outputs `data/processed/v3/jaldrishti_uncertainty_ledger_v3.csv` with **two separate objects**: (1) `dirichlet_prob_top20`, `rank_ci_5`, `rank_ci_95`, (2) `evidence_confidence_score` (`wells`, `dispersion`, `agency_agreement`, `coverage`) | Verify seeded reproducibility (`seed=42`), `rank_ci_5 <= median_rank <= rank_ci_95`, and zero algebraic mixing between `dirichlet_prob_top20` and `evidence_confidence_score` | 100% of `518` basins carry separate `Ranking Robustness (Weight CI)` and `Evidence Confidence` metrics with explicit scope caveats | Delete `uncertainty_v3.py` & CSV |

- **Stage 3 Validation Report:** `docs/STAGE3_VALIDATION_REPORT.md` (AHP vs CRITIC vs Pruned `v3` Spearman/Jaccard matrix, Top-50 rainfall bias check, Dirichlet CI width distribution, Evidence Confidence vs Ranking Robustness scatter/quadrant audit).
- **Approval Gate 3:** Mitali & ChatGPT sign off before Stage 4 begins.

---

### STAGE 4 — India-Wide Equal-Area CRS Benchmark, MAR/SWH Field Protocol Standard & Second-State Comparative Assessment

**Goal:** Verify India-wide equal-area projection accuracy (keeping `EPSG:32643` for MH, rejecting `EPSG:7755`), formalize MAR/SWH scientific & field-verification standards *before* altering any thresholds, and benchmark **Karnataka vs Rajasthan vs Telangana** before locking the 2nd pilot state.

| Change ID | Sequence | Files Affected | Data Dependencies | Backup / Versioning Strategy | Automated Tests (`pytest`) | Measurable Acceptance Criteria | Rollback Strategy |
|---|---|---|---|---|---|---|---|
| **S4.1** Multi-CRS Area & Overlay Benchmark | 1 | New: `src/jaldrishti/crs_benchmark.py`, `docs/CRS_INDIA_EQUAL_AREA_EVALUATION.md` | `jaldrishti_scored_watersheds.shp` + bounding test polygons across India (`68°E–97°E`) | Read-only benchmark script; does NOT alter `spatial_aggregation.py`'s `EPSG:32643` default for MH | `tests/test_stage4_scalability.py`: asserts `India Albers Equal-Area` error `< 0.01%` nationwide and `EPSG:32643` retained in MH config | Quantified error table (`32643` vs `Albers` vs `EPSG:6933`) confirming `< 0.01%` distortion across all Indian latitudes/longitudes | Delete benchmark script & doc |
| **S4.2** MAR/SWH Scientific & Field-Validation Standard | 2 | New: `docs/MAR_SWH_HYDROZONE_VALIDATION_STANDARD.md`, `config/hydro_zones.yaml` (draft schema only, inactive) | Findings from Phase 2B §4 + `SRC-03`, `SRC-06`, `SRC-11`, `SRC-28` | Documentation + inactive YAML draft; zero changes to active `triangulate_...py` screening logic | YAML schema validation test in `test_stage4_scalability.py` | Documents structure-specific & zone-specific gates (`Alluvium` vs `Deccan Basalt` vs `Crystalline`), `Evidence Insufficient` rules, and mandatory VES/infiltration field checks | Delete draft YAML & doc |
| **S4.3** Karnataka vs Rajasthan vs Telangana Benchmark + State Config Template | 3 | New: `docs/SECOND_STATE_FEASIBILITY_BENCHMARK.md`, `config/states/maharashtra.yaml` | Verified GoI portal availability checks (`KGIS`, `NWIC`, `RGWD`, `TWRIS`, `SHRUG`, `HydroATLAS`) | Non-executing state config template for MH + comparative dossier | YAML schema check for `maharashtra.yaml` matching `44,468` villages & `518` basins | Quantitative availability & effort matrix confirming **Karnataka** (preferred) vs **Rajasthan** & **Telangana** readiness before any data download begins | Delete benchmark doc & YAML |

- **Stage 4 Validation Report:** `docs/STAGE4_VALIDATION_REPORT.md` (CRS benchmark results, MAR/SWH validation protocol review, 2nd-state selection dossier).
- **Approval Gate 4:** Mitali & ChatGPT explicitly choose whether to authorize Stage 5 (`v3` UI integration) and/or separately authorize any deferred items (e.g., `v3` cutover, Karnataka onboarding, external dataset acquisition).

---

### STAGE 5 — Opt-In `v3` Dashboard & Field Dossier Integration (Gated Behind Stages 1–4)

**Goal:** Expose Stage 2 (`CGWB vs GSDA` separated trends + conflict classes) and Stage 3 (`v3` experiments + Dirichlet Rank CI vs Evidence Confidence) cleanly in `app.py` while keeping Phase 4 baseline views intact and never auto-downgrading the 8 MAR conflict basins.

| Change ID | Sequence | Files Affected | Data Dependencies | Backup / Versioning Strategy | Automated Tests (`pytest`) | Measurable Acceptance Criteria | Rollback Strategy |
|---|---|---|---|---|---|---|---|
| **S5.1** `app.py` Dual-Agency & Uncertainty Cards + Experimental `v3` Drawer | 1 | Modify: `app.py` | `data/processed/v3/*.csv` (with graceful fallback if `v3` absent!) | Keep `app_backup_before_decision_support.py` & git tag; all Phase 4 baseline columns remain primary default | `tests/test_stage5_dashboard_v3.py` (`AppTest` across all 5 workspaces + graceful degradation without `v3` + separate Confidence vs Rank CI rendering) | All 5 workspaces render cleanly; GW tab shows CGWB & GSDA separately with conflict label; Rank CI clearly distinguished from Evidence Confidence | `git checkout app.py` |
| **S5.2** Reconcile DPR Template & Field Checklist Metadata | 2 | Modify: `scripts/generate_dpr_screening_sheets.py` (optional `--include-v3` flag preserving default 87 sheets) | `S2.1` + `S3.2` outputs | Default invocation preserves exact 87 sheets; `--include-v3` appends dual-agency & conflict notes | Verify 87 sheets retain `0` currency fabrication, corrected unit labels, and accurate `taluka`/`district` context | 100% pass across all existing 56+ tests plus new Stage 1–5 tests | `git checkout` script & `reports/dpr_screening_sheets/` |

- **Stage 5 Validation Report:** `docs/STAGE5_VALIDATION_REPORT.md` (Full `pytest -v`, `AppTest` workspace logs, live Streamlit `/_stcore/health` check, SHA-256 baseline lock verification).
- **Approval Gate 5:** Final acceptance sign-off.

---

## 5. Summary Gate Checklist Before Stage 1 Begins

1. Confirm Stage 1 (`S1.1–S1.4`: Provenance registry, `cm/hr` unit fix, portable paths, test bugfix, `docs/20` reconciliation) is authorized to start.
2. Confirm Stages 2–5 will each pause at their respective Validation Reports (`STAGE2`–`STAGE5`) for explicit sign-off before proceeding.
3. Confirm all **Out-of-Scope / Deferred** items (threshold enforcement, MAR conflict downgrades, external API/GSI/MOD16 ingestion, 2nd-state execution) remain paused until their prerequisite evidence gates and stakeholder decisions are resolved.

**STOPPING HERE.** Awaiting explicit authorization from Mitali and ChatGPT to begin **Stage 1**.
