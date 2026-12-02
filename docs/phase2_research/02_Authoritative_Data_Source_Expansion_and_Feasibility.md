# Document 2 — Authoritative Data Source Expansion & Feasibility Report

**Objective:** Expand JalDrishti-AI's evidence base with genuinely independent, primary-verified Indian government, satellite, and scientific datasets—without blindly forcing coarse or inaccessible data into catchment scoring.

---

## 1. Source Lineage & Independence Architecture

A common error in GIS-MCDA is adding multiple datasets that share the same upstream sensor or model and treating them as independent corroboration.

```mermaid
flowchart LR
    subgraph Optical_LULC["Shared Sentinel-1/2 Optical Lineage (NOT Independent)"]
        S1S2["Copernicus Sentinel-1 & Sentinel-2"] --> ESA["ESA WorldCover 2021 (10m)"]
        S1S2 --> DW["Google/WRI Dynamic World (10m)"]
    end

    subgraph Rain_Lineage["Precipitation Lineage (Partially Coupled vs Independent)"]
        IR["Thermal IR Satellites"] --> CHIRPS["CHIRPS v2/v3 (0.05°) — IR + Stations"]
        GTS["IMD / GTS Rain Gauges"] --> CHIRPS
        GTS --> IMD["IMD 0.25° Gridded (Pure Gauge IDW)"]
    end

    subgraph Topo_Lineage["Terrain Lineage (Independent Sensors)"]
        SRTM["NASA SRTM 2000 (C-band, 30m)"] --> HydroSHEDS["HydroSHEDS / HydroATLAS v1.0"]
        TDX["DLR TanDEM-X (X-band)"] --> GLO30["Copernicus DEM GLO-30 (30m)"]
        Carto["ISRO Cartosat-1 Stereo"] --> CartoDEM["CARTODEM (30m open)"]
    end

    subgraph Subsurface_Independent["Genuinely Independent Subsurface & Hydro Evidence"]
        CGWB["CGWB Wells & Chemical Quality (NWIC)"]
        GSDA["State GW Dept Wells (GSDA Dugwells)"]
        GSI["GSI Bhukosh Lithology & Lineaments"]
        CWC["CWC Gauged River Discharge (NWIC)"]
        GRACE["NASA GRACE Mascons (>150k km² Regional Only)"]
        ET["MOD16A2 / SSEBop Thermal ET (Actual Crop Draft)"]
    end
```

### Key Lineage Findings
1. **ESA WorldCover (`SRC-16`) and Dynamic World (`SRC-23`) are NOT independent:** Both classify Copernicus Sentinel-2 imagery; Dynamic World adds temporal trajectories (2015–present) but cannot serve as "independent validation" of WorldCover.
2. **HydroATLAS `run_mm_syr` (`SRC-13`) is WaterGAP modeled runoff (1971–2000), NOT observed streamflow:** It correlates `r = 0.896` with rainfall. Independent runoff validation requires **CWC River Discharge (`SRC-07`)** at gauged basins and **ERA5-Land (`SRC-17`)** physical water balance.
3. **CHIRPS (`SRC-14`) shares station inputs with IMD (`SRC-08`),** but CHIRPS relies heavily on TIR cold-cloud duration at `0.05°`, whereas IMD `0.25°` is pure gauge IDW—making IMD valuable for regional bias/drought cross-validation while CHIRPS preserves fine orographic gradients in Western Ghats.
4. **In-situ Groundwater (`SRC-01`, `SRC-03`, `SRC-05`), Lithology (`SRC-11`), Thermal ET (`SRC-19`), and Radar Water (`SRC-30`) provide truly independent physical evidence lines.**

---

## 2. Mandatory 20-Field Authoritative Source Catalogue

*(Note: Full metadata and URLs map directly to `SRC-01`..`SRC-30` in Document 7.)*

### A. Government of India & State Sources

| Source ID & Name | Organisation | Official URL | Category | Variables | Coverage & Native Res. | Temporal Res. & History | Update Freq. | Format | Access | Licensing | Acquisition Procedure | Catchment Compatibility | Limitations | Proposed Role | Priority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `SRC-01` **NWDP Groundwater & Telemetry** | NWIC, MoJS | `https://nwdp.nwic.gov.in` | Primary Observed | Water depth (m bgl), hourly telemetry, well coords | All India; Point stations | Quarterly / 6-hourly; 1990s–present | Continuous / quarterly | CSV, REST API, GeoJSON | **API & Direct Download** (geofenced/portal limits may apply) | Open GoI data | Filter by Water Quantity → GW Level or query NWDP API Catalog | High (spatial join to Level 8; 459+ MH basins) | Uneven station density; `aquifer_type` missing in bulk manual CSV | **Validation & Confidence** | **High** |
| `SRC-03` **CGWB GW Chemical Quality** | CGWB via NWIC | `https://nwdp.nwic.gov.in` | Primary Observed | EC, TDS, Nitrate, Fluoride, Chloride, Fe, As, pH | All India; Point stations | Annual (pre-monsoon); multi-decade | Annual | CSV | **Direct Download / API** | Open GoI data | NWDP → Water Quality → CGWB Chemical Parameters | High (point-in-basin spatial join) | Sparse sampling in some blocks; lab lag | **MAR Safety Gate & Context** | **High** |
| `SRC-04` **Dynamic GW Resources / IN-GRES** | CGWB & IIT-H | `https://jalshakti-dowr.gov.in` / IN-GRES | Gov-Derived | Annual recharge, extraction, Stage of Extraction (%), Safe/SC/Crit/OE/Saline | All India (6,746 blocks/taluks) | Annual / biennial (2017–2024) | Annual | PDF, XLS/CSV (`data.gov.in`) | **Portal / Registration / OGD** | Open GoI (attribution) | Download block tables from CGWB/OGD; intersect block polygons to basins | Medium (block-to-basin area-weighting needed) | Administrative block scale; GEC-2015 estimation assumptions | **Corroboration (Pumping Pressure)** | **High** |
| `SRC-05` **GSDA Maharashtra Wells & NHP DSS** | GSDA & MRSAC | `http://mrsac.maharashtra.gov.in/nhpdss/` | Primary Observed | Dugwell depth (m bgl), well depth, unconfined aquifer flag | Maharashtra (4,571 wells) | Quarterly (1970–2025) | Quarterly / annual | CSV (local), WebGIS | **Direct (raw in repo) / Portal** | State GoM public portal | Already ingested in `data/raw/` (needs trend pipeline integration!) | Very High (450+ MH basins) | 100% shallow unconfined dugwells (~12.2m); misses deep borewells | **Validation & Confidence** | **Critical** |
| `SRC-06` **First Census of Water Bodies & NWDP MH Waterbodies** | MoJS / NWIC | `https://nwdp.nwic.gov.in/dataset/811f6a62-61c2-4d79-b90b-deeee4151f6d` | Admin / Spatial | 97,062 MH water bodies (type: check dam, perc. tank, pond, capacity, use) | All India / MH (>0.1 ha spatial) | Single Census (2018–19, pub. 2023) | Periodic census | GeoJSON/ZIP, CSV (`dataful`/`data.gov.in`) | **Direct Download** (NWDP dataset) | Open GoI data | Download GeoJSON from NWDP & state CSV tables; spatial join to Level 8 | High (count & density per basin) | Snapshot from 2018–19; does not show post-2019 works or live siltation | **Infrastructure Corroboration (replaces blind 0)** | **High** |
| `SRC-07` **CWC River Discharge & Water Level** | CWC via NWIC | `https://nwdp.nwic.gov.in` | Primary Observed | River discharge (m³/s), velocity, stage | Major & medium basins; Point gauges | Daily manual / hourly telemetry | Continuous / daily | CSV, REST API | **API / Direct Download** | Open GoI data | Filter NWDP by Producer → CWC → River Discharge | **Low for Level 8 scoring**; High for nested basin validation | Too sparse for 518 small Level 8 headwaters | **Independent Runoff Validation** | **Medium** |
| `SRC-08` **IMD 0.25° Gridded Rainfall** | IMD Pune | `https://www.imdpune.gov.in` | Gov-Derived (Gauge IDW) | Daily gridded rainfall (mm) | India mainland; 0.25° (~25 km) | Daily; 1901–present | Annual / near-real-time | NetCDF / binary (`imdlib`) | **Direct Download (`imdlib`/portal)** | Free for academic/research; commercial restricted | `imdlib.get_data('rain', ...)` + zonal mean per basin | Medium (coarse for <250 km² basins; ideal for >500 km² & national) | 25 km grid smooths Ghat rain gradients | **Corroboration / National Baseline** | **High** |
| `SRC-09` **ISRO Bhuvan Thematic (LULC 50K, Geomorphology, Lineaments, Bhuvan-Bhujal)** | NRSC / ISRO | `https://bhuvan.nrsc.gov.in` / `https://bhuvan-vec2.nrsc.gov.in/bhuvan/wms` | Satellite-Derived | 1:50K Geomorphology, Lineaments, LULC, GW Prospects | All India; 1:50,000 | Multi-cycle (2005–06, 2011–12, 2015–16+) | Periodic | WMS/WMTS, Clip-and-Ship | **Registration / Restricted Bulk** (WMS open; raw vector gated) | NRSC/DOS guidelines | WMS streaming + registered Clip-and-Ship / institutional request | High if vector obtained; WMS visual-only | Programmatic bulk extraction across India not openly available without NRSC approval | **MAR Lineament / Context Layer** | **Medium** |
| `SRC-10` **Yuktdhara & WDC-PMKSY 2.0 MIS** | MoRD / DoLR / NRSC | `https://bhuvan.nrsc.gov.in` / `https://wdcpmksy.dolr.gov.in/` | Admin / Geotagged Assets | Geotagged MGNREGA/IWMP/PMKSY NRM works (check dams, ponds) | All India (Gram Panchayat) | Ongoing | Continuous | WebGIS / MIS HTML tables | **Portal Viewer / Institutional Request** (no open shapefile API) | GoI portal | MIS tabular scraping/export by district/block; Bhuvan viewer | Low-Medium (block/GP aggregation) | No open polygon/point bulk shapefile download | **Contextual / Audit Support** | **Low-Med** |
| `SRC-11` **GSI Bhukosh (Lithology & Geomorphology)** | Geological Survey of India | `https://bhukosh.gsi.gov.in/` | Gov-Derived | Lithology, stratigraphic rock units, faults/lineaments, geomorphology | All India; 1:50K / 1:250K | Static geological baseline | Static / updates | Shapefile, GML | **Registration Required** (verified login + cart) | Single-user non-commercial license; **NO raw redistribution** | Register on Bhukosh → add state lithology/geomorphology to cart → export SHP | Very High (intersect lithology classes with Level 8 basins) | Raw shapefiles cannot be redistributed in public GitHub repo (derived class % only!) | **MAR & National Aquifer Stratification** | **Critical** |
| `SRC-12` **ICAR-NBSS&LUP Bhoomi & SLUSI** | ICAR-NBSS&LUP / SLUSI | `https://www.bhoomigeoportal-nbsslup.in/` | Gov-Derived | Soil series, depth, erosion, land management units, micro-watershed codes | All India; 1:50K / 1:250K | Static baseline | Periodic | WebGIS / Hardcopy / Institutional | **Documented / Institutional Request** for raw GIS | ICAR/GoI terms | Visual cross-check on Bhoomi; request digital district soil maps for depth validation | High if obtained; currently visual/request | Bulk machine-readable shapefile not directly downloadable online | **SoilGrids Validation & Depth Context** | **Medium** |
| `SRC-24` **SHRUG & LGD** | DDL / MoPR | `https://www.devdatalab.org/shrug` & `lgdirectory.gov.in` | Admin / Research | Village/town Census PCA & VD (pop, irrigated area, wells), `shrid` & LGD codes, 2011 polygons | All India (~600k+ villages) | Census 1991, 2001, 2011 + live LGD | Census decadal / LGD continuous | CSV, Shapefile / GeoPackage | **Direct Download** (SHRUG) / Portal (LGD) | CC BY-NC-SA 4.0 (typical SHRUG derivative terms) | Direct download from DDL; area-weighted overlay onto Level 8 nationally | Very High | 2011 Census socio-demographics are 15 years old (2021 Census delayed) | **India-Wide Village & Exposure Layer** | **High** |
| `SRC-25` **UPAg & ICRISAT DLD / Irrigated Map** | MoAFW / ICRISAT | `https://upag.gov.in` / `http://data.icrisat.org/dld/` | Admin / Research | District crop area (sugarcane, rice, cotton, pulses), irrigated area by source, 10m irrigated cropland | India districts (DLD/UPAg); 10m raster (ICRISAT) | Annual (1966–present) | Annual | CSV / XLSX / GeoTIFF | **Direct Download** (UPAg / ICRISAT mirrors) | Open / Research attribution | Download district crop & canal/well irrigation shares; compute crop water-demand factor | Medium (district-to-basin) / High (10m map) | District resolution smooths intra-district sugarcane belts | **Crop Water Demand Context & Indicator** | **High** |

### B. Satellite & Global Scientific Sources

| Source ID & Name | Organisation | Official URL | Category | Variables | Coverage & Native Res. | Temporal Res. & History | Update Freq. | Format | Access | Licensing | Catchment Compatibility | Limitations | Proposed Role | Priority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `SRC-17` **ERA5-Land** | ECMWF / Copernicus CDS | `https://cds.climate.copernicus.eu` | Reanalysis / Modelled | Soil moisture (4 layers), ET, surface & subsurface runoff, PET | Global; `0.1°` (~9 km) | Hourly / Monthly; 1950–present | Monthly (2–3 mo lag) | NetCDF / GRIB | **API + Registration** (`cdsapi`) | Copernicus License (Free, accept terms) | Medium-High (suitable for >100 km² basins; ~6–7 grid cells per 594 km² basin) | Reanalysis model bias in monsoon convection; coarse for <80 km² coastal basins | **Multi-Decadal Runoff & Drought Corroboration** | **High** |
| `SRC-18` **JRC Global Surface Water** | EC JRC / Google | `https://global-surface-water.appspot.com` | Satellite-Derived | Surface water occurrence (%), seasonality, recurrence, transitions | Global; `30 m` (Landsat) | Monthly / Summary; 1984–present | Annual updates | GeoTIFF / GEE | **Direct / GEE** | Copernicus Open Access (Free, attribution) | Very High (sub-catchment % permanent vs seasonal open water) | Misses small farm ponds <30×30 m and turbid/vegetated tanks | **SWH Existing Impoundment Corroboration** | **High** |
| `SRC-19` **MOD16A2 v6.1 & USGS SSEBop** | NASA / USGS | `https://lpdaac.usgs.gov` / GEE | Satellite-Derived ET | Actual Evapotranspiration (ETa), Potential ET (PET) | Global; `500 m` (MOD16) / `1 km` (SSEBop) | 8-day / Monthly; 2000–present | Operational | HDF / GeoTIFF / GEE | **Direct / GEE** | NASA/USGS Public Domain (GEE compute tier rules apply) | Very High (area-weighted basin `ETa/P` aridity & irrigation excess `ETa - P_dry`) | Energy-balance uncertainty under monsoon clouds; MOD16 masks urban/water | **Crop Water Demand & Water Balance Indicator** | **High** |
| `SRC-30` **Sentinel-1 SAR Surface Water** | ESA Copernicus | `https://dataspace.copernicus.eu` / GEE | Satellite Observation (SAR) | VV/VH backscatter water masks (peak monsoon inundation) | Global; `10 m` | 6–12 day; 2014–present | Continuous | GeoTIFF / GEE | **Direct / GEE** | CC-BY 4.0 / Copernicus Open | Very High (detects monsoon-filled check dams/tanks >100 m²) | Radar layover/shadow in steep Western Ghats; wind roughening false negatives | **SWH Monsoon Storage Verification** | **Medium-High** |
| `SRC-20` **NASA SMAP Enhanced Soil Moisture** | NASA NSIDC | `https://smap.jpl.nasa.gov` | Satellite-Derived | Surface (0–5 cm) & root-zone soil moisture | Global; `9–10 km` | 2–3 day; 2015–present | Operational | HDF5 / GEE | **Direct / GEE** | NASA Open | Low-Medium (coarse for small Level 8 headwaters) | Shallow sensing depth (~5 cm); RFI/dense canopy attenuation | **Supporting Drought Validation Only** | **Low-Med** |
| `SRC-21` **NASA GRACE / GRACE-FO Mascon RL06 + GLDAS** | NASA JPL / CSR | `https://grace.jpl.nasa.gov` | Satellite Gravimetry | Total Water Storage Anomaly (TWSA) -> ΔGW via GLDAS `0.25°` | Global; `0.5°` grid (**~300–400 km native**) | Monthly; 2002–present | Monthly | NetCDF | **Direct Download** | NASA Open (attribution) | **UNSUITABLE for Level 8** (1 basin ≈ 594 km² vs ~100,000 km² GRACE footprint!) | Extreme spatial mismatch at sub-watershed scale | **Macro-Basin Validation ONLY (Godavari/Krishna)** | **Low (Scope-Restricted)** |
| `SRC-22` **Copernicus DEM GLO-30** | ESA / DLR | `https://dataspace.copernicus.eu` / GEE | Satellite Observation | Elevation, slope, TWI, drainage density | Global; `30 m` | Static (TanDEM-X 2011–15) | Static | GeoTIFF / GEE | **Direct / GEE** | Copernicus Open | Very High (replaces 2000 SRTM for national rollout) | DSM (captures tree canopy heights in dense forests) | **India-Wide Terrain Upgrade** | **High** |
| `SRC-23` **Dynamic World (10 m)** | Google / WRI | `https://dynamicworld.app` | Satellite-Derived | 9-class near-real-time LULC probabilities (2015–present) | Global; `10 m` | Near-real-time (Sentinel-2) | Continuous | GeoTIFF / GEE | **Direct / GEE** | CC-BY 4.0 (GEE tier rules) | Very High (tracks seasonal rabi vs kharif cropping) | Shares Sentinel-2 lineage with WorldCover; cloud gaps in monsoon | **Seasonal Cropping & LULC Change Context** | **Medium** |
| `SRC-26` **WRI Aqueduct v4.0** | WRI | `https://www.wri.org/aqueduct` | Global Modelled | Baseline water stress, depletion, seasonal variability | Global; HydroBASINS L6/sub-basin | Baseline + projections | Periodic | GeoPackage / CSV | **Direct Download** | CC-BY 4.0 | Low-Medium (coarser than Level 8; global PCR-GLOBWB model) | Global model ignores local Maharashtra check dams & tube-well rules | **Contextual Benchmark Only** | **Low** |

---

## 3. Data Feasibility & Integration Verdict (Critical Filtering)

> **Critical Rule Applied:** Do NOT force every dataset into catchment-level MCDA scoring.

| Integration Tier | Datasets Assigned | Why This Role Is Scientifically Justified |
|---|---|---|
| **Tier A — Direct Catchment Scoring / Screening Upgrade** | `SRC-05` (GSDA trends), `SRC-03` (CGWB Water Quality), `SRC-11` (GSI Lithology), `SRC-19` (MOD16A2 / SSEBop ETa), `SRC-17` (ERA5-Land runoff/ET/soil moisture), `SRC-22` (GLO-30 DEM), `SRC-24` (SHRUG/LGD for national) | Native resolution (`10 m`–`9 km`) or dense point network (`4,571` GSDA + `1,936` CGWB) aligns cleanly with Level 8 basins (~`594 km²`), solves missing physical controls (actual irrigation ET, bedrock lithology, water quality, GSDA trends), and carries verifiable open/registered licenses. |
| **Tier B — Independent Validation & Corroboration** | `SRC-08` (IMD `0.25°` rainfall), `SRC-07` (CWC discharge), `SRC-06` (Water Bodies Census + NWDP MH spatial waterbodies), `SRC-18` (JRC Surface Water `30 m`), `SRC-30` (Sentinel-1 SAR monsoon water), `SRC-04` (IN-GRES block extraction stage) | Truly independent measurement physics (rain gauges, river gauges, Landsat/SAR open water, census enumeration) to test whether MCDA scores, `run_mm_syr`, and SWH/MAR outputs agree with reality without circularity. |
| **Tier C — Regional / Contextual Only (Explicitly EXCLUDED from Level 8 Scoring)** | `SRC-21` (**GRACE** ~300–400 km), `SRC-20` (**SMAP** 9–10 km), `SRC-26` (**WRI Aqueduct**), `SRC-10` (**Yuktdhara** portal-only), `SRC-09`/`SRC-12` (Bhuvan/Bhoomi raw vectors pending institutional access) | **GRACE** (`~100,000+ km²` native resolution) cannot resolve `594 km²` Level 8 catchments — forcing it into catchment scoring would fabricate spatial precision. **Yuktdhara** & **Bhuvan 50K** lack programmatic open vector exports today and must be flagged as institutional access dependencies rather than guessed. |
