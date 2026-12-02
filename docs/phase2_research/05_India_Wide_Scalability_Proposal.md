# Document 5 — India-Wide Scalability & Architecture Proposal

**Core Principle:** *Maharashtra's Deccan Basalt + Vertisol + Western Ghats rain-shadow system is ONE hydrogeological regime—not India. Expanding nationally without decoupling national standards from state/hydrogeological calibration will produce invalid rankings and harmful intervention advice.*

---

## 1. Why Maharashtra Rules Cannot Be Transferred Blindly Across India

| Hydrogeological / Climatic Province | Representative States | Underlying Geology & Storage (`S_y`) | Dominant Conservation Challenge | Why Maharashtra Assumptions Fail Here |
|---|---|---|---|---|
| **Deccan Volcanic Province (Hard-Rock Basalt)** | Maharashtra, MP, Gujarat (Saurashtra), Karnataka | Layered basalts (`S_y = 0.01–0.03`), Vertisol clay plains | Rapid dry-season water-table drop; clay clogs surface tanks | Pilot baseline (`MH`); even here lithology/fractures vary strongly |
| **Indo-Gangetic & Brahmaputra Alluvial Plains** | Punjab, Haryana, UP, Bihar, West Bengal, Assam | Thick unconsolidated sand/silt/clay (`S_y = 0.08–0.20`), flat slope (`< 0.5°`) | Chronic deep multi-aquifer overdraft (Punjab/Haryana) OR waterlogging/flooding (Bihar/Assam) | **SWH check dams fail on `<0.5°` flat plains;** high sand is normal, not rare; shallow water table in Bihar = waterlogging hazard, not drought! |
| **Peninsular Crystalline Shield (Granite/Gneiss)** | Telangana, Andhra Pradesh, Tamil Nadu, Karnataka, Jharkhand | Weathered saprolite & deep fracture lineaments (`S_y = 0.01–0.02`), red Alfisols | High seasonal drought, fluoride/geogenic quality issues | Red loamy Alfisols behave oppositely to black cotton Vertisols; check dams need lineament fracture mapping (`SRC-09`, `SRC-11`) |
| **Arid & Semi-Arid Sedimentary / Aeolian** | Rajasthan, Western Gujarat (Kachchh) | Deep sandstones, dunes, saline aquifers (`< 400 mm` rain) | High evaporation (`> 2,500 mm/yr`), acute salinity (`SRC-03`) | Open surface ponds (SWH) lose most water to evaporation; subsurface *tanka* / MAR into freshwater lenses needed |
| **Himalayan & North-East Mountain Systems** | Himachal, Uttarakhand, J&K, Sikkim, Arunachal, Meghalaya | Steep slopes (`> 15°–35°`), springsheds, high orographic rain | Spring drying (`dhara`), landslide/scour risk, flash runoff | Masonry check dams & steep-slope scoring fail; needs **springshed recharge** & Level 10–12 micro-catchments |
| **Coastal & Deltaic Plains** | Odisha, AP coast, TN coast, Kerala, Konkan | Unconsolidated coastal sands, tidal salinity | Seawater intrusion & salinity barriers | MAR must prevent saline mobilization; SWH check dams must avoid tidal backwater zones |

---

## 2. Hardcoded Maharashtra Coupling Found in Existing Code

1. **CRS (`EPSG:32643`):** Hardcoded in `spatial_aggregation.py`, `validate_independent_evidence.py`, and `triangulate_groundwater_and_infrastructure.py`. UTM Zone 43N (`72°–78°E`) severely distorts areas in Assam (`90°–97°E`, Zone 46N) or Gujarat (`68°–72°E`, Zone 42N). **Fix:** Use **India LCC Equal-Area / Albers (`EPSG:7755` / `ESRI:102028`)** or auto-select UTM zone by basin centroid.
2. **Geodetic Bounds (`15.6–22.1°N`, `72.6–80.9°E`):** Hardcoded in `harmonize_cgwb_observations.py` and `validate_independent_evidence.py`.
3. **Hardcoded File Paths & GEE Assets:** `WORKSPACE = Path(r"c:\Users\MITALI...")` in `build_village_integrated_indicators.py` & `verify_watershed_indicators_v2.py`; `maharashtra_villages` GEE asset in `export_village_terrain_soil_gee.py`.
4. **Statewide Min-Max Normalization:** Scaling rainfall across `[518, 3082] mm` inside Maharashtra shifts when scaled nationally (`[100, 4000+] mm`), where all of Marathwada would look moderately wet next to Jaisalmer!
5. **State-Specific Well Schema:** `triangulate_...py` hardcodes GSDA's exact Latin-1 CSV columns (`Date of Monitoring`, `Water Level, m bgl`, `Well ID`). Other states' SGWD data arrives via **NWIC (`SRC-01`)** or differing state schemas.

---

## 3. Proposed National-vs-State Decoupled Architecture

```mermaid
flowchart TB
    subgraph L1["1. National Common Standards & Backbone (Reused Directly Across India)"]
        HB["HydroATLAS Level 8 (All-India ~4,500+ Basins) + Level 10/12 Drilldown"]
        LGD["SHRUG / LGD National Village Polygons & Census Keys (SRC-24)"]
        NAT_EO["National EO Stack: IMD 0.25°, CHIRPS, GLO-30 DEM, SoilGrids, WorldCover, MOD16 ETa, ERA5-Land, JRC Water"]
        NAT_GOV["National Gov Stack: NWIC GW & CWC, CGWB Quality, IN-GRES, GSI Lithology, Water Bodies Census"]
        CRS["National Equal-Area CRS (EPSG:7755 / Auto-UTM) + Canonical Indicator Schema v2"]
    end

    subgraph L2["2. Hydrogeological Zone & State Calibration Registry (YAML/JSON Profiles)"]
        Z1["Zone A: Deccan Basalt (MH, MP, GJ)"]
        Z2["Zone B: Indo-Gangetic Alluvium (PB, HR, UP, BH)"]
        Z3["Zone C: Peninsular Hard-Rock (TS, AP, TN, KA)"]
        Z4["Zone D: Arid/Himalayan (RJ / UK, HP, NE)"]
    end

    subgraph L3["3. Dual-Scale Scoring & Screening Engine"]
        ABS["Absolute Biophysical Thresholds (IMD Aridity, CGWB Depth > 3m, Slope Windows, EC/Nitrate)"]
        REL["Within-State & Hydro-Zone Relative MCDA Rankings (AHP + CRITIC + Dirichlet Robustness)"]
        GATE["Zone-Calibrated MAR / SWH / Springshed Intervention Gates"]
    end

    subgraph L4["4. Traceable Provenance, Uncertainty & Multi-State Workbench"]
        PROOF["Catchment Proof Ledger + Data-Lineage & Confidence Score"]
        UI["Multi-State Dashboard (National Overview -> State -> Basin -> District)"]
    end

    L1 --> L2 --> L3 --> L4
```

### Reusable vs State-Calibrated Components

| Directly Reusable Nationally (Zero Logic Change) | Requires State / Hydro-Zone Calibration |
|---|---|
| `HYBAS_ID` basin indexing & transboundary cross-state village overlay | **AHP & Policy Weights** (e.g., alluvium vs basalt vs Himalayan springshed) |
| Standardized **v2 Indicator Schema** (`ETa/P`, IMD/CHIRPS drought, GLO-30 terrain, SoilGrids/GSI lithology) | **Intervention Suitability Rules** (check dams excluded on `<0.5°` alluvial flats or `>15°` mountains; springsheds enabled in mountains) |
| **NWIC API Ingestion (`SRC-01`, `SRC-03`)** & **Water Bodies Census (`SRC-06`)** | **State Groundwater Agency Adapters** (GSDA in MH, SGWD adapters via NWIC standardized schema) |
| **Theil-Sen + Seasonal Mann-Kendall + Uncertainty Engine** | **Normalization Mode:** Dual reporting — **Within-State Relative Rank** (for state budgets) + **National Absolute Stress Index** (for central MoJS/PMKSY allocation) |
| **Explainability Proof Ledger & Zero-Fabrication Policy** | **State Reference Thresholds** (e.g., safe EC/fluoride baseline & 75% dependable monsoon yield) |

---

## 4. Transboundary Basin & Multi-State Ingestion Protocol

- **Fix Border Clipping Forever:** During national ingestion, **never** clip villages to one state before intersecting HydroATLAS Level 8 basins. Intersect the full India **SHRUG / LGD** village layer (`SRC-24`) against all-India Level 8 catchments so interstate catchments (e.g., Maharashtra–Karnataka or Maharashtra–Telangana borders) achieve `~100%` physical coverage, eliminating artificial `partial_border` bias (`4080031450` currently at `3.54%`) while tagging each catchment with `primary_state` and `secondary_states`.
- **Two-Level Spatial Drilldown:** Retain **Level 8** (~`594 km²`) for state/national screening, and support **Level 10 / 12** (`~10–50 km²`) on demand for Tier 1 priority basins during district DPR targeting (`SRC-13`).
