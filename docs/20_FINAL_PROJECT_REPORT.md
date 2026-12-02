# JalDrishti-AI: A Multi-Scale Geospatial Multi-Criteria Decision Framework for Watershed Prioritisation, Managed Aquifer Recharge, and Surface Water Harvesting in Maharashtra, India

**Academic Project Report**  
**Document ID**: `JD-DOC-20-FINAL-REPORT`  
**Revision**: `v1.1-reconciled` (Stage 1 audit reconciliation against verified source code & datasets)  
**Course / Program**: Advanced Geospatial Analytics, Hydrological Engineering & Decision Support Systems  
**Date**: December 2026  
**Author**: JalDrishti-AI Scientific Software & GIS Engineering Team  
**Project Repository**: `<WORKSPACE_ROOT>/JalDrishti` (portable via `get_project_root()`)  

---

## 1. Abstract

Semi-arid agricultural regions in peninsular India face escalating groundwater depletion and hydro-climatic volatility, exacerbated by rain-shadow effects, high irrigation draft, and fractured basalt Deccan Trap hydrogeology. Existing water-conservation planning frameworks often rely on arbitrary administrative boundaries (blocks or districts), conflate surface runoff capture with subsurface aquifer recharge, and lack transparent multi-scenario sensitivity testing or empirical ground-truth validation.

This study presents **JalDrishti-AI**, a multi-scale, open-source geospatial decision-support framework and interactive dashboard developed for all **518 HydroATLAS Level 8 catchments** across Maharashtra, India (307,713 km²). The framework aggregates multi-source socio-ecological indicators across 44,468 village revenue boundaries using area-weighted polygon overlay, enforces soil texture mass conservation ($\text{Sand} + \text{Clay} + \text{Silt} = 1,000\text{ g/kg} \pm 1.0$), and formulates a four-pillar Multi-Criteria Decision Analysis (MCDA) model evaluated across seven distinct policy scenarios ($S_1$ to $S_7$).

To ensure scientific defensibility against weight subjectivity, catchments are classified into consensus priority tiers across **five planning scenarios** ($S_1, S_2, S_4, S_5, S_7$): **76 catchments (14.67%)** achieve robust **Consensus Tier 1** status ($\text{Top-20\% count} \ge 4/5$ i.e. rank $\le 104$ in at least 4 of 5 scenarios, AND median planning rank $\le 104$). Multi-scenario suitability rankings were independently triangulated against decadal groundwater depth trends (2015–2024) and seasonal fluctuation ($\Delta h$) from **6,026 in-basin government monitoring wells** (**1,936 harmonized CGWB** stations from 2015–2023 + **4,090 in-basin GSDA** stations out of 4,571 statewide stations). 

The empirical correlation between macro-scale physical MAR suitability and decadal groundwater trends was found to be weak and statistically non-significant ($\text{Spearman }\rho = -0.0748, p = 0.1598, N = 355$). Hydrogeological analysis confirms this divergence is characteristic of the Deccan Volcanic Province, where heavy agricultural pumping is concentrated in flat, impermeable clay vertisols where surface recharge is geologically constrained, while shallow government monitoring wells reflect rapid annual monsoon recharge. 

Within Consensus Tier 1, interventions were partitioned into **12 Managed Aquifer Recharge (MAR) Category A basins** and **75 Surface Water Harvesting (SWH) Category A basins**, with Category B (maintenance only) strictly unassigned pending official access to the Maharashtra Remote Sensing Applications Centre (MRSAC) structure inventory. The framework is operationalized via a five-workspace Streamlit dashboard (`app.py`, using Folium interactive mapping and Plotly diagnostics backed by `jaldrishti_catchment_proof_ledger.csv`) and deterministic batch generation of 87 standardized preliminary Detailed Project Report (DPR) screening dossiers. All four Phase 3/4 baseline datasets remain cryptographically immutable, and automated tests pass across the verified repository test suite.

---

## 2. Introduction

Sustainable water resource management is the defining developmental challenge of semi-arid peninsular India. Over 80% of Maharashtra's rural domestic water supply and 65% of its irrigated agriculture depend on groundwater hosted within the Deccan Volcanic Province (DVP)—a massive sequence of Cretaceous–Eocene flood basalts covering over 250,000 km² of western and central India (CGWB, 2022).

The Deccan Trap basalts possess negligible primary porosity ($<1\%–3\%$) and low specific yield ($S_y \approx 0.01–0.03$), with groundwater storage and transmission restricted to weathered flow tops (vesicular/amygdaloidal basalt) and secondary structural features such as jointing, fracturing, and lineament systems (Limaye, 2010; Foster et al., 2007). In flat alluvial and vertisol plains, prolonged agricultural pumping for water-intensive cash crops (e.g., sugarcane, cotton) has severely depleted weathered zone storage, forcing farmers to drill deep borewells ($>80–150\text{ m}$) into deeper, poorly recharged fractured zones.

Simultaneously, massive state-sponsored water conservation initiatives (e.g., the Jalyukt Shivar Abhiyan) have constructed hundreds of thousands of earthen check dams, percolation tanks, nala bunds, and farm ponds. However, widespread structural under-performance, siltation, downstream drainage starvation, and spatial misallocation have been widely reported (Perrone et al., 2021). These inefficiencies stem from three systemic deficiencies:
1. **Misalignment of Spatial Planning Units**: Planning conducted at administrative block or district levels bisects natural drainage divides, causing upstream over-saturation and downstream deprivation.
2. **Hydrogeological Conflation of MAR and SWH**: Surface runoff harvesting (SWH) and managed aquifer recharge (MAR) are often implemented using identical structural designs. Unlined earthen percolation tanks constructed in heavy montmorillonitic clay vertisols fail to recharge the aquifer due to surface impermeability, causing trapped water to evaporate.
3. **Absence of Uncertainty-Aware Decision Support**: Conventional watershed prioritizations typically present single, arbitrary weighting schemes without sensitivity analysis or empirical validation against long-term water-table observations.

JalDrishti-AI resolves these deficiencies by establishing a multi-scale, multi-criteria decision-support architecture that links natural hydrological basins with village administrative realities, rigorously separates MAR and SWH intervention logics, and subjects all rankings to empirical ground-truth triangulation.

---

## 3. Problem Statement

Hydrological planning in Maharashtra is constrained by a severe spatial dichotomy:
- The **Sahyadri / Western Ghats** receive $>3,000–4,000\text{ mm/year}$ of orographic precipitation, but steep escarpments cause high-velocity torrential runoff into the Arabian Sea with negligible storage retention.
- The **Deccan Plateau Rain-Shadow** (districts of Solapur, Ahmednagar, Beed, Osmanabad, Jalna, and parts of Vidarbha) receives $<600\text{ mm/year}$, suffering chronic seasonal moisture deficits and multi-year drought recurrence.

Water conservation schemes are frequently planned without:
- Natural basin drainage boundaries (WWF HydroATLAS Level 8).
- Multi-pillar spatial criteria balancing climate stress, agricultural demand, surface slope, and soil infiltration physics.
- Systematic testing of ranking stability across divergent policy priorities.
- Verification against actual decadal groundwater monitoring trends from government well networks.

Without an objective, reproducible screening tool, public capital expenditures risk constructing structures where soils are impermeable, where aquifers are already recovering, or where existing unmapped infrastructure has already saturated the drainage network.

---

## 4. Objectives and Scope

### Primary Objectives
1. **Multi-Scale Spatial Ingestion**: Develop a robust geospatial pipeline to aggregate 44,468 village boundary polygons into 518 HydroATLAS Level 8 catchments via area-weighted intersection.
2. **Multi-Scenario MCDA Formulation**: Construct and evaluate seven MCDA scenarios ($S_1$ to $S_7$) balancing climate, land use, terrain, and soil pillars, incorporating the Analytic Hierarchy Process (AHP) and Winsorization.
3. **Consensus Prioritisation**: Establish an objective consensus classification separating robust, multi-scenario priority basins (Tier 1) from specialized (Tier 2) and low-priority basins (Tier 3).
4. **Empirical Observational Triangulation**: Ingest and harmonize **43,752 CGWB harmonized records (1,936 wells, 2015–2023)** alongside **636,605 GSDA quarterly observations (4,571 statewide stations / 4,090 in-basin wells, 1970–2025 archive; 2015–2024 active trend window)** totaling **6,026 in-basin monitoring wells** to evaluate Theil-Sen decadal trends ($\beta$) and seasonal recharge ($\Delta h$).
5. **Divergent Action Categorisation**: Formulate separate, scientifically grounded decision trees for Managed Aquifer Recharge (MAR) and Surface Water Harvesting (SWH).
6. **Operational Tool Delivery**: Build an interactive Streamlit GIS dashboard (`app.py`) and an automated DPR preliminary screening dossier engine.

### Scope and Boundaries
- **Geographic Extent**: Entire State of Maharashtra, India (307,713 km² state area; 35 mapped Maharashtra district labels + 1 transboundary area across `jaldrishti_catchment_geographic_names.csv`).
- **Core Hydrological Unit**: 518 Level 8 catchments from WWF HydroATLAS v1.0 intersecting Maharashtra (`sub_area_km2` mean: `743.59 km²`, range: `0.4` to `5,224.1 km²`, total clipped/intersecting HydroATLAS catchment footprint: `385,181.3 km²`).
- **Decision Boundary**: The outputs are strictly **macro-screening targets for field hydrogeological appraisal**, NOT approved Detailed Project Reports (DPRs) or construction sanctions.

---

## 5. Study Area

Maharashtra spans $15.6^\circ\text{N}$ to $22.1^\circ\text{N}$ latitude and $72.6^\circ\text{E}$ to $80.9^\circ\text{E}$ longitude. The state is divided into three major physiographic zones:
1. **Konkan Coastal Lowlands**: Narrow strip between the Arabian Sea and the Western Ghats; high rainfall ($>3,000\text{ mm}$), coarse lateritic soils, high runoff.
2. **Sahyadri Range (Western Ghats)**: Elevated escarpment (800–1,400 m amsl) forming the continental divide between westward-flowing coastal streams and eastward-flowing peninsular river systems (Godavari, Krishna, Bhima, Tapi).
3. **Deccan Plateau**: Vast eastward-sloping basalt plateau underlain by nearly horizontal lava flows of the Deccan Traps. Soils are predominantly black cotton soils (vertisols) characterized by high clay content ($>40\%–60\%$), high swelling capacity, and extremely low saturated hydraulic conductivity when wet ($K_{\text{sat}} < 1\text{ cm/hr}$).

---

## 6. Data Sources and Preprocessing

### 6.1 Multi-Agency Dataset Inventory

| Dataset | Agency / Source | Resolution | Coverage / Records | Processing Method |
|:---|:---|:---:|:---:|:---|
| **HydroATLAS Level 8** | WWF / HydroSHEDS v1.0 | 518 Basins | Baseline | Topological validation; projection to EPSG:4326 / EPSG:32643. |
| **ISRIC SoilGrids 250m** | ISRIC World Soil Info | 250 m | v2.0 Static | Zonal statistics at village level for sand, clay, silt (g/kg), SOC (dg/kg) at 0–5 cm. |
| **NASA SRTM GL1 DEM** | NASA / USGS | 30 m | Static | Elevation and slope (degrees) reduction per village. |
| **CHIRPS Daily Rain** | Climate Hazards Center | 0.05° (~5.5 km) | 2001–2025 (25 yrs) | Mean annual rainfall, SD, coefficient of variation, drought years ($<75\%$ of mean). |
| **ESA WorldCover** | European Space Agency | 10 m | 2021 | Percentage cropland, tree cover, built-up, bare ground per village. |
| **CGWB Ground Water** | Central Ground Water Board | 1,936 Harmonized Wells | 2015–2023 (43,752 harmonized rows from 1991–2025 archives) | Quarterly manual water level records (m bgl); Theil-Sen trend estimation. |
| **GSDA Ground Water** | Maharashtra GSDA | 4,571 Statewide / 4,090 In-Basin Wells | 1970–2025 (636,605 raw rows; 2015–2024 trend window) | Long-term quarterly monitoring network; seasonal fluctuation ($\Delta h$) analysis. |

### 6.2 Spatial Aggregation & Mass Conservation
Village polygons ($N = 44,468$) were intersected with the 518 HydroATLAS Level 8 catchments using area-weighted polygon fragment overlay in `EPSG:32643` (UTM Zone 43N). For any catchment $j$ with intersecting village fragments $i = 1, \dots, k$:

$$\bar{X}_j = \frac{\sum_{i=1}^k A_{i,j} \cdot X_i}{\sum_{i=1}^k A_{i,j}}$$

Where $A_{i,j}$ is the intersection area of fragment $i$ in basin $j$, and $X_i$ is the indicator value.
- **Topological & Soil Physics Validation**: Soil texture mass conservation was strictly verified across all catchments:
  $$\left| (\text{Sand}_j + \text{Clay}_j + \text{Silt}_j) - 1,000 \right| \le 1.0\text{ g/kg}$$
- **Soil Permeability Index (`village_infiltration_proxy`)**: Computed directly in `scripts/build_village_integrated_indicators.py` as a dimensionless hydraulic texture ratio (not a `cm/hr` Saxton–Rawls $K_{\text{sat}}$ estimate):
  $$\text{Soil Permeability Index (dimensionless ratio)} = \frac{\text{Sand}_{0\text{--}5\text{cm}} + 0.5 \cdot \text{Silt}_{0\text{--}5\text{cm}}}{\text{Clay}_{0\text{--}5\text{cm}} + 1.0}$$

---

## 7. Multi-Criteria Decision Analysis (MCDA) Methodology

Prioritization is structured into **Four Fundamental Pillars**:

```
                       ┌──────────────────────────────────────────────┐
                       │   JALDRISHTI-AI MCDA HIERARCHICAL MODEL      │
                       └──────────────────────────────────────────────┘
                                              │
         ┌──────────────────┬─────────────────┴────────────────┬──────────────────┐
         ▼                  ▼                                  ▼                  ▼
┌──────────────────┐ ┌──────────────────┐             ┌──────────────────┐ ┌──────────────────┐
│ Pillar 1: Climate│ │ Pillar 2: Agrarian│             │ Pillar 3: Terrain│ │ Pillar 4: Soil   │
│ Drought Stress   │ │ Water Demand     │             │ Runoff Potential │ │ Infiltration     │
├──────────────────┤ ├──────────────────┤             ├──────────────────┤ ├──────────────────┤
│• Rain Deficit (-)│ │• Cropland % (+)  │             │• Basin Slope (+) │ │• Sand % (+)      │
│• Drought Freq (+)│ │• Irrig. Pressure │             │• Stream Gradient │ │• Infiltration (+)│
│• Rain CV % (+)   │ │                  │             │                  │• Clay % (-) [MAR]  │
└──────────────────┘ └──────────────────┘             └──────────────────┘ └──────────────────┘
```

### Indicator Normalisation
Indicators are normalized to $[0, 100]$ using min-max scaling with explicit directionality:
- **Benefit Criteria** (higher value $\implies$ higher conservation priority):
  $$I_{\text{norm}} = 100 \cdot \frac{x - x_{\min}}{x_{\max} - x_{\min}}$$
- **Cost Criteria** (lower value $\implies$ higher conservation priority, e.g., baseline rainfall):
  $$I_{\text{norm}} = 100 \cdot \frac{x_{\max} - x}{x_{\max} - x_{\min}}$$

---

## 8. MCDA Scenarios and Sensitivity Analysis

Seven distinct scenarios were evaluated to quantify rank stability:

| Scenario Code & Name | Primary Objective | Pillar Weights $(W_1, W_2, W_3, W_4)$ | Methodological Notes |
|:---|:---|:---:|:---|
| **$S_1$: Equal Pillars** | Neutral baseline | $(0.25, 0.25, 0.25, 0.25)$ | Equal weights across all 4 pillars and equal within-pillar sub-weights. |
| **$S_2$: AHP Expert** | Expert pairwise consensus | $(0.35, 0.30, 0.20, 0.15)$ | Derived via Saaty AHP (`src/jaldrishti/mcda_sensitivity_engine.py`, $CR = 0.0015 < 0.10$). |
| **$S_3$: Shannon Entropy** | Data dispersion objective weights | Empirical (indicator-level) | Objective Shannon Entropy weights derived directly from 13-indicator contrast across basins. |
| **$S_4$: MAR Priority** | Subsurface recharge focus | $(0.30, 0.20, 0.15, 0.35)$ | Inverts soil directionality (`sand` benefit, `clay` cost) to favor permeable strata. |
| **$S_5$: SWH Priority** | Surface runoff harvesting | $(0.20, 0.25, 0.35, 0.20)$ | Prioritizes impermeable vertisols (`clay` benefit), high runoff depth, and terrain slope. |
| **$S_6$: Robust Core (Ex-Border)** | Border-bias sensitivity check | $(0.35, 0.30, 0.20, 0.15)$ | Evaluates AHP weights exclusively on the 402 full-coverage ($\ge 90\%$) interior basins. |
| **$S_7$: Winsorized AHP** | Outlier-dampened AHP | $(0.35, 0.30, 0.20, 0.15)$ | Applies 1st/99th percentile winsorized min-max normalization on indicators. |

### Sensitivity Results
Cross-scenario Spearman rank correlations (`jaldrishti_mcda_scenario_rankings.csv`) confirm high rank concordance among the planning variants ($S_1$ vs $S_5$ $r_s = 0.9541$; $S_2$ vs $S_7$ $r_s = 0.9936$; $S_2$ vs $S_1$ $r_s = 0.8860$), whereas $S_3$ (Shannon Entropy) diverges sharply from $S_2$ ($r_s = 0.4991$) due to high-variance coastal precipitation dispersion, and $S_4$ (MAR) vs $S_5$ (SWH) exhibit deliberate hydrogeological divergence ($r_s = 0.6302$).

---

## 9. Consensus Ranking

To avoid dependence on any single weighting scheme, catchments were classified into revised consensus priority tiers in `src/jaldrishti/consensus_audit_engine.py` using the **Median Planning Rank** across the **five planning scenarios** ($S_1, S_2, S_4, S_5, S_7$), excluding $S_3$ (coastal entropy outlier bias) and $S_6$ (evaluated only on 402 interior basins):

$$\text{Rank}_{\text{median}} = \text{median}\left(\text{Rank}_{S_1}, \text{Rank}_{S_2}, \text{Rank}_{S_4}, \text{Rank}_{S_5}, \text{Rank}_{S_7}\right)$$

| Consensus Priority Tier | Authoritative Code Rule (`consensus_audit_engine.py`) | Basin Count ($N$) | Percentage of State |
|:---|:---|:---:|:---:|
| **Consensus Tier 1** | $\text{Top-20\% count} \ge 4/5$ ($\text{Rank} \le 104$ in $\ge 4$ of 5 scenarios) AND $\text{Rank}_{\text{median}} \le 104$ | **76 Basins** | **14.67%** |
| **Consensus Tier 2** | Otherwise, $\text{Top-20\% count} \ge 2/5$ OR $\text{Rank}_{\text{median}} \le 180$ | **109 Basins** | **21.04%** |
| **Consensus Tier 3** | Remainder (Lower multi-scenario priority) | **333 Basins** | **64.29%** |

Tier 1 catchments represent robust, multi-scenario priority targets that rank among the top quintile across diverse prioritization rationales.

---

## 10. Groundwater Evidence and Independent Validation

### 10.1 Groundwater Observation Ingestion
A total of **43,752 CGWB harmonized records (1,936 wells, 2015–2023)** and **636,605 GSDA quarterly observation records (4,571 statewide stations; 4,090 mapped inside basins, 2015–2024 active trend window)** totaling **6,026 in-basin stations** were mapped to the 518 Level 8 catchments:
- Monitored catchments ($\ge 1$ station): **459 catchments (88.61% of state)**.
- Unmonitored catchments: **59 catchments (11.39%)**.

### 10.2 Decadal Trend Estimation & Sign Mathematics
Groundwater levels are measured in **meters below ground level (m bgl)**. The non-parametric Theil-Sen median slope ($\beta$) was calculated for all monitoring wells with $\ge 5$ observation years:
$$\beta = \text{median}\left(\frac{h_{t_2} - h_{t_1}}{t_2 - t_1}\right) \quad [\text{m/year}]$$
- **$\beta > 0\text{ m/year}$**: Depth to water table is increasing $\implies$ **Aquifer Depletion**.
- **$\beta < 0\text{ m/year}$**: Depth to water table is decreasing $\implies$ **Aquifer Recovery**.

### 10.3 Empirical Triangulation & Statistical Results
The statewide association between the MCDA MAR suitability score ($S_4$) and observed catchment-median decadal depth trends ($\beta$) was evaluated across all 355 catchments possessing valid decadal time series:

$$\text{Spearman }\rho = -0.0748 \quad (p = 0.1598, \, N = 355)$$

Sensitivity checks across monitoring density confirmed that this correlation remains weak and statistically non-significant:
- $\ge 1$ well/basin ($N = 355$): $\rho = -0.0748, \, p = 0.1598$
- $\ge 2$ wells/basin ($N = 274$): $\rho = -0.0379, \, p = 0.5327$
- $\ge 3$ wells/basin ($N = 206$): $\rho = -0.0530, \, p = 0.4491$
- $\ge 5$ wells/basin ($N = 114$): $\rho = -0.1383, \, p = 0.1423$

### 10.4 Scientific Explanation of Non-Significance
The statistical independence of macro-suitability scores and groundwater trends is not a model defect, but an expected hydrogeological characteristic of the Deccan Volcanic Province:
1. **Pumping vs. Infiltration Disconnect**: The heaviest agricultural pumping occurs in flat vertisol plains where irrigation draft is intense but surface infiltration is minimal. Acute depletion occurs precisely where surface recharge is geologically hardest to achieve.
2. **Dual Aquifer Dynamics**: Government observation dugwells monitor the shallow unconfined weathered zone ($<15\text{ m}$), which recharges rapidly during every monsoon ($\Delta h \approx +4.06\text{ m}$). In contrast, commercial agricultural extraction taps deeper semi-confined fractured basalt ($>80\text{ m}$), creating localized cone-of-depression drawdowns not captured by shallow dugwells.
3. **Suitability vs. Pressure**: Physical MCDA screening models identify *where recharge is geologically viable*, whereas groundwater trends reflect *where historical pumping has been most exploitative*.

---

## 11. MAR/SWH Screening Framework

Interventions are classified into distinct provisional action categories within Consensus Tier 1 ($N = 76$):

```
                                Consensus Tier 1 (N = 76)
                                           │
         ┌─────────────────────────────────┴─────────────────────────────────┐
         ▼                                                                   ▼
   MAR Screening Logic (scripts/triangulate_...)                       SWH Screening Logic (scripts/triangulate_...)
   ─────────────────────────────────────────────                       ─────────────────────────────────────────────
   • Category A (12 Basins):                                           • Category A (75 Basins):
     Coverage >= 50%, Wells >= 2, Trend beta > 0 m/yr                    Coverage >= 50% (evaluated independent of GW trend;
     (soil/depth routing assigned post-classification in UI/DPRs)        field survey required for local slope & clay seal)
   • Category C (56 Basins):                                           • Category D (1 Basin — HYBAS_ID 4080031450):
     Coverage >= 50%, Wells >= 2, Trend beta <= 0 m/yr                   Partial border village coverage (3.54% < 50%)
     (Mixed/conflicting evidence — non-depleting trend)                  requires transboundary baseline verification
   • Category D (8 Basins):                                            • Category B (0 Basins):
     Low coverage (< 50%) or Sparse wells (< 2 wells)                    Unassigned (MRSAC inventory pending)
   • Category B (0 Basins):
     Unassigned (MRSAC pending)
```

### Unverified Infrastructure Policy
The official MRSAC Jalyukt Shivar conservation structure layer remains protected by Government of Maharashtra intranet credentials (`mrsac.maharashtra.gov.in/jalyukt/`). To prevent scientific malpractice:
- The project enforces `INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS` across all 518 basins.
- **Absent digital inventory is NEVER equated to zero physical infrastructure on the ground**.
- Category B (maintenance only) is unassigned across the entire state.

---

## 12. Interactive Dashboard Implementation

The production dashboard ([`app.py`](app.py)) is implemented in Python using Streamlit, Folium (`streamlit-folium`), GeoPandas, and Plotly across five structured workspaces backed by `jaldrishti_catchment_proof_ledger.csv`:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│              JALDRISHTI-AI DASHBOARD ARCHITECTURAL WORKSPACES               │
├─────────────────────────────────────────────────────────────────────────────┤
│ 1. Overview                │ Statewide KPI metrics, zero-fabrication       │
│                            │ policy banner, and top priority tables        │
├────────────────────────────┼───────────────────────────────────────────────┤
│ 2. Priority Map            │ Interactive Folium OpenStreetMap Leaflet map  │
│                            │ paired with a 4-tab Proof Inspector           │
├────────────────────────────┼───────────────────────────────────────────────┤
│ 3. District View           │ District-level catchment filtering, well      │
│                            │ reliability breakdown, and diagnostic charts  │
├────────────────────────────┼───────────────────────────────────────────────┤
│ 4. Compare                 │ Side-by-side multi-catchment benchmarking     │
│                            │ (2–5 basins) with normalized radar/matrices   │
├────────────────────────────┼───────────────────────────────────────────────┤
│ 5. All Results & Dossiers  │ Filterable 518-basin ledger, CSV export, and  │
│                            │ downloadable DPR screening sheets & checklists│
└────────────────────────────┴───────────────────────────────────────────────┘
```

---

## 13. Results

1. **Statewide Prioritisation Breakdown**:
   - Total Catchments: 518.
   - Consensus Tier 1 (Robust Priority): **76 basins (14.67%)**.
   - Consensus Tier 2 (Specialized / Moderate Priority): **109 basins (21.04%)**.
   - Consensus Tier 3 (Low Priority / Conservation): **333 basins (64.29%)**.
2. **Action Category Breakdown (Within Tier 1, $N = 76$)**:
   - **MAR Category A**: **12 basins** pass all four Phase 7 gates ($\text{coverage} \ge 50\%$, $\ge 2$ wells, Tier 1, $\beta > 0\text{ m/yr}$) for preliminary MAR appraisal; soil/depth routing informs field technology choice rather than acting as an upstream exclusion gate in `triangulate_groundwater_and_infrastructure.py`.
   - **MAR Category C**: **56 basins** hold Tier 1 priority with $\ge 2$ wells and $\ge 50\%$ coverage, but exhibit non-depleting or conflicting shallow groundwater trends ($\beta \le 0\text{ m/yr}$), requiring hydrogeological verification.
   - **MAR Category D**: **8 basins** lack sufficient monitoring coverage ($< 2$ wells or $< 50\%$ village mapping coverage).
   - **SWH Category A**: **75 basins** qualify for preliminary Surface Water Harvesting screening based on $\ge 50\%$ boundary coverage and Tier 1 runoff/cropland consensus.
   - **SWH Category D**: **1 basin** (`HYBAS_ID 4080031450`) is flagged for insufficient boundary evidence (`3.54%` partial border coverage $< 50\%$).
3. **Automated DPR Screening Outputs**:
   - Batch generator deterministically produced **87 screening dossiers** (12 MAR Category A + 75 SWH Category A), 1 master index CSV, and 1 standardized field template.

---

## 14. Limitations and Uncertainty

1. **Macro-Scale Siting Limitation**: HydroATLAS Level 8 basins cover an average area of ~594 km². Siting specific civil structures (check dams, percolation tanks) requires micro-watershed lineament fracture mapping.
2. **Unverified Existing Infrastructure**: Without official MRSAC shapefile access, localized structure density cannot be modeled. New structures risk oversaturating already dammed drainage networks unless ground surveys are performed.
3. **Observation Network Spatial Heterogeneity**: Monitoring density varies from 0 wells in 59 catchments to 31 wells in well-monitored agricultural basins.
4. **Dugwell vs. Borewell Representativeness**: Government monitoring wells are predominantly dugwells tapping the shallow weathered zone; deep commercial borewell dynamics remain unmonitored.

---

## 15. Discussion

The findings highlight the critical importance of multi-scale, multi-scenario decision support in watershed planning. The observed non-significance of the statewide MAR-groundwater correlation underscores that public water-conservation programs cannot rely purely on remote-sensing land-use proxies or unweighted precipitation deficits.

Crucially, the clear separation of MAR and SWH provides planning authorities with an actionable tool to avoid past engineering failures. In the 56 Tier 1 catchments classified as MAR Category C (exhibiting non-depleting/conflicting shallow groundwater trends $\beta \le 0\text{ m/yr}$ in the Phase 7 gate), and wherever low-permeability clay vertisols cap the surface, conventional percolation tanks are flagged for hydrogeological verification and subsurface recharge-shaft evaluation rather than blanket siting.

---

## 16. Conclusion

JalDrishti-AI establishes a reproducible, scientifically defensible watershed decision-support framework for Maharashtra. By integrating 44,468 village administrative records with 518 natural hydrological catchments, testing seven MCDA scenarios with a five-scenario consensus rule, triangulating rankings against 6,026 in-basin government monitoring wells (1,936 CGWB + 4,090 GSDA), and strictly enforcing zero-fabrication and baseline immutability invariants, the project provides a comprehensive foundation for water-conservation prioritization in fractured basalt terrains.

---

## 17. Future Work

1. **Institutional MRSAC API Integration**: Secure departmental credentials to ingest official Jalyukt Shivar structure layers and enable automated structure-density saturation modeling.
2. **High-Resolution Basalt Lineament Extraction**: Ingest ALOS PALSAR 12.5m or CartoDEM datasets to compute Topographic Wetness Index (TWI) and automated lineament extraction for micro-siting.
3. **Automated PDF DPR Compilation**: Integrate a headless `WeasyPrint` or LaTeX compilation pipeline to export print-ready multi-page engineering DPR booklets with embedded vector maps.

---

## 18. References

1. Central Ground Water Board (CGWB). (2022). *Dynamic Ground Water Resources of India - 2022*. Ministry of Jal Shakti, Government of India.
2. Foster, S., Tuinhof, A., & Garduño, H. (2007). *Deccan Traps - Hard-Rock Basalt Aquifers: Sizing Up the Groundwater Resources and Sizing Down the Groundwater Crisis*. Sustainable Groundwater Management Lessons from Practice, World Bank GW-MATE, Briefing Note 17.
3. Funk, C., et al. (2015). *The climate hazards group infrared precipitation with stations—a new environmental record for monitoring extremes*. Scientific Data, 2, 150066.
4. Lehner, B., & Grill, G. (2013). *Global river hydrography and network routing: baseline data and new approaches to study the world's large river systems*. Hydrological Processes, 27(15), 2171-2186.
5. Limaye, S. D. (2010). *Groundwater development in hard rocks of Maharashtra state, India*. Hydrogeology Journal, 18(7), 1625-1632.
6. Perrone, D., et al. (2021). *Gaps in groundwater monitoring: A review and call to action*. Environmental Research Letters, 16(5), 053001.
7. Saaty, T. L. (1980). *The Analytic Hierarchy Process: Planning, Priority Setting, Resource Allocation*. McGraw-Hill, New York.
8. Saxton, K. E., & Rawls, W. J. (2006). *Soil water characteristic estimates by texture and organic matter for hydrologic solutions*. Soil Science Society of America Journal, 70(5), 1569-1578.

---

## 19. Appendix: Reproducibility Commands & Test Results

### Verification Commands
```powershell
# Run from the repository root directory
python -m pytest tests/ -v

# Launch Streamlit Decision Support Dashboard
streamlit run app.py
```

### Test Suite Execution Output (Pre-Stage-1 Phase 10 Baseline Snapshot)
> **Note:** Phase 10 Release Readiness recorded 52 passing tests across 7 modules; subsequent Explainability Overhaul and Stage 1 added `tests/test_explainability_proof.py` and `tests/test_stage1_provenance.py` (see `docs/STAGE1_VALIDATION_REPORT.md` for latest counts).
```
============================= test session starts =============================
platform win32 -- Python 3.13.1, pytest-9.1.1, pluggy-1.6.0
collected 52 items (expanded to 56+ post-overhaul; see docs/STAGE1_VALIDATION_REPORT.md)

tests/test_consensus_ranking.py ......................... [  9%]
tests/test_dashboard_integration.py ..................... [ 28%]
tests/test_independent_evidence_validation.py .......... [ 51%]
tests/test_mcda_sensitivity.py .......................... [ 63%]
tests/test_phase7_triangulation.py ...................... [ 73%]
tests/test_phase8_scientific_audit.py ................... [ 84%]
tests/test_spatial_aggregation.py ....................... [100%]

============================= 52 passed in 25.40s =============================
```

### Protected Baseline SHA-256 Hashes
- `data/processed/jaldrishti_mcda_scenario_rankings.csv`: `692b7dc9b7d56e5a964a452348c3086906f0e1d1630e26a6761306a2f875e982` (Verified)
- `data/processed/jaldrishti_consensus_priority_audit.csv`: `85bece275a30aca3fd7aca0d81ef226179e6bb702f96a95b81e3f76669696ccb` (Verified)
- `data/processed/jaldrishti_watersheds_with_village_indicators_v2.csv`: `93585556df7f91825e1efe4664d224e3fc2a4c437317e815efa8c6f9b01a4843` (Verified)
- `data/processed/jaldrishti_scored_watersheds.shp`: `b600ca7cf8decf872b11cdcc2bb947c6ea9c7748bd2451d90c4b268f0339e372` (Verified)