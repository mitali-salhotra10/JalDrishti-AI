# Document 4 — MAR/SWH Scientific Suitability and Evidence Assessment

**Core Principle:** *A catchment-level macro-screening model must never be presented as site-level engineering design, and an unavailable digital inventory must never be equated to zero physical infrastructure on the ground.*

---

## 1. Audit of Current MAR Screening Logic (`triangulate_groundwater_and_infrastructure.py`)

### Current Rules in Code (Lines 204–223)
A catchment receives **`Category A (MAR)`** if and only if:
1. `village_coverage_pct >= 50%` and not `partial_border`/`transboundary_uncovered`
2. `total_monitoring_well_count >= 2`
3. `consensus_priority_tier_revised` contains `"Tier 1"` (`N = 76`)
4. `gw_depth_trend_median_m_yr > 0` (from CGWB 2015–2023 ONLY)

### Five Critical Hydrogeological Deficiencies
1. **Zero Permeability / Soil / Vadose Gate:** Soil texture (`clay`, `sand`, `infiltration_proxy`) NEVER disqualifies a basin from MAR Category A—it only edits the rationale text! Basins with **`474.9 g/kg` (47.5%) clay** (`4081072730`) are marked MAR Cat A.
2. **Missing Lithology & Aquifer Storativity (`SRC-11`, `SRC-28`):** Hard-rock Deccan basalts (`S_y = 0.01–0.03`), Gondwana sandstones, and coastal alluvium require completely different MAR technologies (fracture-targeted recharge shafts vs spreading basins). Current code sets `aquifer_type = "Unknown"` for all `43,752` CGWB rows.
3. **Missing Depth-to-Water / Unsaturated Vadose Thickness Gate (`SRC-28`):** CGWB Artificial Recharge Guidelines require **post-monsoon depth-to-water `> 3.0 m bgl`** to prevent waterlogging and ensure uncommitted subsurface storage. Current MAR logic only checks trend slope `> 0`, ignoring absolute depth (`m bgl`)!
4. **Missing Groundwater Quality Safety Gate (`SRC-03`):** Injecting untreated surface runoff into aquifers already exceeding BIS limits for Nitrate (`> 45 mg/L`), Fluoride (`> 1.5 mg/L`), or Salinity (`EC > 3,000 uS/cm`) without pre-filtration risks contaminating drinking-water wells.
5. **Artificial Tier-1 Coupling:** Requiring `Tier 1` across `[S1, S2, S4, S5, S7]` suppresses permeable sandy basins with high MAR suitability (`S4`) that happen to score lower on SWH/clay (`S5`), while allowing CGWB-vs-GSDA conflicting basins (`8 of 12` MAR Cat A basins show recovering GSDA trends!) to pass with `+0.010 m/yr`.

### Proposed Upgraded MAR Suitability Framework (Stage C)
Decouple MAR screening from `S5`-coupled Tier 1 and require **5 explicit hydrogeological gates**:
- **Gate M1 (Aquifer Need & Trend):** Confirmed pre-monsoon depletion (`Sen's 95% CI lower bound > 0` across combined/reconciled CGWB+GSDA OR IN-GRES `Over-Exploited / Critical` status, `SRC-04`).
- **Gate M2 (Unsaturated Storage / Vadose Space):** Median post-monsoon water depth `>= 3.0 m bgl` (prevents perennial canal-command waterlogging, `SRC-28`).
- **Gate M3 (Subsurface & Surface Permeability Class):** Lithology class (`SRC-11`) + lineament/geomorphology (`SRC-09`) + Saxton-Rawls `Ksat` (`SRC-27`) separates **Surface Spreading / Percolation Tanks** (`Ksat >= threshold`, `clay < 350 g/kg`) from **Fracture-Targeted Recharge Shafts** (vertisol clay cap over fractured basalt, explicitly flagged `Requires VES Fracture Confirmation`).
- **Gate M4 (Water Quality Safety):** Check CGWB Chemical Quality (`SRC-03`) for Salinity/Nitrate/Fluoride flags (never disqualifies need, adds mandatory `Pre-Filtration / Quality Caution`).
- **Gate M5 (Minimum Evidence & Coverage):** `village_coverage_pct >= 50%` and statistically reliable trend wells (`>= 3` dispersed wells).

---

## 2. Audit of Current SWH Screening Logic (`triangulate_groundwater_and_infrastructure.py`)

### Current Rules in Code (Lines 226–242)
A catchment receives **`Category A (SWH)`** if and only if:
1. `village_coverage_pct >= 50%` and not border/transboundary
2. `consensus_priority_tier_revised` contains `"Tier 1"`
3. `village_clay_0_5cm_g_kg >= 280.0`

*(Result: **75 of 76 Tier 1 basins** pass automatically! Only `4080031450` with `3.54%` coverage fails.)*

### Four Critical Engineering Deficiencies
1. **No Steep-Slope Exclusion Gate:** Currently `slp_dg` / `village_slope_mean_deg` can exceed `10°–15°` (high scour velocity, prohibitive dam wall height, rapid siltation), yet the basin still passes SWH Category A (`docs/10` noted `1°–5°` optimum, `docs/20` falsely claimed a `<=15°` gate exists!).
2. **No Runoff-Sufficiency / Aridity Lower Gate:** Very low runoff zones (`run_mm_syr < 100 mm` or low seasonal monsoon surplus `P - ETa`) may fail to fill check dams reliably in 75% dependable years.
3. **No Existing Surface Water / Reservoir Saturation Check:** Doesn't inspect existing open-water persistence (`JRC Global Surface Water`, `SRC-18`) or `First Census of Water Bodies` (`SRC-06`) density, risking downstream starvation in already heavily impounded catchments.
4. **No Land-Use / Submergence Constraint Check:** Doesn't screen out high `built_up_pct` or protected forest (`natural_veg_pct`) basins where land acquisition/forest clearance restricts impoundment.

### Proposed Upgraded SWH Suitability Framework (Stage C)
- **Gate S1 (Climate Demand + Harvestable Runoff Balance):** High agricultural/climate need (`S5` / water deficit) paired with adequate monsoon runoff yield (`ERA5-Land` / `CHIRPS - MOD16 ETa` surplus, `SRC-17`, `SRC-19`).
- **Gate S2 (Terrain & Check-Dam Slope Window):** Separate **impoundment suitability** (`1°–5°` gentle valley slope for check dams/nala bunds/farm ponds) from **watershed treatment** (`5°–12°` for contour trenches/gully plugs; `>15°` excluded from masonry check dams).
- **Gate S3 (Soil Retention / Seepage Control):** `clay >= 280 g/kg` (`>= 380 g/kg` optimal for unlined ponds; `280–380 g/kg` requires core wall/lining).
- **Gate S4 (Existing Impoundment Context):** Cross-check **First Census of Water Bodies** density (`structures / km²`, `SRC-06`) + **JRC 30m seasonal water** (`SRC-18`) + **Sentinel-1 SAR monsoon water** (`SRC-30`) to flag potentially high-impoundment basins for downstream flow audit.

---

## 3. Infrastructure Verification Strategy (Preserving Zero-Fabrication)

**Invariant Maintained:** *Unavailable MRSAC Jalyukt Shivar inventory (`INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS`) MUST NEVER be interpreted as zero existing infrastructure.*

| Verification Layer | Source ID | What It Can Verify Openly | Explicit Limitation |
|---|---|---|---|
| **Enumerated Check Dams, Percolation Tanks, Ponds** | `SRC-06` (First Census of Water Bodies + NWDP MH Waterbodies) | Official count, structure type, and >0.1 ha polygon footprints (`97,062` water bodies in MH) | Frozen at 2018–19 census cycle; misses post-2019 works & small `<0.1 ha` farm ponds |
| **Multi-Decadal Open Water Occurrence (30 m)** | `SRC-18` (JRC Global Surface Water) | Seasonal vs permanent surface water bodies >= 30 m across 1984–present | Misses narrow stream check dams (<30 m) & cloud-obscured peak monsoon flashes |
| **Monsoon Peak Storage Mask (10 m SAR)** | `SRC-30` (Sentinel-1 SAR) | Cloud-free detection of monsoon-filled water impoundments > 100 m² | Terrain layover in steep Western Ghats; requires dry-season subtraction |
| **MGNREGA / WDC-PMKSY Scheme Assets** | `SRC-10` (Yuktdhara / PMKSY MIS) | District/block scheme counts & geotagged works via portal | No open bulk shapefile API; requires institutional export or tabular MIS scrape |
| **MRSAC Jalyukt Shivar GIS Layer** | Institutional GoM | Exact geo-tagged state structures + designed storage capacity | **Intranet-restricted**; remains tagged unavailable unless official MOU/credentials obtained |

---

## 4. Decision-Support Boundary Hierarchy (Explicit Governance Standard)

JalDrishti-AI outputs must be labeled cleanly across **four strict decision tiers**:
1. **Level 1 — Preliminary Macro-Screening (`Current JalDrishti-AI`):** Catchment-level (`~594 km²`) multi-criteria priority & broad intervention direction. *Cannot authorize funding or construction.*
2. **Level 2 — Evidence-Corroborated Suitability (`Proposed Phase 2`):** Macro-screening corroborated with GSI lithology, CGWB+GSDA reconciled trends, chemical quality, ET crop draft, and Water Bodies Census saturation flags. *Targets sub-catchments/blocks for field surveys.*
3. **Level 3 — Detailed Engineering Feasibility (`External — District Engineers`):** 1:10,000 drainage-line walkover, SCS-CN 75%-dependable yield, VES resistivity soundings, double-ring infiltrometer tests, spillway flood sizing, downstream riparian audit.
4. **Level 4 — Statutory Administrative Sanction (`External — GoM / Gram Sabha`):** Community consent, environmental/forest clearance, and financial DPR approval.
