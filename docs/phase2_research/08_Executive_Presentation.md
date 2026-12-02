# Document 8 — Executive Presentation (JalDrishti-AI Phase 2 Review)

---

## Slide 1 — Current JalDrishti-AI Capabilities (Verified)
- **Spatial Backbone:** 518 HydroATLAS Level 8 catchments across Maharashtra (`307,713 km²`) integrated with `44,468` Census villages via UTM area-weighted overlay (`EPSG:4326` output, `EPSG:32643` area).
- **Multi-Scenario MCDA & Explainability:** 13 indicators across 4 pillars, 7 sensitivity scenarios (`S1–S7`), `518 × 66` proof ledger reconstructing AHP scores within `<= 0.01`.
- **Groundwater & Screening:** `43,752` CGWB rows (`1,936` wells) processed with Theil-Sen slopes (`355` basins); `4,090` GSDA well counts mapped (`459` total monitored basins); `87` DPR screening dossiers; `56/56` tests passing; `4` baseline SHA-256 locks intact.
- **Operational UI:** Clean 5-workspace Streamlit workbench (`Overview`, `Priority Map`, `District View`, `Compare`, `All Results & Dossiers`) with zero-fabrication MRSAC safeguards.

---

## Slide 2 — Critical Scientific & Engineering Limitations Discovered
1. **Unmined GSDA Trends:** `4,090` GSDA wells (`3,761` with `>=5yr` May/Jun records) already on disk were **excluded** from trend math—leaving `101` monitored basins with `gw_depth_trend = NaN`.
2. **Agency Trend Divergence:** CGWB (`2015–2023`) vs GSDA (`2015–2024`) basin-median slopes correlate at only **`rho = 0.1493`** (`N=348`); **8 of 12** current MAR Category A basins show recovering shallow dugwell trends in GSDA!
3. **Missing Hydrogeological Gates:** MAR Category A has **zero** clay/sand, vadose-depth (`>3 m`), lithology, or water-quality gates (`47.5%` clay basins pass); SWH Category A (`75/76`) lacks slope upper limit (`>15°`), runoff threshold, and existing waterbody checks.
4. **Multicollinearity & Vote Bias:** `cropland` vs `natural_veg` (`r=-0.967`, VIF `38.1`), `rain` vs `run_mm_syr` (`r=0.896`, VIF `21.6`), `S2` & `S7` (`rho=0.9936`) double-count AHP in Consensus Tier 1, and `4080031450` (`3.54%` border coverage) is in Tier 1.
5. **Unit & Doc Contradictions:** Dimensionless `infiltration_proxy` is mislabeled **`cm/hr`**; `docs/20` contains wrong weights, CR, scenarios, gates, and raw counts.

---

## Slide 3 — Authoritative Data Sources Discovered (`SRC-01`..`SRC-30`)
- **Direct Open / Registered Upgrades:**
  - `SRC-05` **GSDA Raw CSV (already local!)** + `SRC-01` **NWIC NWDP APIs**
  - `SRC-03` **CGWB Chemical Quality** (EC, Nitrate, Fluoride, Salinity)
  - `SRC-04` **IN-GRES Dynamic GW Resources 2024** (6,746 national blocks, Stage of Extraction %)
  - `SRC-06` **First Census of Water Bodies + NWDP MH Waterbodies** (`97,062` structures in MH)
  - `SRC-11` **GSI Bhukosh** (1:50K/250K national lithology & geomorphology; derived-% only)
  - `SRC-19` **MOD16A2 / SSEBop ETa** (`500 m`–`1 km` crop water consumption) & `SRC-17` **ERA5-Land**
  - `SRC-18` **JRC Global Surface Water (`30 m`)** & `SRC-30` **Sentinel-1 SAR (`10 m` monsoon water)**
  - `SRC-08` **IMD `0.25°` Rainfall** (`imdlib`), `SRC-22` **Copernicus GLO-30 DEM**, `SRC-24` **SHRUG/LGD**
- **Explicitly Excluded from Level 8 Scoring:** `SRC-21` **GRACE** (`~300–400 km` footprint -> regional only), `SRC-26` **WRI Aqueduct**.

---

## Slide 4 — Highest-Value Opportunities
1. **Immediate Win (+101 Basins):** Compute GSDA + CGWB 2015–2024 trends (`355 -> 456` basins) and display dual-agency agreement/conflict transparently.
2. **Replace Blind `0` Infrastructure:** Integrate First Census of Water Bodies (`97,062` MH water bodies) + JRC `30m` + Sentinel-1 SAR while keeping `INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS` for Jalyukt Shivar.
3. **True Hydrogeological MAR/SWH Gates:** Add GSI Lithology, `>3 m` post-monsoon vadose depth, CGWB Water Quality safety flags, and SWH slope windows (`1°–8°` / `8°–15°`).
4. **Eliminate Double-Counting:** Prune redundant indicators (`VIF < 5.0`), replace `2025` single-year anomaly with `ETa/P` water deficit & 5-yr drought, and add Dirichlet Rank CIs.

---

## Slide 5 — Scientific Validation Findings Summary
- **Proven Sound:** Area-weighted overlay (`r > 0.999`), soil mass conservation (`1,000 g/kg`), 4-pillar math decomposition (`<= 0.01`), separation of SWH (`S5`) vs MAR (`S4`, `rho = 0.6302`), zero-fabrication locks.
- **Questionable / Unsupported:** Reverse-engineered AHP (`CR=0.0015`), `S3` Entropy coastal bias (`2,471 mm` median rain), `SOC` positive direction rewarding wet Ghat forests (`r=0.787` with rain), `infiltration_proxy` `cm/hr` label, single-well `High`/`Moderate` claims (`81` basins with 1 trend well), `docs/20` narrative errors.

---

## Slide 6 — Proposed National-vs-State Decoupled Architecture
- **Shared National Core:** `EPSG:7755` equal-area overlay, SHRUG/LGD cross-border village ingestion, NWIC APIs, `GLO-30` DEM, `MOD16 ETa`, `IMD`/`CHIRPS`, `GSI` lithology, `Water Bodies Census`, `Dirichlet` uncertainty engine.
- **State / Hydro-Zone Calibration (`YAML` Profiles):** Separate parameterizations for Deccan Basalt, Indo-Gangetic Alluvium, Peninsular Crystalline Shield, Arid Rajasthan, Himalayan Springsheds, and Coastal Deltas—supporting **both** Within-State Relative Ranks and National Absolute Stress Indices.

---

## Slide 7 — Prioritized Implementation Roadmap (Stages A–F)
- **Stage A (Critical):** Source registry, CGWB+GSDA+Quality harmonizer, open Waterbodies/ETa/Lithology ingestion, fix `infiltration_proxy` `cm/hr` & hardcoded paths.
- **Stage B (High):** VIF-pruned `v3` indicators, deduplicated scenarios + CRITIC, multi-expert AHP review, IMD/CWC climate/runoff validation.
- **Stage C (Critical):** Seasonal Kendall + Sen 95% CI, agency-stratified GW trends, 5-gate MAR (`>3m` vadose, lithology, quality) & slope/runoff/saturation-gated SWH.
- **Stage D (High):** Dirichlet Rank Confidence Intervals + separate Evidence Confidence Score.
- **Stage E (High):** `EPSG:7755` multi-state onboarding CLI (`hydro_zones.yaml` + 2nd state pilot test).
- **Stage F (High):** Uncertainty-aware dashboard updates & full reconciliation of `docs/20`.

---

## Slide 8 — Expected Scientific & Operational Improvements
- Trend-monitored coverage jumps **`68.5% -> 88.0%`** (`355 -> 456` basins).
- Multicollinearity drops **`VIF 38.1 -> < 5.0`**; wet coastal entropy distortion eliminated.
- Zero false MAR recommendations on waterlogged (`<3m`), high-nitrate/saline, or unverified 1-well basins.
- Clear distinction between **Screening Need**, **Hydrogeological Suitability**, and **Evidence Reliability**.

---

## Slide 9 — Key Risks & Unresolved Questions
- **Risks:** NWIC/Bhuvan API geofencing or downtime; GSI Bhukosh non-redistribution license compliance; `v2` vs `v3` rank shifts requiring transparent stakeholder diff logs; 2011 Census age.
- **Unresolved Questions:** Should `v3` preserve `v2` alongside it as a versioned track or replace default UI views? Who participates in authentic AHP weight elicitation? Which 2nd Indian state tests Stage E?

---

## Slide 10 — Decisions Required Before Coding Begins
1. Approve **versioned `v3` data track** (keeping Phase 3/4 SHA-256 baselines locked).
2. Approve **GSDA + CGWB separated & combined trend methodology** and stricter MAR/SWH gates.
3. Approve **pruned `v3` indicator set** (replacing `natural_veg_pct` complement & `2025` anomaly with `ETa/P` & multi-year deficit) and **Dirichlet + CRITIC** robustness suite.
4. Select **2nd pilot state & hydrogeological zone** for Stage E readiness testing.
5. Confirm **AHP expert review** process and `docs/20` correction scope.
