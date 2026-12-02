# JalDrishti-AI — Branch Changelog (`main` $\rightarrow$ Phase 1 Overhaul + Stage 1 + Stage 2)

**Branch Summary:** Documents all code, data, test, and scientific audit changes implemented since `03fb9d1` (`main`) up through **Approval Gate 2** of Phase 2.  
**Governance Status:** Stages 1 and 2 implemented and audited; Stages 3–5 NOT started. All four Phase 3/4 SHA-256 baseline assets (`BASE-01`–`BASE-04`) remain **100% immutable**.

---

## 1. Phase 1 Overhaul — Mathematical Explainability & 5-Workspace UI Refactor

- **Mathematical Decomposition & Proof Ledger:**
  - Added [`src/jaldrishti/explainability_engine.py`](../src/jaldrishti/explainability_engine.py) & [`scripts/build_explainability_ledger.py`](../scripts/build_explainability_ledger.py) generating [`data/processed/jaldrishti_catchment_proof_ledger.csv`](../data/processed/jaldrishti_catchment_proof_ledger.csv) (`518 x 66`).
  - Reconstructs S2 AHP (`0.35, 0.30, 0.20, 0.15`; `CR = 0.0015`) into 4 pillar scores and 13 indicator contributions, plus MAR/SWH rule-gate traces, groundwater reliability labels, consensus verdicts, and boundary coverage flags.
  - Added [`data/processed/jaldrishti_catchment_geographic_names.csv`](../data/processed/jaldrishti_catchment_geographic_names.csv) (`518 x 6`) for human-readable district/taluka/primary-village identification.
- **5-Workspace Streamlit Dashboard (`app.py` & `.streamlit/config.toml`):**
  - Refactored [`app.py`](../app.py) into 5 aligned workspaces (`Overview`, `Priority Map`, `District View`, `Compare`, `All Results & Dossiers`) with clean container hierarchy, tabbed `Priority Map` proof inspector, and MRSAC zero-fabrication notices preserved (original preserved in `app_backup_before_decision_support.py`).
- **Verification Tests Added:** [`tests/test_explainability_proof.py`](../tests/test_explainability_proof.py) (`5` tests).
- **Academic & Presentation Assets Included:** `reports/JALDRISHTI_AI_ACADEMIC_PROJECT_REPORT.docx`, `reports/JALDRISHTI_BMU_MAJOR_PROJECT_REPORT.{md,html}`, `reports/docx_figures/`, `reports/screenshots/`, `scripts/build_academic_report_docx.py`, `scripts/generate_all_report_figures.py`, `scripts/fix_style_table.py`, `reports/generate_html_report.py`.

---

## 2. Stage 1 (`S1.1`–`S1.4`) — Provenance Registry, Unit Fix, Portable Paths & Doc Reconciliation

- **`S1.1` Data Source Registry & Checksum Verifier:**
  - Added [`config/data_sources_registry.yaml`](../config/data_sources_registry.yaml) and [`src/jaldrishti/provenance.py`](../src/jaldrishti/provenance.py) verifying SHA-256 digests and sizes across `39` assets (`4` locked Phase 3/4 baselines, `14` raw sources, `21` processed datasets).
- **`S1.2` Dimensionless Soil Permeability Index Unit Correction:**
  - Removed erroneous `"cm/hr"` unit labels from dimensionless `village_infiltration_proxy` (`(Sand + 0.5*Silt)/(Clay + 1.0)`) in `src/jaldrishti/explainability_engine.py`, `app.py`, `scripts/generate_dpr_screening_sheets.py`, `reports/dpr_screening_sheets/DPR_SCREENING_TEMPLATE.md`, regenerated `jaldrishti_catchment_proof_ledger.csv` (`+72` bytes purely from 12 `mar_gate_trace` strings), and regenerated all `87` DPR dossiers (`reports/dpr_screening_sheets/`). Zero numeric MCDA/ranking changes.
- **`S1.3` Portable Paths & Test Bugfix:**
  - Replaced hardcoded user profile `WORKSPACE` paths in `scripts/build_village_integrated_indicators.py` and `scripts/verify_watershed_indicators_v2.py` (fixing table `Threshold` column mapping), and fixed the short-circuiting boolean assertion in `tests/test_dashboard_integration.py:107`.
- **`S1.4` Documentation Reconciliation & Erratum Preservation:**
  - Reconciled `docs/20_FINAL_PROJECT_REPORT.md` (`v1.1-reconciled`), `docs/19_PHASE10_RELEASE_READINESS_REPORT.md`, `docs/16_PHASE8_SCIENTIFIC_AUDIT_REPORT.md`, and `docs/18_PHASE9_FINAL_AUDIT_REPORT.md` (with explicit inline erratum notes preserving superseded historical statements).
- **Stage 1 Tests & Reports:**
  - [`tests/test_stage1_provenance.py`](../tests/test_stage1_provenance.py) (`4` tests)
  - [`docs/STAGE1_VALIDATION_REPORT.md`](STAGE1_VALIDATION_REPORT.md)
  - [`docs/STAGE1_NUMERICAL_PRESERVATION_AUDIT.md`](STAGE1_NUMERICAL_PRESERVATION_AUDIT.md)

---

## 3. Stage 2 (`S2.1`–`S2.2`) — Isolated `v3` Agency-Stratified Groundwater Recovery & Statistical Audits

- **`S2.1`–`S2.2` Agency-Stratified Engine & `v3` Ledgers:**
  - Added [`src/jaldrishti/gw_validation_v3.py`](../src/jaldrishti/gw_validation_v3.py) and [`scripts/run_gw_validation_v3.py`](../scripts/run_gw_validation_v3.py).
  - Recovered **`3,761`** eligible GSDA pre-monsoon trend wells (`>= 5` May/Jun years in `2015–2024`) from `4,571` raw wells while retaining all **`4,090`** in-basin GSDA wells (`329` short-record wells kept in coverage) and **`1,936`** CGWB wells (`6,026` total coverage; valid trend basins increased to **`456 / 518`, `88.03%`**).
  - Kept CGWB (`2015–2023`, `Observation_Well`) and GSDA (`2015–2024`, `Dug Well`, `Unconfined`) strictly separate (`AGENCY_STRATIFIED_NO_BLIND_AVERAGING`), added Theil-Sen 95% CIs, Seasonal Kendall statistics, May-only vs May+June concordance sensitivity, and 4 conflict classes (`193` `SINGLE_WELL_OR_SPARSE`, `164` `CONCORDANT_NON_DEPLETING`, `87` `AGENCY_DEPTH_CONFLICT`, `12` `CONCORDANT_DEPLETING`) plus separate monitoring status (`62` `UNMONITORED_OR_NO_TREND`). Zero auto-downgrade of any of the `12` Phase 7 MAR Category A basins (`8` flagged with `mar_conflict_flag = True`).
  - Outputs isolated strictly in [`data/processed/v3/`](../data/processed/v3/): `jaldrishti_gw_agency_stratified_v3.csv` (`518 x 53`) and `gw_station_exclusion_ledger_v3.csv` (`6,507 x 25`).
- **Experimental Hirsch & Slack (1984) Seasonal Kendall Covariance Validation:**
  - Added [`src/jaldrishti/seasonal_kendall_cov_audit.py`](../src/jaldrishti/seasonal_kendall_cov_audit.py) and generated [`data/processed/v3/experimental_sk_covariance_sensitivity_v3.csv`](../data/processed/v3/experimental_sk_covariance_sensitivity_v3.csv) (`804 x 17`) quantifying intra-year seasonal dependence (`CGWB median VIF = 1.481`, `GSDA median VIF = 1.994`; `47` CGWB and `124` GSDA basins shift `sig -> non-sig` at $p < 0.05$) without altering Stage 2 CSVs.
- **Stage 2 Tests & Audit Reports:**
  - [`tests/test_stage2_gw_v3.py`](../tests/test_stage2_gw_v3.py) (`4` tests)
  - [`tests/test_stage2_sk_covariance_audit.py`](../tests/test_stage2_sk_covariance_audit.py) (`3` tests)
  - [`docs/STAGE2_VALIDATION_REPORT.md`](STAGE2_VALIDATION_REPORT.md)
  - [`docs/STAGE2_SCIENTIFIC_CLARIFICATION_AUDIT.md`](STAGE2_SCIENTIFIC_CLARIFICATION_AUDIT.md)
  - [`docs/STAGE2_SEASONAL_KENDALL_VALIDATION.md`](STAGE2_SEASONAL_KENDALL_VALIDATION.md)

- **Branch Reference Archive & Indexes Added:**
  - Copied all `13` Phase 1/2/2B research reports, evidence registers, and approved Stage 1–5 specifications into [`docs/phase2_research/`](phase2_research/) (`00`–`10`, `JalDrishti_Credibility_and_UI_Implementation_Plan.md`, `JalDrishti_Report_Audit.md`).
  - Updated [`README.md`](../README.md) and [`docs/README.md`](README.md) to reflect the All-India $\rightarrow$ Maharashtra Pilot $\rightarrow$ Stage 4 Multi-State $\rightarrow$ Full India Coverage flow, `68` passing tests, and Stage 1–2 `v3` deliverables.

---

## 4. Protected Baseline Verification

All four Phase 3/4 SHA-256 baseline assets remain unchanged (`4/4 PASS`):
- `data/processed/jaldrishti_mcda_scenario_rankings.csv`: `692b7dc9b7d56e5a964a452348c3086906f0e1d1630e26a6761306a2f875e982`
- `data/processed/jaldrishti_consensus_priority_audit.csv`: `85bece275a30aca3fd7aca0d81ef226179e6bb702f96a95b81e3f76669696ccb`
- `data/processed/jaldrishti_watersheds_with_village_indicators_v2.csv`: `93585556df7f91825e1efe4664d224e3fc2a4c437317e815efa8c6f9b01a4843`
- `data/processed/jaldrishti_scored_watersheds.shp`: `b600ca7cf8decf872b11cdcc2bb947c6ea9c7748bd2451d90c4b268f0339e372`
