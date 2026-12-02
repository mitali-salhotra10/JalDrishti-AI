# JalDrishti-AI: India-Wide Geospatial Watershed Prioritisation & Decision Support System

[![Python 3.10+](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![GeoPandas](https://img.shields.io/badge/GIS-GeoPandas%20%7C%20Shapely-green.svg)](https://geopandas.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit%201.66-red.svg)](https://streamlit.io/)
[![Pytest](https://img.shields.io/badge/Tests-68%20Passing-brightgreen.svg)](https://docs.pytest.org/)
[![License: CC-BY-4.0](https://img.shields.io/badge/License-CC--BY--4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

**JalDrishti-AI** is an open-source, scientifically validated geospatial decision-support framework designed as a scalable **India-wide watershed prioritization and MAR/SWH planning system**, validated end-to-end on **Maharashtra (Pilot 1: 518 HydroATLAS Level 8 catchments & 44,468 villages)** before transitioning to **Karnataka and other Indian states for full national coverage**.

The platform bridges macro-scale hydrological basin intelligence with micro-scale village land-use, rainfall, terrain, and soil physics using area-weighted geospatial aggregation (`EPSG:32643` for Maharashtra), multi-scenario Multi-Criteria Decision Analysis (MCDA), empirical ground-truth triangulation against **6,026 in-basin government monitoring wells** (`1,936` CGWB + `4,090` GSDA), full mathematical explainability (`518 x 66` proof ledger), and deterministic preliminary Detailed Project Report (DPR) screening dossiers.

---

> [!IMPORTANT]
> **STATUTORY PLANNING & SCIENTIFIC SCREENING NOTICE**:
> 1. **Screening Tool Only**: JalDrishti-AI outputs, priority tiers, and Category A designations represent **macro-scale preliminary screening targets for field hydrogeological appraisal**, NOT approved Detailed Project Reports (DPRs), administrative financial sanctions, or civil engineering construction specifications.
> 2. **Groundwater Trend Sign Convention**: Groundwater levels are measured as **depth to water table below ground level (m bgl)**. A positive slope ($\beta > 0\text{ m/yr}$) designates increasing depth below ground level (**water table depletion**); a negative slope ($\beta < 0\text{ m/yr}$) designates decreasing depth (**water table recovery**).
> 3. **Non-Conflation of Interventions**: Managed Aquifer Recharge (MAR) and Surface Water Harvesting (SWH) are governed by distinct hydrogeological principles and evaluated independently. Unlined SWH impoundments rely on surface clay retention to prevent seepage, whereas permeable MAR requires infiltration capacity or subsurface recharge shafts/borewells where vertisol clays cap the surface.
> 4. **Absent Inventory $\ne$ Zero Infrastructure**: The Maharashtra Remote Sensing Applications Centre (MRSAC) Jalyukt Shivar conservation structure inventory remains protected by state intranet authentication (`mrsac.maharashtra.gov.in/jalyukt/`). Unrecorded digital records are **never equated to zero physical structures on the ground**. Category B (maintenance only) is unassigned across all 518 catchments pending verified digital access.

---

## India-Wide Evolution & Implementation Flow

JalDrishti-AI follows a four-tier national scaling architecture rather than blindly forcing single-state assumptions across India's diverse aquifers:

1. **National Spatial & EO Backbone (All-India):** Built on datasets spanning all Indian states—WWF HydroATLAS Level 8 catchments (`~4,500+` basins across India), SHRUG/LGD national village boundaries, CHIRPS / IMD rainfall, ISRIC SoilGrids 250m, SRTM/GLO-30 DEM, ESA WorldCover 10m, and CGWB / India-WRIS groundwater networks.
2. **State Pilot 1 — Maharashtra (Current Verified Implementation):**
   - **Phases 1–10 Baseline (Immutable SHA-256 Locks):** Area-weighted overlay (`44,468` villages $\rightarrow$ `518` Level 8 basins), 4-pillar/13-indicator AHP MCDA across `7` scenarios (`S1`–`S7`), 5-scenario consensus tiers (`76` Tier 1, `109` Tier 2, `333` Tier 3), decoupled MAR (`12` Cat A) vs SWH (`75` Cat A, `1` Cat D: `4080031450`), and `87` deterministic DPR dossiers.
   - **Phase 1 Overhaul:** Per-catchment `518 x 66` explainability ledger (`src/jaldrishti/explainability_engine.py`) + 5-workspace Streamlit UI (`app.py`).
   - **Stage 1 (`S1.1`–`S1.4`, Approved):** Data source registry (`config/data_sources_registry.yaml`, `39/39` SHA-256 verified), dimensionless Soil Permeability Index label fix (`"cm/hr"` removed), portable paths, and full documentation reconciliation (`docs/20_FINAL_PROJECT_REPORT.md` `v1.1-reconciled`).
   - **Stage 2 (`S2.1`–`S2.2` + Statistical Validation, Currently at Approval Gate 2):** Isolated `data/processed/v3/` pipeline recovering **`3,761`** GSDA pre-monsoon trend wells while retaining all **`4,090`** GSDA + **`1,936`** CGWB stations in monitoring coverage (`456/518` basins = `88.03%`), 4 conflict classes (`SINGLE_WELL_OR_SPARSE`: `193`, `CONCORDANT_NON_DEPLETING`: `164`, `AGENCY_DEPTH_CONFLICT`: `87`, `CONCORDANT_DEPLETING`: `12`) + `UNMONITORED_OR_NO_TREND` (`62`), zero MAR auto-downgrades, and standalone Hirsch–Slack (1984) Seasonal Kendall covariance sensitivity (`src/jaldrishti/seasonal_kendall_cov_audit.py`).
3. **Multi-State Expansion Bridge (Stage 3–4 Roadmap, Planned):** Stage 3 experimental CRITIC/VIF ablation & Dirichlet rank uncertainty (`v3`), followed by Stage 4 national Equal-Area CRS benchmarking (`India Albers Equal-Area Conic`, avoiding `+10.43%` UTM 43N distortion in Northeast India), hydro-zone MAR/SWH standards, and 2nd-state onboarding comparison (**Karnataka** preferred $\rightarrow$ **Rajasthan** $\rightarrow$ **Telangana**).
4. **Full All-India Coverage:** Decoupled national backbone paired with per-state and per-hydrogeological-zone calibration profiles (Deccan Basalt, Indo-Gangetic Alluvium, Peninsular Crystalline Shield, Arid Rajasthan, Himalayan Springsheds, Coastal Plains).

---

## Verified Pilot 1 (Maharashtra) Datasets & Processing

| Asset / Dataset | Source Agency | Spatial / Temporal Coverage | Verified Records |
|:---|:---|:---|:---|
| **HydroATLAS Level 8** | WWF / HydroSHEDS v1.0 | 518 Basins intersecting Maharashtra (`0.4–5,224.1 km²`) | Baseline polygon backbone |
| **ISRIC SoilGrids 250m** | ISRIC World Soil Info | 250m static (`0–5 cm` Sand, Clay, Silt `g/kg`, SOC `dg/kg`) | `44,468` villages |
| **NASA SRTM GL1 DEM** | NASA / USGS | 30m static elevation (`m`) & slope (`deg`) | `44,468` villages |
| **CHIRPS Daily Rainfall** | Climate Hazards Center | `0.05°` (`~5.5 km`), `2001–2025` | `44,468` villages (`149 MB`, local raw excluded from Git by size limit) |
| **ESA WorldCover** | European Space Agency | 10m (`2021`) Cropland, Tree cover, Built-up, Bare ground | `44,468` villages |
| **CGWB Ground Water** | Central Ground Water Board | `1,936` harmonized `Observation_Well` stations (`2015–2023`) | `43,752` harmonized rows |
| **GSDA Ground Water** | Maharashtra GSDA / India-WRIS | `4,571` raw / `4,090` in-basin `Dug Well` stations (`1970–2025`; `2015–2024` trend window) | `636,605` raw rows (`3,761` trend-eligible in `v3`) |

- **Soil Texture Mass Conservation:** $\left|(\text{Sand}_j + \text{Clay}_j + \text{Silt}_j) - 1,000\right| \le 1.0\text{ g/kg}$ verified across all 518 catchments.
- **Dimensionless Soil Permeability Index (`village_infiltration_proxy`):** $(\text{Sand} + 0.5\cdot\text{Silt})/(\text{Clay} + 1.0)$ (dimensionless texture ratio, not a `cm/hr` Saxton–Rawls $K_{\text{sat}}$ value).

---

## Multi-Criteria Decision Analysis (MCDA) & Consensus Methodology

Four weighted pillars (`13` indicators) evaluated across seven sensitivity scenarios (`src/jaldrishti/mcda_sensitivity_engine.py`):
- **$S_1$: Equal Pillars** $(0.25, 0.25, 0.25, 0.25)$
- **$S_2$: AHP Expert** $(0.35, 0.30, 0.20, 0.15)$ (`CR = 0.0015 < 0.10`)
- **$S_3$: Shannon Entropy** (empirical dispersion contrast weights across the 13 indicators)
- **$S_4$: Managed Aquifer Recharge (MAR)** $(0.30, 0.20, 0.15, 0.35)$ (`sand` benefit, `clay` cost)
- **$S_5$: Surface Water Harvesting (SWH)** $(0.20, 0.25, 0.35, 0.20)$ (`clay` benefit, runoff & slope focus)
- **$S_6$: Robust Core (Ex-Border)** $(0.35, 0.30, 0.20, 0.15)$ evaluated on the `402` interior basins ($\ge 90\%$ village coverage)
- **$S_7$: Winsorized AHP** $(0.35, 0.30, 0.20, 0.15)$ with `1st–99th` percentile winsorization

Consensus classification across the **five planning scenarios** ($S_1, S_2, S_4, S_5, S_7$) in `src/jaldrishti/consensus_audit_engine.py`:
- **Consensus Tier 1 (`76` basins, `14.67%`):** Top-20% ($\text{Rank} \le 104$) in $\ge 4/5$ scenarios **AND** median planning rank $\le 104$.
- **Consensus Tier 2 (`109` basins, `21.04%`):** Top-20% in $\ge 2/5$ scenarios **OR** median planning rank $\le 180$.
- **Consensus Tier 3 (`333` basins, `64.29%`):** Remainder.

Within Consensus Tier 1 (`N = 76`), Phase 7 (`scripts/triangulate_groundwater_and_infrastructure.py`) partitions:
- **MAR:** **12** Category A ($\text{cov} \ge 50\%, \ge 2\text{ wells}, \beta > 0$), **56** Category C (mixed/non-depleting trend $\beta \le 0$), **8** Category D ($<2$ wells or $<50\%$ coverage), **0** Category B.
- **SWH:** **75** Category A ($\text{cov} \ge 50\%$, independent of GW trend), **1** Category D (`HYBAS_ID 4080031450`, `3.54%` partial border coverage $<50\%$), **0** Category B.

---

## Interactive Geospatial Dashboard & DPR Screening Engine

The Streamlit dashboard ([`app.py`](app.py)) provides **five structured workspaces** backed by `data/processed/jaldrishti_catchment_proof_ledger.csv`:
1. **Overview:** Statewide priority & intervention KPIs, MRSAC zero-fabrication notice, and top basin summaries.
2. **Priority Map:** Interactive Folium OpenStreetMap choropleth paired with a **4-tab Proof Inspector** (Score Proof, GW Evidence & Reliability, MAR/SWH Gate Traces, Data Provenance).
3. **District View:** District-filtered rankings, well density breakdowns, and priority distributions.
4. **Compare:** Side-by-side 2-to-5 catchment benchmarking table and multi-pillar comparison charts.
5. **All Results & Dossiers:** Filterable 518-basin table, CSV export, and one-click download of the `87` standardized DPR screening dossiers (`reports/dpr_screening_sheets/`).

---

## Quick Start & Verification

```powershell
# Install runtime dependencies
pip install -r requirements-dashboard.txt

# Launch Streamlit Decision Support Dashboard
streamlit run app.py

# Execute complete automated test suite (68 tests across 11 modules)
python -m pytest tests/ -v

# Run Stage 2 v3 agency-stratified groundwater recovery pipeline
python scripts/run_gw_validation_v3.py
```

---

## Reproducibility & Protected Baseline Integrity

The four SHA-256-locked Phase 3/4 baseline assets remain **100% immutable** across Stages 1 and 2 (`jaldrishti.provenance.verify_locked_baselines()`):

| Dataset / Asset File | Scope | Rows | Cols | Pinned SHA-256 Checksum |
|:---|:---|:---:|:---:|:---|
| `data/processed/jaldrishti_mcda_scenario_rankings.csv` | **Phase 4 Baseline** | 518 | 23 | `692b7dc9b7d56e5a964a452348c3086906f0e1d1630e26a6761306a2f875e982` |
| `data/processed/jaldrishti_consensus_priority_audit.csv` | **Phase 5 Baseline** | 518 | 46 | `85bece275a30aca3fd7aca0d81ef226179e6bb702f96a95b81e3f76669696ccb` |
| `data/processed/jaldrishti_watersheds_with_village_indicators_v2.csv` | **Phase 3 Baseline** | 518 | 46 | `93585556df7f91825e1efe4664d224e3fc2a4c437317e815efa8c6f9b01a4843` |
| `data/processed/jaldrishti_scored_watersheds.shp` | **Phase 2 Baseline** | 518 | — | `b600ca7cf8decf872b11cdcc2bb947c6ea9c7748bd2451d90c4b268f0339e372` |

---

## Repository Structure

```
JalDrishti/
├── app.py                                   # 5-workspace Streamlit decision support dashboard
├── config/
│   └── data_sources_registry.yaml           # Verified SHA-256 provenance registry (39 assets)
├── src/jaldrishti/
│   ├── spatial_aggregation.py               # Area-weighted village-to-basin overlay (EPSG:32643)
│   ├── mcda_framework.py & mcda_sensitivity_engine.py # 7-scenario AHP MCDA engine
│   ├── consensus_audit_engine.py            # 5-scenario consensus classification
│   ├── explainability_engine.py             # 518x66 score decomposition & gate-trace engine
│   ├── provenance.py                        # Dynamic root resolution & SHA-256 verification
│   ├── gw_validation_v3.py                  # Stage 2 v3 agency-stratified GW & conflict ledger
│   └── seasonal_kendall_cov_audit.py        # Standalone Hirsch & Slack (1984) SK validation
├── data/processed/
│   ├── jaldrishti_catchment_proof_ledger.csv # 518x66 explainability proof ledger
│   └── v3/                                  # Isolated Stage 2 v3 groundwater & audit CSVs
├── docs/                                    # Complete docs catalog (see docs/README.md)
│   ├── phase2_research/                     # Phase 2/2B research reports & approved spec (00-10)
│   ├── CHANGELOG_PHASE2_STAGES1_2.md        # Master branch change summary
│   ├── STAGE1_VALIDATION_REPORT.md & STAGE1_NUMERICAL_PRESERVATION_AUDIT.md
│   └── STAGE2_VALIDATION_REPORT.md, STAGE2_SCIENTIFIC_CLARIFICATION_AUDIT.md & STAGE2_SEASONAL_KENDALL_VALIDATION.md
├── reports/                                 # Academic DOCX/HTML/MD reports & 87 DPR dossiers
├── scripts/                                 # Processing, triangulation, explainability & v3 runners
└── tests/                                   # Automated test suite (68 passing tests, 11 modules)
```

---

## License & Attribution

- **Software Code**: MIT License.
- **Scientific Documentation & Reports**: [Creative Commons Attribution 4.0 International (CC-BY-4.0)](https://creativecommons.org/licenses/by/4.0/).
- **Data Attribution**: HydroSHEDS / HydroATLAS (© WWF, 2019), ISRIC SoilGrids 250m (© ISRIC, 2020), CHIRPS (UCSB CHC), NASA SRTM GL1, CGWB & GSDA (Govt. of Maharashtra).
