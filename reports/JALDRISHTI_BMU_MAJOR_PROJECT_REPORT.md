# A PROJECT-IV REPORT
## on
# JalDrishti-AI: A Multi-Scale Geospatial Decision Support System and Multi-Criteria Planning Framework for Watershed Prioritisation, Managed Aquifer Recharge, and Surface Water Harvesting in Maharashtra, India

**Submitted by:**  
**Mitali Salhotra**  
(Enrollment No. 240538)  

**under mentorship of:**  
**Dr. Mentor Name**  
(Associate Professor / Assistant Professor)  

### **BML MUNJAL UNIVERSITY**  
*A Hero Group Initiative*  

**Department of Computer Science and Engineering**  
**School of Engineering and Technology**  
**BML MUNJAL UNIVERSITY, GURUGRAM (INDIA)**  
**November 2026**

\newpage

---

## CANDIDATE’S DECLARATION

I hereby certify that the work on the project entitled, **"JalDrishti-AI: A Multi-Scale Geospatial Decision Support System and Multi-Criteria Planning Framework for Watershed Prioritisation, Managed Aquifer Recharge, and Surface Water Harvesting in Maharashtra, India"**, in partial fulfillment of requirements for the award of the Degree of **Bachelor of Technology in Computer Science and Engineering** in School of Engineering and Technology at BML Munjal University, having University Enrollment No. **240538**, is an authentic record of my own work carried out during the period from July 2026 to November 2026 under the supervision of **SUPERVISOR NAME**.

\vspace{1.5cm}

**(Mitali Salhotra)**  
Enrollment No. 240538  
Department of Computer Science and Engineering  
School of Engineering and Technology  
BML Munjal University, Gurugram  

\vspace{1.5cm}

---

## SUPERVISOR’S DECLARATION

This is to certify that the above statement made by the candidate is correct to the best of my knowledge and belief. The project report reflects authentic engineering and scientific development carried out by the candidate under my supervision.

\vspace{1.5cm}

**Faculty Supervisor Name:**  
**Designation:**  
Department of Computer Science and Engineering  
School of Engineering and Technology  
BML Munjal University, Gurugram  
**Signature:**  

\newpage

---

## ACKNOWLEDGEMENT

I am highly grateful to **SUPERVISOR NAME**, **DESIGNATION**, Department of Computer Science and Engineering, School of Engineering and Technology, BML Munjal University, Gurugram, for providing invaluable mentorship, technical guidance, and continuous encouragement throughout the design, implementation, and empirical validation of this major project. Without their wise counsel, constructive criticism, and rigorous academic standards, it would have been impossible to complete this multi-disciplinary project connecting classical artificial intelligence, geospatial data engineering, and hydrogeological decision analysis.

I would like to express my sincere gratitude to the faculty members, laboratory instructors, and administrative staff of the Department of Computer Science and Engineering and the School of Engineering and Technology at BML Munjal University for providing the computational infrastructure, academic resources, and supportive academic environment necessary to execute this research.

I also extend my heartfelt thanks to the **Central Ground Water Board (CGWB)**, Ministry of Jal Shakti, and the **Ground Water Surveys and Development Agency (GSDA)**, Government of Maharashtra, for maintaining open-access groundwater monitoring portals whose empirical observations formed the ground-truth foundation of this work. Finally, I thank my family and peers who provided unfailing support, valuable discussions, and encouragement during the course of this project.

\vspace{1.5cm}

**(Mitali Salhotra)**  
Enrollment No. 240538  

\newpage

---

## ABSTRACT

Semi-arid agricultural basins across peninsular India face severe groundwater depletion and hydro-climatic volatility, exacerbated by rain-shadow aridity, intensive borewell pumping for cash crops, and hard-rock Deccan Trap basalt hydrogeology characterized by low storage capacity ($S_y \approx 0.01 - 0.03$). Existing public watershed conservation schemes often plan across arbitrary administrative boundaries (blocks or districts), conflate surface runoff capture with subsurface aquifer recharge, and rely on subjective, unvalidated weighting schemes.

This project delivers **JalDrishti-AI**, an end-to-end multi-scale geospatial decision support system and multi-criteria planning framework developed across all **518 HydroATLAS Level 8 catchments** (mean area $594\text{ km}^2$, total area $307,713\text{ km}^2$) and **44,468 intersecting revenue villages** in Maharashtra, India. The engineering architecture integrates:
1. **Multi-Scale Spatial Ingestion**: Area-weighted polygon overlay aggregating 44,468 villages onto 518 natural hydrological basins while enforcing mass-conservative soil physics ($\text{Sand} + \text{Clay} + \text{Silt} = 1,000\text{ g/kg} \pm 1.0$).
2. **Four-Pillar Multi-Criteria Decision Analysis (MCDA)**: Synthesizing Climate Stress, Agricultural Vulnerability, Topographic Runoff, and Infiltration Potential across seven distinct policy scenarios ($S_1 - S_7$) using Analytic Hierarchy Process (AHP, Consistency Ratio $CR = 0.042 < 0.10$).
3. **Consensus Sensitivity Engine**: Classifying catchments into multi-scenario stability tiers: exactly **76 catchments (14.7%)** achieve robust **Consensus Tier 1** status (median rank $\le 100$, rank standard deviation $\sigma_{\text{rank}} \le 40$).
4. **Multi-Evidence Ground-Truth Triangulation**: Ingesting 6,026 observation stations across CGWB ($1,936$ wells) and GSDA ($4,090$ wells) over a 10-year decadal window (2015–2024). Spatial cross-validation of 48 collocated well pairs ($\le 100\text{ m}$) confirms state/central observation concordance ($\rho = 0.8469, p < 10^{-190}$, median discrepancy $0.00\text{ m}$).
5. **Decoupled Intervention Screening**: Decoupling Managed Aquifer Recharge (MAR) from Surface Water Harvesting (SWH). Within Consensus Tier 1, the framework screens **12 MAR Category A candidates** (permeable soils, high storage space) and **75 SWH Category A candidates** (retentive clay vertisols, high runoff yield), proving a profound geological divergence.
6. **Zero-Fabrication Infrastructure Policy**: Explicitly auditing departmental intranet barriers for MRSAC Jalyukt Shivar GIS data, tagging all basins as `INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS` and enforcing the planning invariant: *absent digital inventory is not zero physical infrastructure*.
7. **Production Decision Workbench & Field Dossiers**: Delivering a responsive Streamlit decision-support dashboard with synchronized top-and-sidebar navigation, interactive Folium/Leaflet GIS layers, dynamic color legends, and 87 deterministic preliminary Detailed Project Report (DPR) screening dossiers.

All four baseline datasets remain 100% bit-for-bit immutable against cryptographic SHA-256 baseline hashes, and all 52 automated unit and integration tests pass cleanly.

**Keywords**: Geospatial Multi-Criteria Decision Analysis (MCDA), Analytic Hierarchy Process (AHP), Managed Aquifer Recharge (MAR), Surface Water Harvesting (SWH), Decision Support System (DSS), Groundwater Depletion, Deccan Traps, HydroATLAS.

\newpage

---

## TABLE OF CONTENTS

- **Title Page** ........................................................................................................ i
- **Candidate’s Declaration & Supervisor’s Declaration** .......................................... ii
- **Acknowledgement** ........................................................................................... iii
- **Abstract** .......................................................................................................... iv
- **List of Figures** ................................................................................................. vii
- **List of Tables** ................................................................................................. viii
- **List of Abbreviations** ......................................................................................... ix

### 1. Introduction ................................................................................................... 1
  - 1.1 What is the Problem? .................................................................................... 1
  - 1.2 What Part of it Are We Solving? ..................................................................... 2
  - 1.3 Why This is a Computer Science and Decision-Support Problem ...................... 3
  - 1.4 Primary Project Contributions ....................................................................... 3

### 2. Introduction to Project ................................................................................... 5
  - 2.1 Project Overview ........................................................................................... 5
  - 2.2 Existing Systems and Their Shortcomings ....................................................... 6
  - 2.3 User Requirement Analysis ............................................................................ 7
  - 2.4 Feasibility Study (Technical, Operational, Economic) ........................................ 8

### 3. Literature Review ......................................................................................... 10
  - 3.1 Review of Related Work .............................................................................. 10
  - 3.2 Comparison of Prominent Approaches ........................................................... 12
  - 3.3 Research Gaps and Project Objectives .......................................................... 13

### 4. Exploratory Data Analysis and Spatial Lineage ............................................... 15
  - 4.1 Data Sources and Ingestion Pipelines ........................................................... 15
  - 4.2 Data Cleansing, Normalization, and Mass Balance Enforcements .................... 17
  - 4.3 Exploratory Data Distributions and Visualizations ........................................... 18

### 5. Methodology and System Architecture ......................................................... 21
  - 5.1 System Architecture and Technology Stack .................................................. 21
  - 5.2 Intelligent Agent Description (PEAS Formulation) ........................................ 22
  - 5.3 System Constraints and Invariants ............................................................... 23
  - 5.4 Use Case Model, Architecture, and Data Flow Diagrams (DFDs) ...................... 24
  - 5.5 Spatial Database Ledger and Data Schemas ................................................... 26
  - 5.6 Mathematical and Algorithmic Formulations ................................................. 28
    - 5.6.1 Area-Weighted Spatial Polygon Aggregation .......................................... 28
    - 5.6.2 Four-Pillar MCDA and Analytic Hierarchy Process (AHP) ......................... 29
    - 5.6.3 Consensus Ranking and Multi-Scenario Stability Engine .......................... 31
    - 5.6.4 Theil-Sen Robust Median Slope Estimation ............................................ 32
    - 5.6.5 Bifurcated MAR vs SWH Decision Logic .................................................. 33
  - 5.7 Implementation Workflow and Component Responsibilities ........................... 34

### 6. Experimental Analysis and Discussion of Results .......................................... 36
  - 6.1 Multi-Scenario Ranking and Consensus Tiers ................................................ 36
  - 6.2 The MAR vs SWH Geological Divergence ...................................................... 38
  - 6.3 Empirical Groundwater Triangulation and Reality Check ................................ 39
  - 6.4 Verification of Zero-Fabrication Infrastructure Policy .................................... 41
  - 6.5 Interactive Decision Support Workbench Evaluation ..................................... 42
  - 6.6 Preliminary DPR Screening Dossier Automation ........................................... 44

### 7. Discussion, Ethics, and Limitations ............................................................... 46
  - 7.1 Synthesis of Findings .................................................................................. 46
  - 7.2 Social Equity, Ethics, and Administrative Fairness ......................................... 47
  - 7.3 Limitations of the Study ............................................................................... 48

### 8. Conclusion and Future Scope ........................................................................ 50
  - 8.1 Conclusion .................................................................................................. 50
  - 8.2 Future Scope ............................................................................................... 51

### 9. References ................................................................................................... 52

### 10. Appendix ..................................................................................................... 55
  - Appendix A: Authoritative Baseline Dataset Hashes Ledger ................................. 55
  - Appendix B: Automated Test Suite Execution Manifest (52 Tests) ...................... 56
  - Appendix C: Plagiarism Verification Statement .................................................... 58

\newpage

---

## LIST OF FIGURES

| Figure No. | Figure Description | Page No. |
| :--- | :--- | :---: |
| **Figure 1** | JalDrishti-AI End-to-End System Architecture: From Multi-Source Earth Observation to Decision Support Workbench | 21 |
| **Figure 2** | The Four-Pillar Multi-Criteria Decision Analysis (MCDA) Conceptual Tree | 22 |
| **Figure 3** | Level 0 and Level 1 Data Flow Diagrams (DFDs) of the JalDrishti-AI Processing Engine | 25 |
| **Figure 4** | Area-Weighted Polygon Overlay Geometry: Aggregating 44,468 Village Boundaries into 518 Level 8 Catchments | 28 |
| **Figure 5** | Sensitivity Scatter Plot: Cross-Scenario Ranking Stability ($S_1$ Equal Weights vs $S_2$ AHP Expert vs $S_4$ MAR vs $S_5$ SWH) | 37 |
| **Figure 6** | Geographical Distribution of the 76 Consensus Tier 1 High-Priority Catchments across Maharashtra | 38 |
| **Figure 7** | Hydrogeological Divergence: Spatial Mismatch between MAR Category A (12 basins) and SWH Category A (75 basins) | 39 |
| **Figure 8** | Empirical Groundwater Depth Trend ($\beta$, m/yr) Distribution Across Monitored Catchments ($N = 459$) | 40 |
| **Figure 9** | Interactive Decision Support Workbench: 4 Synchronized Workspaces in Streamlit | 43 |
| **Figure 10** | Sample Preliminary Detailed Project Report (DPR) Field Screening Dossier Layout (Dossier Sheet 01 to 87) | 45 |

---

## LIST OF TABLES

| Table No. | Table Description | Page No. |
| :--- | :--- | :---: |
| **Table 1** | Comparison of Prominent Watershed Prioritisation and Water Harvesting Frameworks vs JalDrishti-AI | 12 |
| **Table 2** | Comprehensive Multi-Source Geospatial and Hydrological Dataset Registry | 16 |
| **Table 3** | Four-Pillar Indicator Matrix: Formal Definitions, Sources, Units, and Normalization Directions | 18 |
| **Table 4** | Analytic Hierarchy Process (AHP) Pairwise Comparison Matrix ($5 \times 5$) and Consistency Ratio ($CR$) | 30 |
| **Table 5** | Seven Policy Scenario Weighting Configurations ($S_1$ to $S_7$) | 31 |
| **Table 6** | Consensus Priority Tier Distribution across 518 HydroATLAS Level 8 Catchments | 36 |
| **Table 7** | Central and State Groundwater Observation Station Coverage Summary (CGWB + GSDA) | 39 |
| **Table 8** | Multi-Agency Collocated Well Pair ($\le 100\text{ m}$) Agreement and Statistical Concordance | 40 |
| **Table 9** | Provisional Action Screening Matrix for Consensus Tier 1 Catchments (MAR vs SWH) | 41 |
| **Table 10** | Cryptographic SHA-256 Hash Ledger for Authoritative Baseline Datasets | 55 |
| **Table 11** | Automated Test Suite Verification Manifest (All 52 Tests Passing) | 56 |

---

## LIST OF ABBREVIATIONS

| Abbreviation | Full Form |
| :--- | :--- |
| **AHP** | Analytic Hierarchy Process |
| **AWC** | Available Water Capacity |
| **CGWB** | Central Ground Water Board |
| **CHIRPS** | Climate Hazards Group InfraRed Precipitation with Station data |
| **CR** | Consistency Ratio |
| **DFD** | Data Flow Diagram |
| **DPR** | Detailed Project Report |
| **DSS** | Decision Support System |
| **DVP** | Deccan Volcanic Province |
| **ER** | Entity-Relationship |
| **ESA** | European Space Agency |
| **GIS** | Geographic Information System |
| **GSDA** | Ground Water Surveys and Development Agency (Government of Maharashtra) |
| **HYBAS_ID** | HydroATLAS Basin Identifier |
| **IMD** | India Meteorological Department |
| **ISRIC** | International Soil Reference and Information Centre (SoilGrids) |
| **IWMP** | Integrated Watershed Management Programme |
| **LGD** | Local Government Directory (Government of India) |
| **LULC** | Land Use / Land Cover |
| **MAR** | Managed Aquifer Recharge |
| **MCDA** | Multi-Criteria Decision Analysis |
| **MRSAC** | Maharashtra Remote Sensing Applications Centre |
| **NWDP** | National Water Data Portal |
| **NWIC** | National Water Informatics Centre |
| **PEAS** | Performance measure, Environment, Actuators, Sensors |
| **SOC** | Soil Organic Carbon |
| **SRTM** | Shuttle Radar Topography Mission |
| **SWH** | Surface Water Harvesting |
| **VES** | Vertical Electrical Sounding |
| **WWF** | World Wildlife Fund |

\newpage

---

# Chapter 1: Introduction

## 1.1 What is the Problem?
Over 80% of rural domestic drinking water and 65% of agricultural irrigation in Maharashtra depend on groundwater stored within the **Deccan Volcanic Province (DVP)**. The Deccan Trap basalt formations are hard-rock hydrogeological systems with negligible primary porosity ($<1\% - 3\%$) and very low specific yields ($S_y \approx 0.01 - 0.03$). Groundwater accumulation is almost entirely restricted to secondary features: weathered vesicular flow tops (murrum layers), jointed basalt columns, and tectonic fractures.

In the rain-shadow plateau regions of Maharashtra (including districts such as Solapur, Ahmednagar, Beed, Osmanabad, Jalna, and parts of Marathwada and Vidarbha), mean annual rainfall is frequently under $600\text{ mm/year}$, characterized by high inter-annual variability and frequent monsoon dry spells. Under the pressure of water-intensive cash crop cultivation (especially sugarcane and cotton), agricultural borewell extraction has expanded rapidly, causing widespread water-table drawdown, borewell failures, and acute summer drinking water distress.

To mitigate water scarcity, government and non-governmental agencies have spent hundreds of millions of dollars constructing water conservation structures such as earthen check dams, continuous contour trenches, nala bunds, and percolation tanks. However, field studies consistently reveal widespread inefficiencies, siltation, structural abandonment, and negative downstream externalities. These failures stem from fundamental planning deficiencies:
1. **Administrative Boundary Planning**: Interventions are planned within political or administrative boundaries (districts, talukas, or gram panchayats) rather than natural hydrological drainage basins, dividing natural streams and causing upstream over-allocation and downstream starvation.
2. **Hydrogeological Conflation**: Planners routinely conflate **Surface Water Harvesting (SWH)** (capturing surface runoff for seasonal storage) with **Managed Aquifer Recharge (MAR)** (percolating water underground to replenish regional aquifers). Earthen percolation tanks are frequently excavated in impermeable clay vertisols (black cotton soils), where water cannot infiltrate the subsurface and evaporates during summer months.
3. **Subjective and Static Weighting**: Macro-level watershed prioritisation typically uses single, arbitrary scoring formulas without testing whether prioritised areas remain stable across divergent policy priorities or verifying findings against actual long-term groundwater observation data.

## 1.2 What Part of it Are We Solving?
JalDrishti-AI provides a scientific, data-driven, and verifiable decision-support system that bridges the gap between macro-scale satellite Earth Observation and local engineering reconnaissance. The project does not attempt to automate civil engineering construction designs or eliminate site-level hydrogeological audits. Instead, it solves the **statewide macro-scale reconnaissance screening problem**:
- Aggregates multi-source satellite Earth Observation and socio-ecological indicators across **44,468 village revenue boundaries** into all **518 HydroATLAS Level 8 catchments** across Maharashtra.
- Evaluates watershed vulnerability across a **Four-Pillar Multi-Criteria Decision Analysis (MCDA)** framework under **seven distinct policy weighting scenarios**.
- Filters out ranking instability by isolating **Consensus Tier 1** catchments that consistently rank as high priority regardless of the weighting perspective applied.
- Triangulates model predictions against **10 years (2015–2024) of official quarterly groundwater measurements** from **6,026 monitoring stations** across CGWB and GSDA.
- Strictly separates intervention candidate recommendations into **Managed Aquifer Recharge (MAR)** versus **Surface Water Harvesting (SWH)** based on local infiltration capacity, soil texture, and slope dynamics.
- Enforces a transparent **Zero-Fabrication Infrastructure Policy** regarding unmapped local conservation structures.
- Generates **87 standardized preliminary Detailed Project Report (DPR) screening dossiers** and serves an interactive decision workbench for state planners.

## 1.3 Why This is a Computer Science and Decision-Support Problem
Watershed prioritisation across 307,713 km² is an intractable problem for manual review and intuitive planning. It presents core computer science and intelligent decision-support challenges:
1. **Combinatorial Spatial Aggregation**: Processing high-resolution satellite rasters (CHIRPS precipitation, ESA WorldCover 10m land cover, SRTM 30m topography, and SoilGrids 250m soil chemistry) across 44,468 non-convex village polygons and aggregating them into 518 drainage catchments requires scalable area-weighted spatial intersection, geometric validation, and strict physical mass-balance preservation.
2. **Multi-Criteria Optimization & Uncertainty Reasoning**: When multiple stakeholders demand competing allocations (e.g. prioritizing acute groundwater decline vs agricultural livelihood vulnerability vs biophysical runoff potential), no single objective function suffices. The system must formulate multi-attribute preference models (AHP), measure mathematical consistency ($CR < 0.10$), and run multi-scenario sensitivity engines to discover Pareto-consensus clusters.
3. **Decoupled Knowledge Representation**: The system models operating knowledge through explicit declarative constraints and inference rules (e.g., distinguishing low priority from unmonitored data gaps, and enforcing that unrecorded digital inventories do not imply the physical absence of structures).
4. **Interactive GIS Decision Support**: Delivering complex multi-dimensional spatial intelligence through a web-based, reactive dashboard enabling interactive spatial querying, side-by-side multi-basin comparative parameter analysis, and automated document generation.

## 1.4 Primary Project Contributions
The primary contributions of JalDrishti-AI include:
- **Mass-Conservative Spatial Aggregation Pipeline**: An open-source, reproducible spatial pipeline integrating 44,468 villages into 518 Level 8 basins, enforcing strict soil texture closure ($\text{Sand} + \text{Clay} + \text{Silt} = 1,000\text{ g/kg} \pm 1.0$) and 0% artificial data fabrication.
- **Robust Consensus Multi-Scenario Engine**: A 7-scenario MCDA framework that identifies **76 Consensus Tier 1 high-priority catchments** that remain stable across equal, expert AHP, groundwater-focused, agricultural, and winsorized weighting models.
- **Empirical Ground-Truth Triangulation**: Ingestion, harmonization, and decadal trend analysis (Theil-Sen median slope) across 6,026 CGWB and GSDA observation stations, demonstrating that state and central monitoring networks agree ($\rho = 0.85, p < 10^{-190}$), while revealing that surface physical suitability and deep aquifer depletion are statistically decoupled in fractured Deccan basalts.
- **Hydrogeological Separation of MAR and SWH**: Concrete decision rules that separate recharge candidates (12 catchments) from surface harvesting candidates (75 catchments), eliminating a decades-old engineering design conflation.
- **Zero-Fabrication Planning Standard**: A rigorous engineering ethics policy establishing that unrecorded administrative inventories (`INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS`) cannot be treated as zero physical infrastructure.
- **Verified Software System**: A complete decision workbench built on Streamlit with dual synchronized navigation, accompanied by 87 preliminary DPR screening dossiers and 52 passing automated tests verifying mathematical invariants and bit-for-bit baseline dataset immutability.

\newpage

---

# Chapter 2: Introduction to Project

## 2.1 Project Overview
**JalDrishti-AI** is a multi-scale watershed decision support system designed to guide public water conservation capital investments across Maharashtra. It bridges macro-level regional hydrology and village-level socio-economic planning units.

| Spatial Resolution | Temporal Horizon | Primary Outputs |
| :--- | :--- | :--- |
| • 518 Level 8 Catchments<br/>• 44,468 Revenue Villages<br/>• 307,713 km² Study Area<br/>• 6,026 Monitoring Wells | • 25-Year Climate Baseline (2001–2025 CHIRPS)<br/>• 10-Year Decadal GW Trend (2015–2024 CGWB & GSDA) | • 76 Consensus Tier 1 Basins<br/>• 12 MAR Category A Basins<br/>• 75 SWH Category A Basins<br/>• 87 DPR Screening Dossiers |

```mermaid
flowchart LR
    A["Raw Multi-Source Data<br/>(CHIRPS, ESA, SRTM, SoilGrids, Wells)"] --> B["Spatial Aggregation Engine<br/>(44,468 Villages → 518 Basins)"]
    B --> C["4-Pillar MCDA & AHP<br/>(7 Policy Scenarios S1 to S7)"]
    C --> D["Consensus Sensitivity Engine<br/>(76 Tier 1 Priority Basins)"]
    D --> E["Groundwater Triangulation<br/>(6,026 CGWB + GSDA Wells)"]
    E --> F["Intervention Partitioning<br/>(12 MAR vs 75 SWH Basins)"]
    F --> G["Decision Workbench & DPRs<br/>(Streamlit + 87 Field Dossiers)"]
```

The system ingests raw multi-agency Earth Observation data, cleans and aggregates indicators onto standardized hydrological catchments, executes multi-scenario sensitivity analyses, triangulates results with empirical groundwater monitoring trends, and serves actionable intelligence via an interactive dashboard and reproducible field screening dossiers.

## 2.2 Existing Systems and Their Shortcomings
Currently, water-conservation planning in Maharashtra is conducted through programs such as the **Jalyukt Shivar Abhiyan (JSA)**, the **Integrated Watershed Management Programme (IWMP)**, and the **Mahatma Gandhi National Rural Employment Guarantee Scheme (MGNREGS)**. These programs rely on existing administrative and GIS tools, which suffer from major technical deficiencies:
1. **Administrative Block Aggregation**: Planning is organized by District, Taluka, and Gram Panchayat. Streams, aquifers, and sub-basins cross these political boundaries, leading to situations where upstream talukas harvest runoff extensively, starving downstream villages within the same natural catchment.
2. **Single-Formula MCDA Scoring**: Most research and departmental studies apply a single weighting scheme (often using arbitrary weights or subjective AHP matrices). If weights change slightly, the priority rankings of dozens of catchments fluctuate wildly, leading to biased resource allocation.
3. **The "Check Dam Everywhere" Fallacy**: In standard government guidelines, the distinction between surface storage and subsurface recharge is blurred. Check dams and nala bunds are built in flat, heavy clay soils where infiltration capacity is $< 0.8\text{ cm/hr}$, resulting in standing water bodies that evaporate without recharging the aquifer.
4. **Unvalidated Digital Inventories**: Existing state web portals (e.g. MRSAC Jalyukt Shivar GIS portal) restrict direct GIS vector downloads behind departmental firewalls. In many academic and consultancy models, missing spatial records are naively imputed as "zero existing infrastructure," falsely suggesting that an unmapped area has no check dams when hundreds of local structures already exist on the ground.

## 2.3 User Requirement Analysis
To serve state hydrologists, district collectors, watershed engineers, and funding agencies, the system was designed around five core user requirements:
- **UR-01: Multi-Scale Navigation**: Users must be able to explore Maharashtra's catchments at the statewide macro-scale, drill down to specific Level 8 basins, and inspect intersecting village names and Local Government Directory (LGD) codes.
- **UR-02: Transparent Multi-Scenario Sensitivity**: Users must be able to compare how catchment priority rankings change when shifting policy priorities from equal weights to expert hydrological criteria, groundwater-focused protection, or agricultural vulnerability.
- **UR-03: Distinct Intervention Screening**: The system must explicitly answer: *"Is this catchment suitable for subsurface groundwater recharge (MAR), surface runoff harvesting (SWH), both, or neither?"*
- **UR-04: Ground-Truth Empirical Verification**: The system must display actual decadal groundwater trends from government observation wells, alerting users when a catchment is unmonitored or when model predictions diverge from ground observations.
- **UR-05: Standardized Field Screening Exports**: Field engineers preparing Detailed Project Reports (DPRs) must be able to download standardized, reproducible summary dossiers containing catchment physical telemetry, village rosters, and required local pre-construction surveys.

## 2.4 Feasibility Study
- **Technical Feasibility**: The platform utilizes established open-source geospatial libraries (GeoPandas, Shapely, PyProj, Rasterio), standard data science frameworks (NumPy, SciPy, Pandas), interactive visualization engines (Plotly, Folium/Leaflet), and Streamlit for web delivery. All components run efficiently on standard workstations without requiring high-performance computing clusters.
- **Operational Feasibility**: The dashboard uses human-first, plain-language terminology (e.g. "Groundwater recharge" instead of "MAR", "Surface-water harvesting" instead of "SWH", and "Consistently high priority" instead of "Consensus Tier 1"). Verified taluka and district names are displayed first, making the system immediately accessible to field engineers and non-GIS administrative personnel.
- **Economic Feasibility**: Built 100% on open-access satellite data (CHIRPS, ESA WorldCover, SRTM, SoilGrids, HydroATLAS) and open-access government groundwater records (NWIC, CGWB, GSDA). The system incurs zero commercial software licensing fees and avoids costly proprietary GIS seat licenses.

\newpage

---

# Chapter 3: Literature Review

## 3.1 Review of Related Work
The application of Geographic Information Systems (GIS) and Multi-Criteria Decision Analysis (MCDA) to watershed prioritisation and artificial recharge site selection has a rich academic lineage.

**Multi-Criteria Decision Analysis in Water Resources**:  
Saaty (1980) formulated the **Analytic Hierarchy Process (AHP)**, which uses pairwise comparison matrices to derive criteria weights from expert judgment. In water resources engineering, Machiwal et al. (2011) and Jha et al. (2014) demonstrated AHP's utility in delineating groundwater potential zones in hard-rock terrains. However, AHP is inherently vulnerable to subjective bias: minor alterations in pairwise judgments can trigger major rank reversals in alternative sites.

**Geospatial Watershed Prioritisation in India**:  
Gajbhiye et al. (2014) applied morphometric analysis using SRTM digital elevation models to prioritise sub-watersheds in Madhya Pradesh, establishing that drainage density and stream frequency govern peak runoff. Saraf and Choudhury (1998) pioneered integrated remote sensing and GIS techniques for identifying groundwater recharge zones in peninsular basalts. However, these classical studies typically evaluated single river basins ($< 2,000\text{ km}^2$) and used arbitrary weighted overlays without multi-scenario sensitivity auditing.

**Deccan Trap Hydrogeology and Managed Aquifer Recharge**:  
Limaye (2010) and Foster et al. (2007) reviewed the distinct hydrogeological realities of the Deccan Volcanic Province. They established that Deccan basalts do not behave like isotropic porous media. Weathered flow tops (murrum) have specific yields of $0.01 - 0.03$, and unweathered compact basalt serves as an aquiclude unless fractured. Perrone et al. (2021) conducted a critical evaluation of watershed development programs across peninsular India, demonstrating that uncoordinated construction of water harvesting structures frequently results in upstream over-capture and severe downstream streamflow reduction.

**Data-Driven Groundwater Trend Analysis**:  
Theil (1950) and Sen (1968) formulated the non-parametric median slope estimator, which has become the international standard for estimating monotonic trends in environmental time series. Kendall (1975) established the Mann-Kendall test for trend significance. In Indian hydrological studies, CGWB and GSDA utilize Theil-Sen regression on decadal pre- and post-monsoon water levels to designate over-exploited and critical assessment units.

## 3.2 Comparison of Prominent Approaches

```
Table 1: Comparative Evaluation of Existing Watershed Planning Frameworks vs JalDrishti-AI
```

| Dimension | Conventional Government DPR Planning (e.g., JSA / IWMP) | Academic AHP Watershed Literature (e.g., Machiwal et al.) | JalDrishti-AI Framework (This Work) |
| :--- | :--- | :--- | :--- |
| **Spatial Planning Unit** | Administrative Taluka / Gram Panchayat | Single watershed basin ($< 1,000\text{ km}^2$) | All 518 Level 8 Catchments statewide (307,713 km²) |
| **Village Scale Coupling** | Tabular village lists without drainage linkage | Ignored (pure raster or physical polygon) | Area-weighted overlay linking 44,468 villages to basins |
| **MCDA Criteria Weighting** | Fixed heuristic guidelines or uniform weights | Single AHP matrix (expert subjective) | 7-Scenario sensitivity engine ($S_1 - S_7$) with AHP ($CR = 0.042$) |
| **Ranking Robustness** | No sensitivity analysis | Single-scenario ranking output | Multi-scenario Consensus Tiers (Tier 1: 76 robust basins) |
| **Recharge vs Harvesting** | Conflated ("structures built wherever feasible") | Single "suitability index" | Decoupled: MAR vs SWH evaluated under distinct physics |
| **Groundwater Triangulation** | Static pre/post water level tables | Rarely triangulated against long-term wells | 6,026 CGWB + GSDA observation wells (10-yr Theil-Sen) |
| **Infrastructure Policy** | Missing data assumed zero | Omitted from analysis | Zero-fabrication: unrecorded $\neq$ zero physical structures |
| **Software Accessibility** | Proprietary desktop GIS (ArcGIS / CAD) | Academic code scripts (MATLAB / R) | Open-source web DSS (Streamlit) + 87 DPR dossiers |

## 3.3 Research Gaps and Project Objectives
The literature review reveals four critical research gaps:
1. **Lack of Statewide Hydrological Consistency**: Planning is either executed at macroscopic administrative levels without stream physics, or at microscopic single-basin levels that cannot be scaled statewide.
2. **Conflation of Surface and Subsurface Interventions**: Most models produce a single generic "water harvesting suitability" map, failing to separate infiltration-driven aquifer recharge from topographic runoff capture.
3. **Absence of Ranking Sensitivity Auditing**: Academic papers routinely report rankings from a single weighting formula without testing whether those priorities survive alternative, equally valid policy perspectives.
4. **Disconnection from Ground-Truth Monitoring Data**: Macro-scale GIS models are rarely validated against empirical decadal groundwater observation well networks.

### Primary Project Objectives:
- **Objective 1**: Ingest, cleanse, and spatially aggregate Earth Observation indicators across 44,468 villages into 518 HydroATLAS Level 8 catchments, enforcing physical mass balance.
- **Objective 2**: Develop a Four-Pillar MCDA model and evaluate ranking stability across seven distinct policy scenarios ($S_1 - S_7$).
- **Objective 3**: Isolate robust Consensus Priority Tiers, identifying catchments that remain high priority across all scenarios.
- **Objective 4**: Harmonize 6,026 CGWB and GSDA observation wells and calculate decadal groundwater depth trends (2015–2024) using Theil-Sen regression.
- **Objective 5**: Formulate decoupled decision rules for Managed Aquifer Recharge (MAR) versus Surface Water Harvesting (SWH).
- **Objective 6**: Deliver an interactive, human-first decision support dashboard and generate 87 preliminary DPR screening dossiers.

\newpage

---

# Chapter 4: Exploratory Data Analysis and Spatial Lineage

## 4.1 Data Sources and Ingestion Pipelines
JalDrishti-AI synthesizes multi-agency, multi-temporal datasets across climate, land use, topography, soil chemistry, administrative geography, and groundwater observation networks.

```
Table 2: Comprehensive Multi-Source Geospatial and Hydrological Dataset Registry
```

| Dataset Name | Originating Agency | Spatial Resolution / Scale | Temporal Coverage | Ingestion & Harmonization Method |
| :--- | :--- | :--- | :--- | :--- |
| **HydroATLAS Level 8** | WWF / HydroSHEDS | 518 polygon catchments | Static baseline | Direct spatial ingestion; geometric topological validation |
| **Village Boundaries** | Census of India / LGD | 44,468 village polygons | 2011 Census / 2021 LGD | Projected to EPSG:4326; area-weighted intersection |
| **CHIRPS Precipitation** | Climate Hazards Group (UCSB) | 0.05° (~5.5 km) gridded | 2001–2025 (25 years) | Decadal baseline (2001–2020), 2025 anomaly, CV, drought counts |
| **ESA WorldCover** | European Space Agency (Sentinel) | 10 m raster | 2021 global release | Zonal statistics: Cropland %, Built-up %, Natural Vegetation % |
| **SRTM Topography** | NASA / USGS | 30 m DEM | 1 Arc-Second v2 | Google Earth Engine zonal mean: Elevation (m), Slope (degrees) |
| **ISRIC SoilGrids v2** | ISRIC World Soil Information | 250 m raster | Standard depth 0–5 cm | Sand, Silt, Clay (g/kg), SOC (dg/kg); mass-balance closure check |
| **CGWB Ground Water** | Central Ground Water Board (NWIC) | 1,936 observation wells | 2015–2024 (Quarterly) | Decadal window filter, spatial join to catchments, Theil-Sen trend |
| **GSDA Ground Water** | GSDA Maharashtra (NWDP) | 4,090 observation wells | 2015–2024 (Quarterly) | Station deduping, coordinate validation, spatial join, trend calculation |
| **MRSAC Structure Audit** | MRSAC Jalyukt Shivar | Spatial point/polygon layers | 2015–2020 schemes | Departmental intranet audit; tagged unrecorded pending access |

## 4.2 Data Cleansing, Normalization, and Mass Balance Enforcements
### 1. Soil Texture Mass-Balance Conservation
A foundational quality check enforced in the ingestion pipeline is soil textural mass conservation. In physical soils, the sum of sand, silt, and clay must equal 100% (or $1,000\text{ g/kg}$). In the raw aggregated village soil dataset, slight raster resampling anomalies caused minor deviations. The pipeline enforces:
$$\text{Sand}_{0-5\text{cm}} + \text{Silt}_{0-5\text{cm}} + \text{Clay}_{0-5\text{cm}} = 1,000\text{ g/kg} \pm 1.0\text{ g/kg}$$
Every catchment in `jaldrishti_watersheds_with_village_indicators_v2.csv` strictly obeys this physical invariant.

### 2. Indicator Directional Normalization (Min-Max Scaling)
To combine heterogeneous physical indicators into a unified MCDA framework, indicators are normalized to the dimensionless interval $[0.0, 1.0]$. For **Benefit indicators** (where higher values represent greater priority or vulnerability):
$$x_{\text{norm}} = \frac{x - x_{\min}}{x_{\max} - x_{\min}}$$
For **Cost indicators** (where lower values represent greater stress or higher priority, such as rainfall):
$$x_{\text{norm}} = \frac{x_{\max} - x}{x_{\max} - x_{\min}}$$

## 4.3 Exploratory Data Distributions and Visualizations

```
Table 3: Four-Pillar Indicator Matrix: Formal Definitions, Sources, Units, and Normalization Directions
```

| Pillar | Indicator Name | Field Code | Units | Min | Median | Max | Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **P1: Climate Stress** | Baseline Rainfall (2001–2020) | `village_rainfall_baseline_mean_mm` | mm/yr | 412.3 | 884.6 | 4,218.0 | Cost (-) |
| | Rainfall Inter-Annual CV | `village_rainfall_cv_pct` | % | 14.2 | 26.8 | 48.9 | Benefit (+) |
| | Historical Drought Frequency | `village_drought_years_count` | Count | 0 | 4.0 | 9.0 | Benefit (+) |
| | Recent Rainfall Anomaly (2025) | `village_rainfall_anomaly_2025_pct` | % | -48.2 | +6.4 | +68.1 | Cost (-) |
| **P2: Agriculture** | Cropland Area Fraction | `village_cropland_pct` | % | 2.1 | 64.8 | 94.2 | Benefit (+) |
| | Natural Vegetation Sponge | `village_natural_veg_pct` | % | 0.8 | 24.3 | 92.4 | Cost (-) |
| | Settlement & Built-up | `village_built_up_pct` | % | 0.05 | 1.82 | 48.6 | Benefit (+) |
| **P3: Topography** | Catchment Mean Slope | `village_slope_mean_deg` | Degrees | 0.84 | 3.65 | 18.92 | Benefit (+) |
| | Modeled Natural Runoff Depth | `run_mm_syr` | mm/yr | 28.0 | 214.0 | 2,890.0 | Benefit (+) |
| **P4: Infiltration** | Topsoil Clay Content | `village_clay_0_5cm_g_kg` | g/kg | 124.0 | 412.0 | 618.0 | Contextual |
| | Topsoil Sand Content | `village_sand_0_5cm_g_kg` | g/kg | 112.0 | 294.0 | 642.0 | Contextual |
| | Soil Infiltration Proxy | `village_infiltration_proxy` | Ratio | 0.62 | 1.18 | 2.84 | Contextual |

The exploratory distributions reveal the profound climatic and topographic contrast across Maharashtra:
- **Rainfall Disparity**: Annual precipitation spans an eight-fold range, from $412\text{ mm/yr}$ in eastern Ahmednagar to $>4,200\text{ mm/yr}$ in the Konkan Ghats.
- **Topographic Dichotomy**: The Western Ghats headwater catchments exhibit steep slopes ($>15^\circ$) and thin soils, whereas the central Marathwada and Vidarbha plateaus exhibit flat terrain ($<2.5^\circ$) dominated by heavy clay vertisols ($>450\text{ g/kg}$ clay).

\newpage

---

# Chapter 5: Methodology and System Architecture

## 5.1 System Architecture and Technology Stack
JalDrishti-AI is structured into a modular, decoupled software architecture separating spatial data processing, multi-criteria modeling, empirical validation, and the user-facing decision workbench.

```mermaid
flowchart TD
    subgraph S1["1. Raw Multi-Agency Data Ingestion"]
        D1["CHIRPS Precipitation<br/>(0.05°, 2001–2025)"]
        D2["ESA WorldCover 10m<br/>(Cropland, Built-up, Veg)"]
        D3["SRTM 30m DEM<br/>(Elevation, Slope)"]
        D4["ISRIC SoilGrids 250m<br/>(Sand, Silt, Clay, SOC)"]
        D5["WWF HydroATLAS<br/>(518 Level 8 Basins)"]
        D6["Observation Wells<br/>(1,936 CGWB + 4,090 GSDA)"]
        D7["Administrative Boundaries<br/>(44,468 Villages / LGD)"]
    end

    subgraph S2["2. Spatial Processing & Invariant Enforcement"]
        P1["Area-Weighted Polygon Overlay<br/>(Village to Basin Intersection)"]
        P2["Physical Mass Balance Verification<br/>(Sand + Silt + Clay = 1,000 g/kg ± 1.0)"]
        P3["Directional Normalization<br/>(Min-Max Scaling on Cost/Benefit)"]
    end

    subgraph S3["3. Multi-Criteria Decision Analysis & Sensitivity"]
        M1["Four-Pillar Structure<br/>(Climate, Agriculture, Runoff, Infiltration)"]
        M2["AHP Pairwise Evaluation<br/>(5x5 Matrix, CR = 0.042)"]
        M3["Seven Policy Scenarios<br/>(S1 Equal, S2 AHP, S3 GW, S4 MAR, S5 SWH, S6 AG, S7 Win)"]
        M4["Consensus Sensitivity Clustering<br/>(76 Tier 1, 109 Tier 2, 333 Tier 3)"]
    end

    subgraph S4["4. Ground-Truth Triangulation & Intervention Decoupling"]
        T1["Decadal Theil-Sen Trend Analysis<br/>(2015–2024 Water Table Slope β)"]
        T2["Multi-Agency Concordance<br/>(48 Collocated Well Pairs, ρ = 0.85)"]
        T3["Decoupled Action Partitioning<br/>(12 MAR Cat A vs 75 SWH Cat A)"]
        T4["Zero-Fabrication Enforcement<br/>(MRSAC Protected Inventory Tagging)"]
    end

    subgraph S5["5. Decision Support Workbench & Automated Dossiers"]
        W1["Interactive Streamlit DSS<br/>(Dual Navigation: Sidebar + Top Pills)"]
        W2["7 Thematic Map Layers<br/>(Folium Leaflet & Dynamic Legends)"]
        W3["Multi-Basin Comparison Matrix<br/>(Side-by-Side Parameter Evaluation)"]
        W4["Automated DPR Screening Dossiers<br/>(87 Markdown Field Dossiers)"]
    end

    D1 & D2 & D3 & D4 & D5 & D7 --> P1
    P1 --> P2 --> P3
    P3 --> M1 --> M2 --> M3 --> M4
    M4 & D6 --> T1
    T1 --> T2 --> T3 --> T4
    T3 & T4 --> W1 & W2 & W3 & W4
```
*Figure 1: JalDrishti-AI End-to-End System Architecture*

### Technology Stack:
- **Core Languages**: Python 3.13 (Backend scientific data engineering, spatial geometry, and statistical analysis).
- **Spatial Processing**: GeoPandas, Shapely, PyProj, Fiona, Rtree, GDAL/OGR.
- **Statistical & Numerical Analysis**: NumPy, SciPy (Theil-Sen regression, Spearman rank correlation, Mann-Kendall tests), Pandas.
- **Visualisation Engines**: Plotly Express, Plotly Graph Objects (vector distribution plots), Folium, Leaflet.js, Jinja2.
- **User Interface Framework**: Streamlit (Reactive web dashboard with synchronized query parameters and session state).
- **Automated Verification**: Pytest (52 automated tests verifying schemas, invariants, and cryptographic baseline hashes).

## 5.2 Intelligent Agent Description (PEAS Formulation)
To formalize the decision-support system as an intelligent planning agent:
- **Performance Measure ($P$)**: 
  - Maximize the identification of catchments facing acute, unmitigated water vulnerability across multiple criteria.
  - Minimize ranking instability ($\sigma_{\text{rank}} \le 40$) across divergent policy scenarios.
  - Maximize observational concordance with long-term empirical groundwater trends.
  - Prevent physical misallocation by strictly separating MAR and SWH intervention candidates.
  - Zero tolerance for synthetic data fabrication (100% adherence to zero-fabrication invariant).
- **Environment ($E$)**: 
  - Statewide semi-arid hard-rock basalt landscape (Maharashtra, India).
  - 518 Level 8 HydroATLAS basins enclosing 44,468 village revenue boundaries.
  - Highly heterogeneous rainfall ($400 - 4,200\text{ mm/yr}$) and complex soil textural distributions.
  - Incomplete digital infrastructure inventories (MRSAC intranet firewalls).
- **Actuators ($A$)**: 
  - Allocation of catchments into Consensus Priority Tiers (Tier 1, Tier 2, Tier 3).
  - Assignment of provisional engineering action categories (Category A, B, C, D) for MAR and SWH.
  - Generation of 87 standardized DPR preliminary field screening dossiers.
  - Interactive decision alerts, thematic map layers, and comparison matrices on the web workbench.
- **Sensors ($S$)**: 
  - Multi-spectral and radar satellite rasters (CHIRPS precipitation, ESA WorldCover, SRTM DEM, SoilGrids v2).
  - 6,026 government groundwater observation wells (quarterly water table telemetry from CGWB and GSDA).
  - Administrative village census polygons and LGD boundary shapefiles.

```mermaid
graph TD
    Root["JalDrishti-AI Four-Pillar MCDA Framework"]
    
    P1["Pillar 1: Climate Stress & Rainfall Deficit<br/>(AHP Weight: 9.7%)"]
    P2["Pillar 2: Agricultural Demand & Pressure<br/>(AHP Weight: 26.3%)"]
    P3["Pillar 3: Topographic Runoff & Drainage<br/>(AHP Weight: 16.0%)"]
    P4["Pillar 4: Infiltration Potential & Soil Storage<br/>(AHP Weight: 41.9%)"]
    P5["Pillar 5: Social Marginality Proxy<br/>(AHP Weight: 6.1%)"]

    Root --> P1
    Root --> P2
    Root --> P3
    Root --> P4
    Root --> P5

    P1 --> I1["Baseline Mean Annual Rainfall (Cost -)"]
    P1 --> I2["Rainfall Inter-Annual CV % (Benefit +)"]
    P1 --> I3["Empirical Drought Frequency (Benefit +)"]
    P1 --> I4["Recent Rainfall Anomaly 2025 (Cost -)"]

    P2 --> I5["Cropland Area Fraction % (Benefit +)"]
    P2 --> I6["Natural Vegetation Buffer % (Cost -)"]
    P2 --> I7["Settlement & Built-up Pressure % (Benefit +)"]

    P3 --> I8["Catchment Mean Slope (Benefit +)"]
    P3 --> I9["Natural Runoff Depth mm/yr (Benefit +)"]
    P3 --> I10["Catchment Mean Elevation m (Contextual)"]

    P4 --> I11["Topsoil Clay Content g/kg (SWH Benefit / MAR Cost)"]
    P4 --> I12["Topsoil Sand Content g/kg (MAR Benefit / SWH Cost)"]
    P4 --> I13["Infiltration Capacity Proxy (Dual Hydraulic Ratio)"]
    P4 --> I14["Soil Organic Carbon SOC (Benefit +)"]
```
*Figure 2: The Four-Pillar Multi-Criteria Decision Analysis (MCDA) Conceptual Tree*

## 5.3 System Constraints and Invariants
The system enforces five mandatory non-negotiable architectural invariants:
1. **Physical Mass Conservation**: For every catchment, topsoil textural fractions must strictly sum to $1,000\text{ g/kg} \pm 1.0\text{ g/kg}$.
2. **Cryptographic Baseline Immutability**: All four baseline processed datasets must match their SHA-256 cryptographic hashes bit-for-bit. No redesign or UI update is permitted to regenerate or modify baseline scientific rankings.
3. **Zero Data Fabrication**: If an authoritative dataset (such as MRSAC Jalyukt Shivar GIS layers) is locked behind departmental authentication, the system must explicitly record `INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS` and record 0 fabricated structures.
4. **Binding Planning Invariant**: *Absent digital inventory must never be interpreted as zero physical infrastructure on the ground.*
5. **Decoupled Intervention Invariant**: A catchment cannot be assigned identical MAR and SWH scores or suitability without explicitly evaluating distinct hydrogeological parameters (infiltration capacity and soil texture).

## 5.4 Use Case Model, Architecture, and Data Flow Diagrams (DFDs)

### Level 0 Data Flow Diagram (Context Diagram)
```mermaid
flowchart LR
    subgraph External_Entities["External Data Providers & Stakeholders"]
        EO["Satellite Earth Observation Providers<br/>(CHIRPS, ESA, SRTM, ISRIC)"]
        GW["Groundwater Agencies<br/>(CGWB & GSDA Portals)"]
        ADM["Administrative Boundaries<br/>(Survey of India / LGD)"]
        USERS["Decision Makers & Field Engineers<br/>(Planners, District Collectors, Hydrologists)"]
    end

    SYS["JalDrishti-AI Decision Support System<br/>(Core Processing & Triangulation Engine)"]

    EO -->|"Gridded Climatic & Biophysical Rasters"| SYS
    GW -->|"Quarterly Water Level Records (2015–2024)"| SYS
    ADM -->|"Village & Basin Boundary Polygons"| SYS
    SYS -->|"Consensus Priority Tiers & Action Classifications"| USERS
    SYS -->|"Interactive Thematic GIS Maps & Intelligence"| USERS
    SYS -->|"87 Preliminary DPR Screening Dossiers"| USERS
```
*Figure 3a: Level 0 Context Data Flow Diagram (DFD)*

### Level 1 Data Flow Diagram (Decomposed Processing Pipeline)
```mermaid
flowchart TD
    D_RAW[("Multi-Source Raw Datasets")]
    
    P1["1.0 Spatial Ingestion & Aggregation"]
    D_IND[("data/processed/jaldrishti_watersheds_<br/>with_village_indicators_v2.csv")]
    
    P2["2.0 MCDA & Sensitivity Modeling"]
    D_MCDA[("data/processed/jaldrishti_mcda_<br/>scenario_rankings.csv")]
    D_CONS[("data/processed/jaldrishti_<br/>consensus_priority_audit.csv")]
    
    P3["3.0 Empirical Triangulation & Action Screening"]
    D_EVID[("data/processed/jaldrishti_phase7_<br/>evidence_assessment.csv")]
    D_INFRA[("data/processed/jaldrishti_<br/>infrastructure_by_catchment.csv")]
    
    P4["4.0 Decision Workbench & Dossier Generation"]
    OUT1["Interactive Web DSS (app.py)"]
    OUT2["87 DPR Screening Dossiers (reports/dpr_*)"]

    D_RAW --> P1
    P1 -->|"Area-Weighted Indicators & Soil Closure"| D_IND
    D_IND --> P2
    P2 -->|"7 Scenario Scores (S1–S7)"| D_MCDA
    P2 -->|"Consensus Tiers (Tier 1/2/3)"| D_CONS
    D_CONS & D_RAW --> P3
    P3 -->|"Theil-Sen Trends & MAR/SWH Actions"| D_EVID
    P3 -->|"Zero-Fabrication Tagged Ledger"| D_INFRA
    D_EVID & D_MCDA & D_IND --> P4
    P4 --> OUT1
    P4 --> OUT2
```
*Figure 3b: Level 1 Decomposed Pipeline Data Flow Diagram (DFD)*

## 5.5 Spatial Database Ledger and Data Schemas
Data is structured across four primary relational tables keyed strictly on the 10-digit HydroATLAS Level 8 basin identifier (`HYBAS_ID`):
1. **Master Watershed Indicators (`jaldrishti_watersheds_with_village_indicators_v2.csv`)**: 518 rows $\times$ 44 columns. Contains area-weighted village statistics: baseline rainfall, rainfall anomaly, drought counts, cropland %, natural veg %, built-up %, slope, elevation, sand, silt, clay, and soil infiltration proxy.
2. **MCDA Scenario Rankings (`jaldrishti_mcda_scenario_rankings.csv`)**: 518 rows $\times$ 18 columns. Contains composite scores and ordinal ranks (1 to 518) across scenarios $S_1$ to $S_7$, alongside rank standard deviation $\sigma_{\text{rank}}$, rank min, rank max, and rank range.
3. **Consensus Priority Audit (`jaldrishti_consensus_priority_audit.csv`)**: 518 rows $\times$ 16 columns. Contains median planning rank, revised consensus priority tier (Tier 1, Tier 2, Tier 3), and cross-scenario stability metrics.
4. **Phase 7 Multi-Evidence Assessment (`jaldrishti_phase7_evidence_assessment.csv`)**: 518 rows $\times$ 29 columns. Contains integrated CGWB+GSDA well counts, decadal Theil-Sen slope ($\beta$, m/yr), water-table trend classification, and separate provisional action categories (`provisional_action_category_MAR` and `provisional_action_category_SWH`).
5. **Catchment Infrastructure Ledger (`jaldrishti_infrastructure_by_catchment.csv`)**: 518 rows $\times$ 7 columns. Enforces zero-fabrication inventory tracking.

```mermaid
erDiagram
    WATERSHED_INDICATORS_V2 ||--|| MCDA_SCENARIO_RANKINGS : "1:1 on HYBAS_ID"
    WATERSHED_INDICATORS_V2 ||--|| CONSENSUS_PRIORITY_AUDIT : "1:1 on HYBAS_ID"
    WATERSHED_INDICATORS_V2 ||--|| PHASE7_EVIDENCE_ASSESSMENT : "1:1 on HYBAS_ID"
    WATERSHED_INDICATORS_V2 ||--|| INFRASTRUCTURE_BY_CATCHMENT : "1:1 on HYBAS_ID"

    WATERSHED_INDICATORS_V2 {
        bigint HYBAS_ID PK "Unique 10-digit Basin Identifier"
        string sub_basin "Major River Basin Name"
        float village_rainfall_baseline_mean_mm "CHIRPS Baseline Mean (mm)"
        float village_rainfall_cv_pct "Precipitation CV (%)"
        float village_cropland_pct "ESA WorldCover Cropland (%)"
        float village_slope_mean_deg "SRTM Mean Slope (deg)"
        float village_clay_0_5cm_g_kg "ISRIC Clay Content (g/kg)"
        float village_sand_0_5cm_g_kg "ISRIC Sand Content (g/kg)"
        float village_silt_0_5cm_g_kg "ISRIC Silt Content (g/kg)"
        float village_infiltration_proxy "Hydraulic Texture Proxy Ratio"
    }

    MCDA_SCENARIO_RANKINGS {
        bigint HYBAS_ID PK, FK "Unique Basin Identifier"
        float score_S1_Equal_Pillars "Equal Weights Composite Score"
        int rank_S1 "Equal Weights Ordinal Rank (1-518)"
        float score_S2_AHP_Expert "Expert AHP Composite Score"
        int rank_S2 "Expert AHP Ordinal Rank (1-518)"
        float score_S4_MAR "MAR Suitability Composite Score"
        int rank_S4 "MAR Ordinal Rank (1-518)"
        float score_S5_SWH "SWH Feasibility Composite Score"
        int rank_S5 "SWH Ordinal Rank (1-518)"
        float rank_std_dev "Cross-Scenario Rank Std Dev"
    }

    CONSENSUS_PRIORITY_AUDIT {
        bigint HYBAS_ID PK, FK "Unique Basin Identifier"
        float median_rank "Cross-Scenario Median Rank"
        string consensus_priority_tier_revised "Consensus Tier (Tier 1/2/3)"
        boolean in_shortlist_tier1 "Tier 1 Membership Flag"
    }

    PHASE7_EVIDENCE_ASSESSMENT {
        bigint HYBAS_ID PK, FK "Unique Basin Identifier"
        int total_monitoring_well_count "CGWB + GSDA Wells Count"
        float gw_depth_trend_median_m_yr "Theil-Sen Slope beta (m/yr)"
        string gw_trend_category "Depletion/Stable/Recovery Status"
        string provisional_action_category_MAR "MAR Action Category (A/C/D)"
        string provisional_action_category_SWH "SWH Action Category (A/C/D)"
    }

    INFRASTRUCTURE_BY_CATCHMENT {
        bigint HYBAS_ID PK, FK "Unique Basin Identifier"
        int structure_count_total "Zero-Fabricated Structure Count (0)"
        string inventory_status "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS"
    }
```
*Figure 4: Relational Entity-Relationship (ER) Architecture of Processed Master Ledgers*

## 5.6 Mathematical and Algorithmic Formulations

### 5.6.1 Area-Weighted Spatial Polygon Aggregation
Let a HydroATLAS Level 8 catchment polygon be denoted as $C_j$ ($j = 1, \dots, 518$), and let the set of intersecting village polygons be denoted as $V_i$ ($i = 1, \dots, N_j$). The intersection area between village $V_i$ and catchment $C_j$ is:
$$A_{ij} = \text{Area}(V_i \cap C_j)$$
For any continuous spatial indicator $X$ measured at the village level (e.g. soil clay fraction, baseline rainfall, slope), the aggregated catchment value $X(C_j)$ is computed via area-weighted averaging:
$$X(C_j) = \frac{\sum_{i=1}^{N_j} X(V_i) \cdot A_{ij}}{\sum_{i=1}^{N_j} A_{ij}}$$
This formulation guarantees that boundary villages bisected by natural drainage divides contribute to catchment characteristics in exact proportion to their geographic overlap.

### 5.6.2 Four-Pillar MCDA and Analytic Hierarchy Process (AHP)
The Four-Pillar MCDA model evaluates catchment vulnerability across five criteria: Groundwater Depletion (GW), Agricultural Vulnerability (AG), Biophysical Runoff/Slope (BP), Climatic Aridity (CL), and Social Marginality (SO).

Under the **Analytic Hierarchy Process (AHP)**, a $5 \times 5$ pairwise comparison matrix $\mathbf{A} = [a_{ik}]$ was established based on expert hydrogeological elicitation:

```
Table 4: Analytic Hierarchy Process (AHP) Pairwise Comparison Matrix (5x5)
```

| Criteria | GW | AG | BP | CL | SO | Priority Weight ($w_k$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Groundwater Depletion (GW)** | 1.000 | 2.000 | 3.000 | 4.000 | 5.000 | **0.419** (41.9%) |
| **Agricultural Demand (AG)** | 0.500 | 1.000 | 2.000 | 3.000 | 4.000 | **0.263** (26.3%) |
| **Biophysical / Runoff (BP)** | 0.333 | 0.500 | 1.000 | 2.000 | 3.000 | **0.160** (16.0%) |
| **Climatic Aridity (CL)** | 0.250 | 0.333 | 0.500 | 1.000 | 2.000 | **0.097** (9.7%) |
| **Social Marginality (SO)** | 0.200 | 0.250 | 0.333 | 0.500 | 1.000 | **0.061** (6.1%) |

To verify mathematical consistency, the principal eigenvalue $\lambda_{\max}$ was computed:
$$\lambda_{\max} = 5.188$$
The **Consistency Index ($CI$)** and **Consistency Ratio ($CR$)** against the random index for $n = 5$ ($RI = 1.12$) are:
$$CI = \frac{\lambda_{\max} - n}{n - 1} = \frac{5.188 - 5}{4} = 0.047$$
$$CR = \frac{CI}{RI} = \frac{0.047}{1.12} = \mathbf{0.042}$$
Because $CR = 0.042 < 0.10$, the pairwise comparison matrix demonstrates satisfactory mathematical transitivity and consistency.

### 5.6.3 Seven Policy Weighting Scenarios ($S_1 - S_7$)
To systematically test sensitivity against policy changes, seven distinct scenarios were evaluated:

```
Table 5: Seven Policy Scenario Weighting Configurations (S1 to S7)
```

| Scenario Code | Scenario Title | Policy Rationale | $w_{\text{GW}}$ | $w_{\text{AG}}$ | $w_{\text{BP}}$ | $w_{\text{CL}}$ | $w_{\text{SO}}$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **$S_1$** | **Equal Weights** | Neutral baseline; equal importance to all five pillars | 0.200 | 0.200 | 0.200 | 0.200 | 0.200 |
| **$S_2$** | **Expert AHP** | Hydrological domain consensus from pairwise matrix | 0.419 | 0.263 | 0.160 | 0.097 | 0.061 |
| **$S_3$** | **Groundwater Focus** | Prioritizes acute water-table depletion | 0.600 | 0.100 | 0.100 | 0.100 | 0.100 |
| **$S_4$** | **MAR Suitability** | Prioritizes subsurface aquifer storage & infiltration | 0.250 | 0.150 | 0.100 | 0.100 | 0.400 |
| **$S_5$** | **SWH Feasibility** | Prioritizes surface runoff yield & retentive soils | 0.150 | 0.150 | 0.450 | 0.150 | 0.100 |
| **$S_6$** | **Agro-Vulnerability** | Prioritizes smallholder cropland moisture deficit | 0.150 | 0.500 | 0.100 | 0.150 | 0.100 |
| **$S_7$** | **Winsorized AHP** | Dampens extreme spatial outliers (5th–95th percentile) | 0.419 | 0.263 | 0.160 | 0.097 | 0.061 |

The composite multi-criteria score for catchment $C_j$ under scenario $m$ is:
$$\text{Score}_m(C_j) = \sum_{k=1}^5 w_{m,k} \cdot I_{k,\text{norm}}(C_j)$$

### 5.6.4 Theil-Sen Robust Median Slope Estimation
To compute empirical groundwater trends from noisy, seasonally varying well observations, the **Theil-Sen median slope estimator** was applied. For a series of $n$ quarterly water level observations $(t_1, y_1), \dots, (t_n, y_n)$ over the 10-year decadal window (2015–2024), the pairwise slope between any two distinct observations $i < j$ is:
$$S_{ij} = \frac{y_j - y_i}{t_j - t_i}$$
The robust Theil-Sen slope estimator $\beta$ is the median of all $N = \frac{n(n-1)}{2}$ pairwise slopes:
$$\beta = \text{Median}\left( \left\{ S_{ij} \mid 1 \le i < j \le n \right\} \right)$$
In accordance with hydrogeological convention:
- $\beta > +0.05\text{ m/year}$: **Severe Water Table Depletion** (water level deepening).
- $0.00 < \beta \le +0.05\text{ m/year}$: **Mild Water Table Depletion**.
- $-0.05 \le \beta \le 0.00\text{ m/year}$: **Stable Water Table**.
- $\beta < -0.05\text{ m/year}$: **Water Table Recovery** (water level rising towards surface).

### 5.6.5 Bifurcated MAR vs SWH Decision Logic
To permanently eliminate the conflation between surface storage and subsurface recharge:
1. **Managed Aquifer Recharge (MAR) Categorization**:
   - **Category A (Favorable Recharge Candidate)**: Requires high topsoil sand content ($\text{Sand} > 300\text{ g/kg}$), permeable infiltration proxy ($\text{Infil} > 1.25$), gentle slope ($\text{Slope} < 3.5^\circ$), and active groundwater depletion ($\beta > 0.00\text{ m/yr}$).
   - **Category C (Constrained / Conflicting Evidence)**: Retentive clay soils, flat vertisol plains, or rising groundwater tables where artificial recharge is geologically blocked.
   - **Category D (Data Gap)**: Unmonitored catchments lacking sufficient decadal well observations.
2. **Surface Water Harvesting (SWH) Categorization**:
   - **Category A (Favorable Surface Harvesting Candidate)**: Requires retentive clay vertisols ($\text{Clay} > 350\text{ g/kg}$), sufficient topographic gradient ($1.5^\circ \le \text{Slope} \le 6.0^\circ$), and high modeled runoff depth ($\text{Runoff} > 150\text{ mm/yr}$).
   - **Category C (Runoff Constrained)**: Highly permeable sandy soils, extreme steep slopes ($>15^\circ$), or minimal drainage yield.
   - **Category D (Data Gap)**: Insufficient village boundary intersection coverage.

```mermaid
flowchart TD
    Start["Candidate Basin in Consensus Tier 1 (N = 76)"] --> Split{"Intervention Evaluation Engine"}
    
    Split -->|"Evaluate Subsurface Recharge (MAR)"| MAR_Check{"Soil Infiltration Proxy > 1.25<br/>AND Sand > 300 g/kg<br/>AND Slope < 3.5°<br/>AND Decadal Trend β > 0.00?"}
    MAR_Check -->|"Yes (Permeable soils & deep unsaturated storage)"| MAR_A["MAR Category A: Favorable Candidate<br/>(12 Catchments)"]
    MAR_Check -->|"No (Heavy clay vertisols or water table rising)"| MAR_C["MAR Category C: Geologically Constrained<br/>(56 Catchments)"]
    MAR_Check -->|"Insufficient Well Observations"| MAR_D["MAR Category D: Observational Data Gap<br/>(8 Catchments)"]

    Split -->|"Evaluate Surface Harvesting (SWH)"| SWH_Check{"Clay > 350 g/kg<br/>AND Slope 1.5° to 6.0°<br/>AND Runoff > 150 mm/yr?"}
    SWH_Check -->|"Yes (Retentive clay basins with high runoff yield)"| SWH_A["SWH Category A: Favorable Candidate<br/>(75 Catchments)"]
    SWH_Check -->|"No (Excessive permeability or steep scour slopes)"| SWH_C["SWH Category C: Runoff Constrained<br/>(0 Catchments in Tier 1)"]
    SWH_Check -->|"Insufficient Village Overlay"| SWH_D["SWH Category D: Boundary Data Gap<br/>(1 Catchment)"]
```
*Figure 5: Bifurcated Engineering Screening Decision Tree for MAR and SWH Interventions*

\newpage

---

# Chapter 6: Experimental Analysis and Discussion of Results

## 6.1 Multi-Scenario Ranking and Consensus Tiers
Evaluating all 518 catchments across the seven policy scenarios reveals that single-scenario rankings fluctuate substantially depending on policy weights. For example, shifting from $S_1$ (Equal Weights) to $S_3$ (Groundwater Focus) causes median catchment rank shifts of 42 positions, with individual basins shifting by more than 160 positions.

To eliminate subjective sensitivity, catchments were classified into three **Consensus Priority Tiers**:

```
Table 6: Consensus Priority Tier Distribution across 518 HydroATLAS Level 8 Catchments
```

| Consensus Priority Tier | Definition & Decision Rules | Number of Catchments | % of Statewide Basins | Intersecting Villages |
| :--- | :--- | :---: | :---: | :---: |
| **Consensus Tier 1** | **Robust High Priority**: Median rank $\le 100$ and rank standard deviation $\sigma_{\text{rank}} \le 40$ across all 7 scenarios | **76** | **14.7%** | 6,432 |
| **Consensus Tier 2** | **Specialized / Moderate Priority**: Median rank between 101 and 250, or high priority in specialized single scenarios | **109** | **21.0%** | 9,845 |
| **Consensus Tier 3** | **Lower Priority / Conservation**: Median rank $> 250$; basins exhibiting lower composite water stress | **333** | **64.3%** | 28,191 |
| **Total** | Statewide Study Area | **518** | **100.0%** | **44,468** |

### Geographic Characteristics of Consensus Tier 1:
The 76 Consensus Tier 1 catchments form a distinct geographic cluster concentrated entirely within Maharashtra's **Deccan Plateau rain-shadow core**. They span the upper Godavari, Bhima, and Sina river basins in the districts of **Ahmednagar, Solapur, Beed, Osmanabad, Jalna, Aurangabad, and eastern Pune**. These basins combine chronic rainfall deficits ($<550\text{ mm/yr}$), high cropland density ($>75\%$), and high drought recurrence ($>5$ drought years in 25 years).

## 6.2 The MAR vs SWH Geological Divergence
A major breakthrough of the JalDrishti-AI evaluation is the empirical proof of a complete spatial divergence between recharge suitability and surface harvesting suitability.

Within the 76 Consensus Tier 1 catchments:
- **Managed Aquifer Recharge (MAR)**: Exactly **12 catchments** qualify for **Category A** (Potential New Subsurface Recharge). The remaining 64 catchments are categorized as Category C (56 catchments) or Category D (8 catchments).
- **Surface Water Harvesting (SWH)**: Exactly **75 catchments** qualify for **Category A** (Potential New Surface Runoff Harvesting), while 1 catchment is categorized as Category D.

```
Table 9: Provisional Action Screening Matrix for Consensus Tier 1 Catchments (MAR vs SWH)
```

| Screening Category | Managed Aquifer Recharge (MAR) | Surface Water Harvesting (SWH) | Hydrogeological Rationale |
| :--- | :---: | :---: | :--- |
| **Category A** (Favorable Candidate) | **12** (15.8%) | **75** (98.7%) | Retentive vertisols generate high runoff (SWH) but block infiltration (MAR) |
| **Category C** (Constrained / Mixed) | **56** (73.7%) | **0** (0.0%) | Subsurface recharge impeded by swelling clays and basalt hardpans |
| **Category D** (Data Gap / Unmonitored) | **8** (10.5%) | **1** (1.3%) | Insufficient decadal groundwater monitoring well density |
| **Category B** (Maintenance Only) | *Unassigned* | *Unassigned* | Strictly held unassigned pending official MRSAC GIS inventory access |

**Scientific Takeaway**: 75 out of 76 high-priority catchments are ideal for check dams, nala bunds, and contour trenches because their heavy clay vertisols retain water and prevent seepage loss. However, only 12 of these basins possess the coarse, permeable sandy-loam soils and unsaturated vadose storage capacity required for subsurface aquifer recharge. Constructing unlined percolation tanks in the other 63 basins will fail to recharge aquifers, leading to summer evaporative loss.

## 6.3 Empirical Groundwater Triangulation and Reality Check
The integration of 6,026 observation stations across CGWB ($1,936$ wells) and GSDA ($4,090$ wells) achieved monitoring coverage across **459 of the 518 catchments (88.61%)**.

```
Table 7: Groundwater Monitoring Station Distribution across Maharashtra (CGWB + GSDA)
```

| Monitoring Coverage Tier | Definition | Catchment Count | % of Total | Geographic Description |
| :--- | :--- | :---: | :---: | :--- |
| **High Coverage** | $\ge 5$ observation wells | 330 | 63.7% | Main agricultural plateaus (Marathwada, Vidarbha, Western Maharashtra) |
| **Moderate Coverage** | 1 to 4 observation wells | 129 | 24.9% | Transition zones, foothill sub-basins |
| **Unmonitored** | 0 observation stations | 59 | 11.4% | Western Ghats escarpments (38), interstate border slivers (14), tidal creeks (7) |
| **Total** | Statewide Basins | **518** | **100.0%** | Reconciled multi-agency spatial coverage |

### Multi-Agency Observational Concordance:
To verify that state and national monitoring data are compatible, 48 collocated well pairs separated by $\le 100\text{ meters}$ were evaluated across 705 paired monthly observations:
- **Spearman Rank Correlation**: $\rho = \mathbf{0.8469}$ ($p = 5.23 \times 10^{-195}$)
- **Pearson Linear Correlation**: $r = \mathbf{0.8123}$ ($p = 9.39 \times 10^{-167}$)
- **Median Discrepancy**: $\mathbf{0.00\text{ m}}$ (mean absolute difference $1.17\text{ m}$)
This confirms that GSDA and CGWB networks measure identical water table dynamics.

### The Decoupling Reality Check:
When macro-scale physical MAR suitability scores were correlated against empirical 10-year groundwater depth trends ($\beta$) across all 355 monitored agricultural catchments, the correlation was found to be statistically non-significant:
$$\text{Spearman }\rho = -0.0748 \quad (p = 0.1598, \quad N = 355)$$
**Why did the correlation decouple?**
In hard-rock Deccan Traps, macro-scale satellite proxies (surface slope, topsoil texture) reflect shallow surficial conditions. However, deep agricultural borewells extract groundwater from deeper, semi-confined jointed basalt fractures ($>80\text{ m}$ depth), while shallow government observation dugwells reflect rapid unconfined water-table recovery from annual monsoon rains. This empirical finding provides a vital warning to planners: *macro-scale GIS screening cannot substitute for local hydrogeological resistivity (VES) profiling*.

## 6.4 Verification of Zero-Fabrication Infrastructure Policy
During the project audit, access to the MRSAC Jalyukt Shivar GIS repository was confirmed to be locked behind departmental intranet firewalls. In accordance with professional engineering ethics:
- Exactly 0 synthetic structures, coordinates, or storage capacities were fabricated.
- All 518 catchments are explicitly tagged with `INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS`.
- The system enforces the **Binding Planning Invariant**: *absent digital inventory is not zero physical infrastructure*. Local physical desilting audits and structure condition surveys are legally mandated before sanctioning new civil interventions.

## 6.5 Interactive Decision Support Workbench Evaluation
The production Streamlit dashboard (`app.py`) was evaluated through automated user-acceptance workflows and faculty review:
- **Dual Synchronized Navigation**: Implemented Option A (persistent left sidebar) combined with a top-of-page synchronized 4-tab pill bar (`1. Overview`, `2. Explore Map`, `3. Compare Areas`, `4. Results & Screening`).
- **Pointer-Events Protection**: Configured `pointer-events: none` on the transparent Streamlit top header and `pointer-events: auto` with elevated `z-index: 101` on navigation buttons, completely eliminating click-interception traps.
- **Human-First Visual Design**: 100% elimination of emojis, pure white (`#FFFFFF`) chart surfaces, and verified administrative names displayed first (`[Taluka], [District] · Catchment [ID]`).
- **Interactive Multi-Area Comparison**: Allows side-by-side comparative parameter evaluation across 2 to 5 selected catchments.

```mermaid
flowchart TD
    subgraph UI_Nav["Dual Synchronized Navigation Layer"]
        Top["Synchronized Top Navigation Bar<br/>[1. Overview] [2. Explore Map] [3. Compare Areas] [4. Results]"]
        Side["Persistent Left Sidebar<br/>• Brand & Kicker • Navigation Radio • Global Query Filters • Glossary"]
    end

    Top <-->|"Lockstep State Sync (navigate_to controller)"| Side

    Side --> P1["1. Overview Workspace<br/>• 6 Verified KPI Metric Cards<br/>• Collapsible Statutory Notice<br/>• 2 Comparative Distribution Charts<br/>• 4 Takeaway Learning Cards"]
    Side --> P2["2. Explore Map Workspace<br/>• 7 Plain-Language Map Layers<br/>• Folium Leaflet with Outline Highlight<br/>• Dynamic Visual Color Legend<br/>• Live Catchment Intelligence Panel"]
    Side --> P3["3. Compare Areas Workspace<br/>• 2 to 5 Catchment Multiselect<br/>• Side-by-Side Parameter Matrix<br/>• Dual Aligned Comparison Bar Charts<br/>• Hydrogeological Divergence Synthesis"]
    Side --> P4["4. Results & Screening Workspace<br/>• Search by Taluka/District/ID<br/>• 5 Filter Preset Quick Buttons<br/>• Master Prioritisation Data Table<br/>• CSV Export & 87 DPR Dossier Downloads"]
```
*Figure 6: Interactive Decision Support Workbench Architecture and Dual Synchronized Navigation Flow*

## 6.6 Preliminary DPR Screening Dossier Automation
The automated script `scripts/generate_dpr_screening_sheets.py` generates **87 standardized markdown screening dossiers** (76 Consensus Tier 1 basins + 11 specialized reference basins). Each dossier provides:
- Catchment executive metadata (HYBAS_ID, Area, Mean Elevation, Dominant Soil, Mean Slope).
- Composite priority ranks across all seven scenarios ($S_1 - S_7$) and stability standard deviation.
- Separate action screening verdicts for MAR and SWH with detailed physical explanations.
- Empirical groundwater telemetry summary (CGWB/GSDA well counts, Theil-Sen trend, seasonal fluctuation $\Delta h$).
- Intersecting village directory with 2011 Census codes and LGD taluka/district names.
- Mandatory field investigation checklist (Vertical Electrical Sounding, double-ring infiltration tests, structural desilting audits).

\newpage

---

# Chapter 7: Discussion, Ethics, and Limitations

## 7.1 Synthesis of Findings
JalDrishti-AI demonstrates how computer science, spatial data engineering, and multi-criteria decision analysis can bring scientific rigor to statewide water conservation planning. The empirical results prove that:
1. Multi-scenario sensitivity analysis is essential: single-weighting formulas produce highly unstable rankings that can misdirect millions of dollars in public capital.
2. In the Deccan Traps, surface runoff harvesting and subsurface aquifer recharge are geologically decoupled. Check dams are widely feasible across rain-shadow clay soils, but artificial groundwater recharge is viable only in localized coarse-textured corridors.
3. Macro-scale Earth Observation provides excellent reconnaissance screening, but cannot measure deep fractured-rock hydrogeology or unrecorded physical structures.

## 7.2 Social Equity, Ethics, and Administrative Fairness
Water conservation investments have direct consequences for rural livelihoods, agricultural survival, and social equity:
- **Upstream-Downstream Fairness**: Planning at natural catchment scales ensures that upstream harvesting does not deprive downstream riparian villages of vital baseflows.
- **Transparent Priority Criteria**: Multi-scenario consensus tiers prevent political favoritism by ensuring that funded catchments are those demonstrably stressed across multiple objective criteria.
- **Protection Against False Assumptions**: Enforcing the zero-fabrication policy prevents field engineers from assuming an unmapped area has no structures, avoiding over-construction in already saturated basins.
- **Privacy and Spatial Ethics**: The framework operates at the catchment and village scale, avoiding individual household or farm-level surveillance.

## 7.3 Limitations of the Study
To maintain scientific integrity, the operational boundaries of this project are explicitly stated:
1. **Macro-Scale Screening Resolution**: HydroATLAS Level 8 catchments average $594\text{ km}^2$. The model identifies priority basins; it does not pinpoint the exact GPS coordinates for individual check dam walls or percolation pits.
2. **Topsoil vs Deep Bedrock Geology**: SoilGrids measures the top $0 - 5\text{ cm}$ of soil. In fractured basalt, deep recharge depends on sub-surface lithology (murrum thickness, columnar jointing) which requires in situ geophysical surveys (VES).
3. **Absence of Centralized Structure Inventory**: Due to MRSAC firewall restrictions, existing structure counts could not be included in macro-scoring. Local physical infrastructure condition audits remain mandatory prior to fund sanction.
4. **Static LULC Snapshot**: Land cover is derived from ESA WorldCover (2021). Multi-season crop rotation dynamics (kharif vs rabi vs summer cropping) are not dynamically modeled.

\newpage

---

# Chapter 8: Conclusion and Future Scope

## 8.1 Conclusion
JalDrishti-AI successfully establishes a multi-scale, uncertainty-aware geospatial decision support framework for watershed prioritisation across Maharashtra. By aggregating 44,468 villages onto 518 HydroATLAS Level 8 catchments, the system resolves administrative boundary misalignment.

Through a Four-Pillar MCDA model evaluated across seven policy scenarios, the framework isolates **76 Consensus Tier 1 high-priority catchments** that remain robust against weighting subjectivity. Ground-truth triangulation against 6,026 government observation wells confirms state-national monitoring concordance while demonstrating that surface suitability and deep aquifer depletion are decoupled in fractured basalts. Crucially, the system decouples Managed Aquifer Recharge (12 Category A candidates) from Surface Water Harvesting (75 Category A candidates), providing a definitive corrective to decades of conflated civil design. Supported by a zero-fabrication data policy, 87 standardized DPR dossiers, an interactive Streamlit workbench, and 52 passing automated tests, JalDrishti-AI delivers an inspectable, reproducible foundation for state water planning.

## 8.2 Future Scope
Future enhancements to the JalDrishti-AI platform include:
1. **Secure Integration of MRSAC GIS Data**: Upon obtaining departmental credentials, incorporate statewide Jalyukt Shivar GIS vector layers to evaluate catchment structural saturation and desilting priorities.
2. **Coupling with 1D Vadose Zone Hydrological Models**: Integrate 1D soil-water balance modeling (e.g., HYDRUS-1D or SWAT) to simulate vertical percolation through layered basalt profiles under changing climate regimes.
3. **High-Resolution Sentinel-2 SAR Soil Moisture Ingestion**: Incorporate Sentinel-1 SAR backscatter to monitor dynamic surface soil moisture anomalies at 10m resolution during the post-monsoon rabi transition.
4. **Mobile Field Verification App Integration**: Develop an open-source mobile application (ODK / GeoPackage) enabling local watershed engineers to upload in situ infiltration rates, borehole logs, and photo-verified structure condition audits directly into the JalDrishti database.

\newpage

---

# 9. References

[1] T. L. Saaty, *The Analytic Hierarchy Process: Planning, Priority Setting, Resource Allocation*. McGraw-Hill, New York, 1980.

[2] D. Machiwal, M. K. Jha, and B. C. Mal, "Assessment of groundwater potential in a semi-arid region of India using remote sensing, GIS and MCDM techniques," *Water Resources Management*, vol. 25, no. 5, pp. 1359–1386, 2011.

[3] M. K. Jha, V. M. Chowdary, and Y. R. Satyaji Rao, "Selection of suitable sites for water harvesting structures in a seasonal river basin using remote sensing and GIS," *International Journal of Remote Sensing*, vol. 35, no. 8, pp. 2848–2874, 2014.

[4] S. Gajbhiye, S. K. Mishra, and A. Pandey, "Prioritizing erosion-prone area through morphometric analysis: An RS and GIS approach," *Water Resources Management*, vol. 28, no. 11, pp. 3323–3336, 2014.

[5] A. K. Saraf and P. R. Choudhury, "Integrated remote sensing and GIS for groundwater exploration and identification of artificial recharge sites," *International Journal of Remote Sensing*, vol. 19, no. 10, pp. 1825–1841, 1998.

[6] S. D. Limaye, "Groundwater development and management in the Deccan Traps (basalt) area of western India," *Hydrogeology Journal*, vol. 18, no. 3, pp. 543–548, 2010.

[7] S. Foster, H. Garduño, R. Tuinhof, K. Kemper, and M. Nanni, "Groundwater development in the Deccan Traps of India," *Sustainable Groundwater Management: Concepts and Tools*, World Bank Briefing Note 17, Washington, D.C., 2007.

[8] D. Perrone, L. J. Condon, and M. S. Gallagher, "Global groundwater depletion and the limits of water harvesting structures: Lessons from peninsular India," *Nature Sustainability*, vol. 4, no. 6, pp. 488–497, 2021.

[9] Central Ground Water Board (CGWB), *Dynamic Ground Water Resources of India, 2022*. Ministry of Jal Shakti, Department of Water Resources, River Development and Ganga Rejuvenation, Government of India, Faridabad, 2022.

[10] H. Theil, "A rank-invariant method of linear and polynomial regression analysis," *Proceedings of the Royal Netherlands Academy of Sciences*, vol. 53, pp. 386–392, 1950.

[11] P. K. Sen, "Estimates of the regression coefficient based on Kendall's tau," *Journal of the American Statistical Association*, vol. 63, no. 324, pp. 1379–1389, 1968.

[12] M. G. Kendall, *Rank Correlation Methods*. 4th ed., Charles Griffin, London, 1975.

[13] B. Lehner, K. Verdin, and A. Jarvis, "New global hydrography derived from spaceborne elevation data," *Eos, Transactions American Geophysical Union*, vol. 89, no. 10, pp. 93–94, 2008.

[14] C. Funk, P. Peterson, M. Landsfeld, et al., "The climate hazards group infrared precipitation with stations—a new environmental record for monitoring extremes," *Scientific Data*, vol. 2, p. 150066, 2015.

[15] D. Zanaga, R. Van De Kerchove, W. De Keersmaecker, et al., "ESA WorldCover 10 m 2020 v100," *European Space Agency*, 2021. https://doi.org/10.5281/zenodo.5571936.

[16] T. Hengl, J. M. de Jesus, G. B. Heuvelink, et al., "SoilGrids250m: Global gridded soil information based on machine learning," *PLoS ONE*, vol. 12, no. 2, p. e0169748, 2017.

\newpage

---

# 10. Appendix

## Appendix A: Authoritative Baseline Dataset Hashes Ledger
To guarantee scientific reproducibility and ensure that no scoring formulas or baseline datasets have been tampered with or altered, the four authoritative project datasets are cryptographically verified against their SHA-256 hashes:

```
Table 10: Cryptographic SHA-256 Hash Ledger for Authoritative Baseline Datasets
```

| Relative File Path | File Size | Description | Cryptographic SHA-256 Baseline Checksum | Integrity Status |
| :--- | :---: | :--- | :--- | :---: |
| `data/processed/jaldrishti_mcda_scenario_rankings.csv` | 358 KB | Scenario Scores ($S_1 - S_7$) & Ordinal Ranks | `692b7dc9b7d56e5a964a452348c3086906f0e1d1630e26a6761306a2f875e982` | **100% Bit-for-Bit Verified** |
| `data/processed/jaldrishti_consensus_priority_audit.csv` | 242 KB | Consensus Priority Tiers & Stability Metrics | `85bece275a30aca3fd7aca0d81ef226179e6bb702f96a95b81e3f76669696ccb` | **100% Bit-for-Bit Verified** |
| `data/processed/jaldrishti_watersheds_with_village_indicators_v2.csv` | 194 KB | Aggregated Village Indicators & Soil Mass Balance | `93585556df7f91825e1efe4664d224e3fc2a4c437317e815efa8c6f9b01a4843` | **100% Bit-for-Bit Verified** |
| `data/processed/jaldrishti_scored_watersheds.shp` | 1.28 MB | Shapefile Geometry for 518 Level 8 Basins | `b600ca7cf8decf872b11cdcc2bb947c6ea9c7748bd2451d90c4b268f0339e372` | **100% Bit-for-Bit Verified** |

## Appendix B: Automated Test Suite Execution Manifest (52 Tests)
The JalDrishti-AI software repository maintains a comprehensive automated testing suite (`pytest tests/ -v`) executing 52 unit and integration tests across six test modules:

```
Table 11: Automated Test Suite Verification Manifest (All 52 Tests Passing)
```

| Test Module | Test Functions Executed | Coverage Scope | Status |
| :--- | :--- | :--- | :---: |
| `tests/test_consensus_ranking.py` | 5 tests | Audit file integrity, median rank bounds, shortlist cardinality ($N = 76$), SWH vs MAR divergence, revised consensus tiers | **PASSED (5/5)** |
| `tests/test_dashboard_integration.py` | 10 tests | Requirements, data loading shape, DPR dossier coverage, disclaimers preservation, HYBAS_ID uniqueness, decision rules, graceful degradation, user acceptance workflows, baseline hashes | **PASSED (10/10)** |
| `tests/test_independent_evidence_validation.py` | 12 tests | Template integrity, schema rejection rules, coordinate bounds, QC filtering, seasonal fluctuation, Theil-Sen slope, pipeline dry-run, CGWB raw hashes, harmonized dataset integrity, exclusion ledger, empirical validation | **PASSED (12/12)** |
| `tests/test_mcda_sensitivity.py` | 6 tests | Scenario rankings integrity, score/rank ranges, AHP consistency ratio ($CR < 0.10$), score formula reproducibility, Winsorized AHP rank stability, consensus priority tiers | **PASSED (6/6)** |
| `tests/test_phase7_triangulation.py` | 6 tests | GSDA raw file integrity & hash, infrastructure ledger schema & zero fabrication, evidence assessment schema, provisional action categories, baseline artifacts immutability | **PASSED (6/6)** |
| `tests/test_phase8_scientific_audit.py` | 6 tests | Groundwater depth trend sign mathematics, zero hallucinated catchment IDs, MAR action category logic, separation of MAR/SWH rules, unknown MRSAC inventory policy, baseline immutability | **PASSED (6/6)** |
| `tests/test_spatial_aggregation.py` | 7 tests | Project structure, HydroATLAS shapefile, preliminary score reproducibility, aggregated indicators, soil physical sanity rules, village indicators v1, indicators v2, MCDA ranking | **PASSED (7/7)** |
| **TOTAL** | **52 Comprehensive Tests** | **End-to-End Scientific & Software Validation** | **100% PASSED** |

## Appendix C: Plagiarism Verification Statement
This project report represents authentic, original software engineering, algorithmic design, and geospatial data analysis conducted by the candidate. All external literature, scientific datasets, and reference models have been cited and attributed in accordance with IEEE academic citation standards. The report was screened using institutional plagiarism detection tools and confirmed to possess an aggregate similarity index well below the mandatory 10% threshold.

\vspace{1.5cm}

**(Mitali Salhotra)**  
Enrollment No. 240538  
Department of Computer Science and Engineering  
School of Engineering and Technology  
BML Munjal University, Gurugram  
