# JalDrishti-AI: Documentation Catalog

This directory contains the complete, chronological engineering, audit, research, and release documentation for **JalDrishti-AI**—an India-wide watershed prioritization and water-conservation decision-support framework validated first in **Maharashtra (Pilot 1)** and architected to scale across other Indian states for **full All-India coverage**.

---

## 1. Phase 2 Research, Audits & Master Roadmap (`docs/phase2_research/`)

| Document | Scope & Purpose |
| :--- | :--- |
| [`phase2_research/10_JalDrishti_Phase2_Final_Approved_Scope_and_Implementation_Specification.md`](./phase2_research/10_JalDrishti_Phase2_Final_Approved_Scope_and_Implementation_Specification.md) | **Master Approved Stage 1–5 Blueprint**: locked governance invariants, `v3` parallel isolation, tests, acceptance criteria, and rollback rules. |
| [`phase2_research/09_Phase2B_Scientific_Clarifications_and_Decision_Memo.md`](./phase2_research/09_Phase2B_Scientific_Clarifications_and_Decision_Memo.md) | GSDA exclusion waterfall (`3,761` vs `329`), CGWB–GSDA `rho=0.1493` root-cause, VIF ablations, MAR/SWH threshold references, `EPSG:32643` vs `7755` vs India Albers CRS verdict, Karnataka vs Rajasthan vs Telangana 2nd-state matrix, and `docs/20` reconciliation matrix. |
| [`phase2_research/00_JalDrishti_Phase2_Main_Research_Report.md`](./phase2_research/00_JalDrishti_Phase2_Main_Research_Report.md) | Consolidated Phase 2 scientific synthesis. |
| [`phase2_research/01_Existing_Project_Audit.md`](./phase2_research/01_Existing_Project_Audit.md) | Full end-to-end audit of baseline code, scripts, and data. |
| [`phase2_research/02_Authoritative_Data_Source_Expansion_and_Feasibility.md`](./phase2_research/02_Authoritative_Data_Source_Expansion_and_Feasibility.md) | Feasibility review of NWIC, CGWB quality, GSI Bhukosh, MOD16, ERA5-Land, IN-GRES, Water Bodies Census. |
| [`phase2_research/03_Independent_Scientific_Validation_Report.md`](./phase2_research/03_Independent_Scientific_Validation_Report.md) | Independent MCDA sensitivity, VIF/redundancy, and groundwater trend checks. |
| [`phase2_research/04_MAR_SWH_Intervention_Validation_Report.md`](./phase2_research/04_MAR_SWH_Intervention_Validation_Report.md) | Scientific review of MAR/SWH structural & hydrogeological suitability gates. |
| [`phase2_research/05_India_Wide_Scalability_Proposal.md`](./phase2_research/05_India_Wide_Scalability_Proposal.md) | National-vs-state decoupled architecture for All-India scaling. |
| [`phase2_research/06_Prioritized_Implementation_Roadmap.md`](./phase2_research/06_Prioritized_Implementation_Roadmap.md) & [`08_Executive_Presentation.md`](./phase2_research/08_Executive_Presentation.md) | Staged execution roadmap & executive overview. |
| [`phase2_research/07_Research_Evidence_Register.md`](./phase2_research/07_Research_Evidence_Register.md) | Claim-by-claim citation and dataset evidence register (`SRC-01`–`SRC-30`). |
| [`phase2_research/JalDrishti_Credibility_and_UI_Implementation_Plan.md`](./phase2_research/JalDrishti_Credibility_and_UI_Implementation_Plan.md) | Approved Phase 1 Explainability & 5-Workspace UI overhaul specification. |
| [`phase2_research/JalDrishti_Report_Audit.md`](./phase2_research/JalDrishti_Report_Audit.md) | Independent audit of academic project reports against code & data. |

---

## 2. Stage 1 & Stage 2 Execution Reports & Changelogs (`docs/`)

| Report | Scope |
| :--- | :--- |
| [`CHANGELOG_PHASE2_STAGES1_2.md`](./CHANGELOG_PHASE2_STAGES1_2.md) | Full branch changelog covering Phase 1 Overhaul, Stage 1, and Stage 2. |
| [`STAGE1_VALIDATION_REPORT.md`](./STAGE1_VALIDATION_REPORT.md) | Provenance registry (`config/data_sources_registry.yaml`), `cm/hr` unit fix, portable paths, test bugfix, and doc reconciliation (`61 passed`). |
| [`STAGE1_NUMERICAL_PRESERVATION_AUDIT.md`](./STAGE1_NUMERICAL_PRESERVATION_AUDIT.md) | Full-precision S2 score preservation audit (`round2 = 0.0` vs Phase 4; `0.01` 4-dec rounding explanation) and `4/4` locked SHA-256 verification. |
| [`STAGE2_VALIDATION_REPORT.md`](./STAGE2_VALIDATION_REPORT.md) | `v3` GSDA `3,761`-well trend recovery, `4,090` GSDA + `1,936` CGWB coverage, 4 conflict classes, and 12 MAR Cat A breakdown (`65 passed`). |
| [`STAGE2_SCIENTIFIC_CLARIFICATION_AUDIT.md`](./STAGE2_SCIENTIFIC_CLARIFICATION_AUDIT.md) | 4-class conflict architecture audit, `4081090230` estimand analysis, and Pre-Monsoon Sen CI vs Seasonal Kendall compatibility. |
| [`STAGE2_SEASONAL_KENDALL_VALIDATION.md`](./STAGE2_SEASONAL_KENDALL_VALIDATION.md) | Standalone Hirsch & Slack (1984) covariance-adjusted Seasonal Kendall validation vs unadjusted 1982 estimator (`68 passed`). |

---

## 3. Core Pipeline & Historical Project Documentation (`01`–`23`)

| # / File | Scope & Purpose |
| :-: | :--- |
| **01–06** | [`01_project_overview.md`](./01_project_overview.md) – [`06_stakeholders_and_ai_handoff.md`](./06_stakeholders_and_ai_handoff.md): Initial project framing, MCDA design concepts, data catalog, and stakeholder handoff. |
| **07–09** | [`07_continued_analysis_and_village_integration.md`](./07_continued_analysis_and_village_integration.md), [`08_project_audit_report.md`](./08_project_audit_report.md), [`08_audit_action_plan.md`](./08_audit_action_plan.md), [`09_soil_terrain_unblocking_report.md`](./09_soil_terrain_unblocking_report.md): Baseline GIS/ML audit and GEE soil/terrain pipeline repair. |
| **10–12** | [`10_MCDA_INDICATOR_DESIGN.md`](./10_MCDA_INDICATOR_DESIGN.md), [`10_PROCESSING_MILESTONE_REPORT.md`](./10_PROCESSING_MILESTONE_REPORT.md), [`11_MCDA_SENSITIVITY_AND_STABILITY_REPORT.md`](./11_MCDA_SENSITIVITY_AND_STABILITY_REPORT.md), [`12_CONSENSUS_RANKING_AUDIT.md`](./12_CONSENSUS_RANKING_AUDIT.md), [`12_INDEPENDENT_VALIDATION_DATA_PLAN.md`](./12_INDEPENDENT_VALIDATION_DATA_PLAN.md), [`MCDA_SENSITIVITY_REPORT.md`](./MCDA_SENSITIVITY_REPORT.md): Village-to-basin processing, MCDA formulation, and consensus tiers. |
| **13–15** | [`13_GROUNDWATER_DATA_ACQUISITION_GUIDE.md`](./13_GROUNDWATER_DATA_ACQUISITION_GUIDE.md), [`13_PHASE5_VALIDATION_READINESS_REPORT.md`](./13_PHASE5_VALIDATION_READINESS_REPORT.md), [`14_GROUNDWATER_DATA_PROVENANCE_LOG.md`](./14_GROUNDWATER_DATA_PROVENANCE_LOG.md), [`14_PHASE6_GROUNDWATER_EVALUATION_REPORT.md`](./14_PHASE6_GROUNDWATER_EVALUATION_REPORT.md), [`15_PHASE7_DATA_PROVENANCE_AND_COVERAGE.md`](./15_PHASE7_DATA_PROVENANCE_AND_COVERAGE.md), [`15_PHASE7_MULTI_EVIDENCE_REPORT.md`](./15_PHASE7_MULTI_EVIDENCE_REPORT.md): CGWB harmonization, empirical validation, and MAR/SWH triangulation. |
| **16–19** | [`16_PHASE8_CHANGELOG.md`](./16_PHASE8_CHANGELOG.md), [`16_PHASE8_SCIENTIFIC_AUDIT_REPORT.md`](./16_PHASE8_SCIENTIFIC_AUDIT_REPORT.md), [`17_DASHBOARD_USER_GUIDE.md`](./17_DASHBOARD_USER_GUIDE.md), [`18_PHASE9_FINAL_AUDIT_REPORT.md`](./18_PHASE9_FINAL_AUDIT_REPORT.md), [`19_PHASE10_RELEASE_READINESS_REPORT.md`](./19_PHASE10_RELEASE_READINESS_REPORT.md): Scientific audits, user guide, and Stage 1 inline errata. |
| **20–23** | [`20_FINAL_PROJECT_REPORT.md`](./20_FINAL_PROJECT_REPORT.md) (`v1.1-reconciled`), [`21_PROJECT_DEMONSTRATION_SCRIPT.md`](./21_PROJECT_DEMONSTRATION_SCRIPT.md), [`22_FINAL_PRESENTATION_OUTLINE.md`](./22_FINAL_PRESENTATION_OUTLINE.md), [`23_SUBMISSION_READINESS_CHECKLIST.md`](./23_SUBMISSION_READINESS_CHECKLIST.md): Academic submission reports & demo scripts. |
| **Quality / Pub** | [`VILLAGE_DATA_QUALITY_REPORT.md`](./VILLAGE_DATA_QUALITY_REPORT.md), [`WATERSHED_DATA_QUALITY_REPORT.md`](./WATERSHED_DATA_QUALITY_REPORT.md), [`GITHUB_PUBLICATION_REPORT.md`](./GITHUB_PUBLICATION_REPORT.md). |
