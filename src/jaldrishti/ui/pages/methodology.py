"""Footer Destination — About & Methodology (7 structured sections, plain intro + deep technical reference)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from jaldrishti.explainability_engine import PILLAR_SPEC
from jaldrishti.intervention_priority import SPATIAL_RESOLUTION_METADATA, THRESHOLD_REGISTRY
from jaldrishti.provenance import load_data_registry
from jaldrishti.ui.components import render_notice_box, render_page_header
from jaldrishti.ui.data_access import (
    SCENARIO_DEFINITIONS,
    compute_authoritative_ahp_verification,
    compute_soil_mass_balance_stats,
)


def render_about_methodology(
    df: pd.DataFrame,
    prov_status: dict,
    project_root: Path,
) -> None:
    """Render grounded About & Methodology documentation in 7 clear sections."""
    render_page_header(
        "About & Methodology",
        "Plain-language explanation of how JalDrishti works, alongside complete scientific references, thresholds, and verified data lineage.",
    )

    n_total = len(df)
    n_mon = int((df["total_monitoring_well_count"] > 0).sum())
    n_unmon = int((df["total_monitoring_well_count"] == 0).sum())
    n_cg_tr = int(df["cgwb_trend_median_m_yr"].notna().sum())
    n_gs_tr = int(df["gsda_trend_median_m_yr"].notna().sum())
    n_v3_tr = int(df["has_valid_premonsoon_trend_v3"].sum()) if "has_valid_premonsoon_trend_v3" in df.columns else n_cg_tr
    soil_mb = compute_soil_mass_balance_stats(df)
    ahp_chk = compute_authoritative_ahp_verification()

    # 1. About JalDrishti
    st.markdown("### 1. About JalDrishti")
    max_mb = soil_mb.get("max_abs_err_g_kg")
    mb_str = f"{float(max_mb):.3f} g/kg" if pd.notna(max_mb) else "N/A"
    st.markdown(
        f"- **What this tool is for:** JalDrishti helps district planners and local officials screen **`{n_total}` natural drainage areas across Maharashtra** (~594 km² each on average) to see where seasonal water stress is highest and what local field checks are needed.\n"
        "- **Scope:** **Maharashtra Pilot only.** Nationwide India watershed analysis has not been run.\n"
        "- **Important boundary:** JalDrishti combines documented multi-factor scoring and observed well statistics. **It does not run predictive machine-learning forecasts**, and regional screening never replaces an engineer's visit before construction.\n"
        f"- **Spatial precision:** Area calculations run in metric **UTM Zone 43N (`EPSG:32643`)** using area-weighted aggregation from **`44,468` village polygons**, and maps render in WGS 84 (`EPSG:4326`). Topsoil texture mass conservation passes (`1000 g/kg ± 1`) in **{soil_mb.get('pass_count', 0)} / {soil_mb.get('valid_count', 0)}** basins (max error `{mb_str}`)."
    )

    # 2. Data used
    st.markdown("### 2. Data used")
    st.markdown(
        "JalDrishti brings together five types of regional records across Maharashtra: "
        "(1) **rainfall and dryness trends** (`CHIRPS`, `ERA5`), "
        "(2) **farm and irrigation reliance** (`SHRUG` census village data and irrigated land shares), "
        "(3) **land slope and terrain** (`SRTM` / HydroATLAS elevation), "
        "(4) **soil texture and depth to rock** (`SoilGrids` / hydrogeology layers), and "
        "(5) **multi-year well measurements** kept strictly separated between deep government piezometers (`CGWB`, `2015–2023`) and shallow village dug wells (`GSDA`, `2015–2024`)."
    )
    reg_path = project_root / "config" / "data_sources_registry.yaml"
    reg = load_data_registry(reg_path) if reg_path.is_file() else {}
    if reg:
        with st.expander("View exact dataset inventory (`config/data_sources_registry.yaml`)", expanded=False):
            raw_rows = [
                {
                    "Dataset ID": s["id"],
                    "Agency / Source": s["source_agency"],
                    "Observation Period": s["temporal_coverage"],
                    "Spatial Resolution": s["spatial_resolution"],
                    "Pipeline Status": "Active" if s.get("used_in_active_pipeline") else "Auxiliary / Superseded",
                }
                for s in reg.get("raw_sources", [])
                if s.get("used_in_active_pipeline") or s["id"] in ("SRC-RAW-LULC-2023",)
            ]
            st.dataframe(pd.DataFrame(raw_rows), use_container_width=True, hide_index=True)
            st.caption(
                f"Live metadata from `config/data_sources_registry.yaml` (schema `{reg.get('schema_version', '1.0')}`, "
                f"{len(reg.get('raw_sources', []))} raw sources and {len(reg.get('processed_assets', []))} processed assets). "
                "Observations reflect archived exports rather than a live telemetry stream."
            )

    # 3. How priorities are calculated
    st.markdown("### 3. How priorities are calculated")
    st.markdown(
        "Each drainage area receives a **0–100 priority score** built from four weighted pillars — "
        "**Climate & Drought Stress (`35%`)**, **Farming & Water Demand (`30%`)**, **Runoff & Land Slope (`20%`)**, and **Soil Water Storage (`15%`)**. "
        "Areas are ranked under five complete weighting scenarios (`S1, S2, S4, S5, S7`) so results do not depend on a single weighting choice:\n"
        "- **High need (`Tier 1` · 76 areas):** Consistently among the top 20% (`rank <= 104`) in at least 4 of 5 planning scenarios AND median rank `<= 104`.\n"
        "- **Medium need (`Tier 2` · 109 areas):** Top 20% in 2–3 scenarios OR median rank `<= 180`.\n"
        "- **Lower need (`Tier 3` · 333 areas):** All remaining areas with lower relative stress."
    )
    with st.expander("Technical weighting details: 13 indicators, 4×4 AHP matrix (CR reconciliation) & 7 scenarios", expanded=False):
        ind_meta = []
        for _, p_cfg in PILLAR_SPEC.items():
            pw = p_cfg["s2_pillar_weight"]
            for _, direction, label, w_within in p_cfg["indicators"]:
                ind_meta.append(
                    {
                        "Pillar": p_cfg["label"],
                        "Pillar AHP Weight": f"{pw * 100:.0f}%",
                        "Indicator": label,
                        "Priority Direction": "Higher value increases priority" if direction == "benefit" else "Lower value increases priority",
                        "Within-Pillar Share": f"{w_within * 100:.0f}%",
                        "Effective AHP Weight": f"{pw * w_within * 100:.2f}%",
                    }
                )
        st.markdown("**Four Pillars & Thirteen Indicators**")
        st.dataframe(pd.DataFrame(ind_meta), use_container_width=True, hide_index=True)

        st.markdown("**Analytic Hierarchy Process (AHP) 4×4 Matrix & Consistency Verification**")
        a_df = pd.DataFrame(
            ahp_chk["matrix"],
            index=["Climate Stress", "Agricultural Demand", "Topographic Runoff", "Soil Storage"],
            columns=["Climate", "Ag Demand", "Runoff", "Soil"],
        ).round(4)
        st.dataframe(a_df, use_container_width=True)
        st.markdown(
            f"- Principal eigenvalue: `λ_max = {ahp_chk['lambda_max']:.6f}` (`n = 4`, Random Index `RI = {ahp_chk['ri']:.2f}`), `CI = {ahp_chk['ci']:.6f}`.\n"
            f"- **Exact Computed Consistency Ratio:** **`CR = {ahp_chk['cr_exact']:.6f}`** (`~0.0004 < 0.10`), derived weights `({', '.join(f'{w:.4f}' for w in ahp_chk['weights_eigen'])})` matching `(0.35, 0.30, 0.20, 0.15)`.\n"
            "- **Historical CR Reconciliation:** Code comments (`mcda_sensitivity_engine.py:153`) and earlier docs cite `CR = 0.0015` from rounded manual arithmetic (`λ_max = 4.0041` vs exact `4.00107`); both confirm strong consistency (`< 0.10`). "
            "Superseded draft figures (`0.042` from an unimplemented 5×5 conceptual table and `0.046` from old demo outlines) do not apply to this model."
        )

        st.markdown("**All Seven Sensitivity Scenarios**")
        sc_df = pd.DataFrame(
            [
                {
                    "Scenario": s["name"],
                    "Included in Planning Consensus": s["planning"],
                    "Purpose": s["summary"],
                }
                for s in SCENARIO_DEFINITIONS
            ]
        )
        st.dataframe(sc_df, use_container_width=True, hide_index=True)

    # 4. How groundwater is assessed
    st.markdown("### 4. How groundwater is assessed")
    st.markdown(
        "Well measurements from **deep government piezometers (`CGWB`, 2015–2023)** and **shallow village open dug wells (`GSDA`, 2015–2024)** "
        "measure different depths and react at different speeds, so JalDrishti never averages them together. Long-term trends use **Sen's slope** "
        "(median year-to-year rate across pre-monsoon measurements in metres/year) so a single extreme drought or flood year does not distort the trend. "
        f"Crucially, **`{n_unmon}` areas (`11.4%`) have zero measuring wells** — missing records are shown as gaps, never treated as safe aquifers."
    )
    with st.expander("Sample-size reconciliation (`59`, `355`, `449`, `456`, `459`) & experimental checks", expanded=False):
        st.markdown(
            f"- **`{n_unmon}` areas (`11.4%`):** Zero mapped CGWB or GSDA monitoring stations.\n"
            f"- **`{n_mon}` areas (`88.6%`):** At least 1 mapped station (`375` have CGWB, `450` have GSDA).\n"
            f"- **`N = {n_cg_tr}` (CGWB 5-year sample):** Basins with CGWB wells having `>=5` continuous pre-monsoon years (`2015–2023`). The remaining `104` monitored basins include `84` GSDA-only basins and `20` CGWB basins with `<5-year` records.\n"
            f"- **`N = {n_gs_tr}` (GSDA 5-year sample):** Basins with GSDA shallow dug wells having `>=5` continuous years (`2015–2024`).\n"
            f"- **`N = {n_v3_tr}` (Combined union):** Basins with a `>=5-year` trend from either CGWB or GSDA (`348` have both networks).\n"
            "- **Experimental Sensitivity (`Hirsch–Slack 1984`):** Covariance-adjusted Seasonal Kendall checks in Phase 2 `v3` remain strictly exploratory diagnostics and do not alter tiers."
        )

    # 5. How interventions are screened
    st.markdown("### 5. How interventions are screened")
    st.markdown(
        "The **Intervention Priority Engine (Version 1)** evaluates five water-conservation structures separately for each drainage area: "
        "**Small check dams**, **Farm ponds & earthen bunds**, **Percolation ponds**, **Slope trenches & stone plugs**, and **Deep recharge shafts**. "
        "Instead of pretending maps can rank structures from an office desk, JalDrishti reports:\n"
        "1. Which options pass **early regional screening** (`PROVISIONAL`) vs. fail a physical limit (`FAIL`) vs. need finer data (`UNKNOWN` / `NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION`).\n"
        "2. **What evidence is missing** (existing structure counts, local stream width, 1.5–3 m clay pits, deep fractures, water quality).\n"
        "3. **Why comparative priority stays `INDETERMINATE`** among eligible structures until on-site field checks compare actual local yields."
    )
    with st.expander("View Threshold Registry (`VERIFIED_GUIDELINE`, `PROVISIONAL_HEURISTIC`, `CONTEXTUAL_INDICATOR`), Spatial Resolution Metadata & Phase 7 totals", expanded=False):
        mar_a = int(df["needs_recharge"].sum())
        swh_a = int(df["needs_harvesting"].sum())
        mar_conf = int(df[df["needs_recharge"]]["mar_conflict_flag"].sum())
        st.markdown(
            f"- **Spatial Unit Clarification (`44,468` village polygons):** {SPATIAL_RESOLUTION_METADATA['spatial_unit_definition']} "
            f"{SPATIAL_RESOLUTION_METADATA['scale_distinction']}\n"
            f"- **Preserved Phase 7 Screening Totals:** `{mar_a}` MAR Category A basins (`{mar_conf}` conflict-flagged, eligibility preserved) and `{swh_a}` SWH Category A basins; "
            "Category B = `0` (`INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS`).\n"
            "- **Course-Correction Note:** Zero village-mean slope area in the 5–15 degree range is labeled **`NOT_IDENTIFIED_AT_CURRENT_SPATIAL_RESOLUTION`** rather than `FAIL`, because village averaging smooths out local hills."
        )
        reg_rows = [
            {
                "Rule": t["parameter"],
                "Cutoff": t["cutoff"],
                "Unit": str(t["unit"]),
                "Status": t["calibration_status"],
                "Source": t["source"],
                "Limitation": t["limitation"],
            }
            for t in THRESHOLD_REGISTRY.values()
        ]
        st.dataframe(pd.DataFrame(reg_rows), use_container_width=True, hide_index=True)

    # 6. Scientific assumptions and limitations
    st.markdown("### 6. Scientific assumptions and limitations")
    render_notice_box(
        "Known Data & Scientific Boundaries",
        f"• {n_unmon} basins have zero mapped monitoring wells; border basins (<50% village overlap) have partial physical data.  "
        "• Macro stress scores correlate weakly with historical drawdown (CGWB S4 MAR rho = -0.0748, p = 0.16, N=355; GSDA S4 MAR rho = -0.0026, p = 0.96, N=449) because borewell pumping and local rock fractures operate outside climate/terrain scores.  "
        "• Digital structure saturation audits remain blocked pending MRSAC access (`INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS`).  "
        "• Regional soil and slope screening cannot size spillways, test rock quality, or verify local land tenure.",
        tone="amber",
    )

    # 7. Data sources and references
    st.markdown("### 7. Data sources and references")
    st.markdown(
        "- **Core Guidelines Referenced:** Central Ground Water Board (`CGWB`) Master Plan / Manual on Artificial Recharge to Ground Water (`2007`/`2020`); "
        "Maharashtra Groundwater Surveys and Development Agency (`GSDA`); FAO/SoilGrids soil hydraulic guidance; Shrink/Census `SHRUG` village polygons; WWF HydroATLAS Level 8 basins.\n"
        "- **Verification & Protected Baseline Lineage:** Analytical outputs from Phases 3–8 remain hash-locked (`BASE-01` through `BASE-04`) so UI updates never alter watershed scores, tiers, or rankings."
    )
    if prov_status.get("registry_available") and prov_status.get("baseline_results"):
        with st.expander("View protected baseline verification table (`BASE-01`–`BASE-04`)", expanded=False):
            lock_df = pd.DataFrame(
                [
                    {
                        "Baseline ID": r["id"],
                        "Protected Asset": r["path"],
                        "Verification": r["status"],
                        "SHA-256 Digest": r.get("actual_sha256", "MISSING"),
                    }
                    for r in prov_status["baseline_results"]
                ]
            )
            st.dataframe(lock_df, use_container_width=True, hide_index=True)

    st.caption(
        "Release lineage: Frozen Phase 1–2 baseline `jaldrishti-presentation-v1` (`d0514d4`) -> "
        "Complete plain-language redesign branch `feat/complete-dashboard-ui-redesign`."
    )
