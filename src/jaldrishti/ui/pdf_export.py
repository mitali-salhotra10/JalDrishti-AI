"""Export helpers: tested Matplotlib PDF watershed profile + Markdown checklists."""

from __future__ import annotations

import io
import math
import textwrap
import zipfile
from typing import Any
from xml.sax.saxutils import escape as xml_escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd

from jaldrishti.ui.data_access import (
    GW_PLAIN_MAP,
    PILLAR_PLAIN_META,
    format_trend_plain,
    short_mar_status,
    short_swh_status,
)
from jaldrishti.ui.theme import CONFIDENCE_STYLES, PALETTE, TIER_STYLES


def generate_field_visit_checklist(row: pd.Series) -> str:
    """Generate printable Field Visit Checklist adhering strictly to Zero-Fabrication policy."""
    name = row.get("display_area_name", "Watershed")
    district = row.get("district", "Maharashtra")
    taluka = row.get("taluka", "")
    hid = int(row.get("HYBAS_ID", 0))
    tier_k = str(row.get("tier_key", "Tier 3"))
    conf = str(row.get("confidence_tier", "Low"))
    area_km2 = float(row.get("sub_area_km2", 0.0) or 0.0)
    wells = int(row.get("total_monitoring_well_count", 0) or 0)
    trend = row.get("gw_depth_trend_median_m_yr")
    trend_str = format_trend_plain(trend)
    inv_status = str(row.get("inventory_status", "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS"))
    inv_policy = str(row.get("inventory_data_policy", "ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE"))

    if inv_status == "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS":
        infra_note = (
            f"*Centralized Digital Inventory Status: **UNAVAILABLE (`{inv_status}`)**. "
            f"Per policy `{inv_policy}`, an unrecorded digital inventory must NEVER be assumed to mean zero "
            f"physical structures exist on the ground. Field teams MUST record all existing structures below.*"
        )
    else:
        total_structs = int(row.get("structure_count_total", 0) or 0)
        infra_note = f"*Database records indicate {total_structs} mapped structures.*"

    clay_pct = (float(row.get("village_clay_0_5cm_g_kg", 0.0)) / 10.0) if pd.notna(row.get("village_clay_0_5cm_g_kg")) else 0.0
    rain_mm = float(row.get("village_rainfall_baseline_mean_mm", 0.0)) if pd.notna(row.get("village_rainfall_baseline_mean_mm")) else 0.0

    c_wells = int(row.get("cgwb_monitoring_well_count", 0) or 0)
    g_wells = int(row.get("gsda_monitoring_well_count", 0) or 0)
    cg_tr_v = row.get("cgwb_trend_median_m_yr")
    gs_tr_v = row.get("gsda_trend_median_m_yr")
    cg_tr_s = f"{float(cg_tr_v):+.4f} m/yr" if pd.notna(cg_tr_v) else "No >=5-year continuous record"
    gs_tr_s = f"{float(gs_tr_v):+.4f} m/yr" if pd.notna(gs_tr_v) else "No >=5-year continuous record"
    c_code = str(row.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
    c_lbl = GW_PLAIN_MAP.get(c_code, (c_code, "", ""))[0]
    mar_conf_note = (
        "\n- **MAR Agency Conflict Alert:** Monitoring agencies show opposing trends (`AGENCY_DEPTH_CONFLICT`) — "
        "Category A screening eligibility is preserved pending local field VES verification."
        if bool(row.get("mar_conflict_flag", False))
        else ""
    )

    return f"""# JalDrishti-AI — Field Visit Checklist & Inspection Sheet (Maharashtra Pilot)
**STATUTORY PLANNING NOTICE:** Screening results support planning and investigation. They are not construction approval.

---

### 1. Catchment Identification
- **Watershed / Area Name:** {name} (Catchment ID: `{hid}`)
- **District:** {district} | **Taluka:** {taluka}
- **Drainage Area:** {area_km2:.1f} sq km | **Village Mapping Coverage:** {float(row.get('village_coverage_pct', 0.0) or 0.0):.1f}%
- **Priority Tier & Rank:** {tier_k} (Median Planning Rank #{int(row.get('rank_median_planning', 0))} / 518)
- **Watershed Priority Score (AHP):** {float(row.get('score_S2_AHP_Expert', 0.0)):.2f} / 100 (`{row.get('stability_plain', '')}`)
- **Evidence Confidence:** {conf} ({row.get('gw_reliability_label', '')})
- **Date of Field Visit:** ____________________ | **Surveyor:** ____________________________________

---

### 2. Model Proof & Screening Summary
- **Consensus Rule Verdict:** {row.get('consensus_rule_verdict', '')}
- **Top Mathematical Drivers:** {row.get('top_drivers_summary', '')}
- **MAR Screening:** {short_mar_status(str(row.get('provisional_action_category_MAR', '')))}
- **MAR Gate Trace:** {row.get('mar_gate_trace', '')}{mar_conf_note}
- **SWH Screening:** {short_swh_status(str(row.get('provisional_action_category_SWH', '')))}
- **SWH Gate Trace:** {row.get('swh_gate_trace', '')}

---

### 3. Existing Water Structures (On-Site Audit Required)
{infra_note}

| Structure Type | Located in Field? (Yes / No) | Functional Condition (Good / Silted / Broken) | Water Retained (Full / Dry / Partial) |
|---|---|---|---|
| Earthen Check Dam / Nala Bund | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |
| Cement Nala Bund / Bandhara | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |
| Percolation Tank | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |
| Village / Farm Pond | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |
| Borewell Recharge Shaft | [ ] Yes  [ ] No | [ ] Good  [ ] Silted  [ ] Broken | [ ] Full  [ ] Dry  [ ] Partial |

---

### 4. Wells & Groundwater Verification (Agencies Kept Separate)
- **Mapped Government Stations:** {wells} total ({c_wells} CGWB observation wells, {g_wells} GSDA shallow dug wells)
- **CGWB Observation Wells (2015–2023):** {c_wells} mapped | Estimated trend: {cg_tr_s}
- **GSDA Shallow Dugwells (2015–2024):** {g_wells} mapped | Estimated trend: {gs_tr_s}
- **Phase 6/7 Combined Baseline Trend:** {trend_str}
- **Plain-Language Groundwater Summary:** {c_lbl} (`{c_code}`)
- **Measure 2–3 Local Dug/Bore Wells:**
  - Well 1 (Village: ____________): Depth to water: ________ m | Total depth: ________ m
  - Well 2 (Village: ____________): Depth to water: ________ m | Total depth: ________ m
  - Well 3 (Village: ____________): Depth to water: ________ m | Total depth: ________ m

---

### 5. Soil & Terrain Field Verification
- **Topsoil Clay Estimate:** ~{clay_pct:.1f}% | **Baseline Rainfall:** ~{rain_mm:.0f} mm/yr | **Mean Slope:** {float(row.get('village_slope_mean_deg', 0.0) or 0.0):.1f} deg
- **Field Soil Observed:** [ ] Heavy Black Clay (Vertisol)  [ ] Red Gravelly  [ ] Sandy Loam
- **Hard-Rock Foundation for Check Dams?** [ ] Yes  [ ] No  [ ] Uncertain

---

### 6. Verification Signatures
- **Field Surveyor:** _________________________  Date: __________
- **Sub-Divisional Engineer:** ________________  Date: __________
- **Gram Panchayat Representative:** __________  Date: __________
"""


def build_watershed_profile_pdf(row: pd.Series, prov_status: dict[str, Any]) -> bytes:
    """Render a clean A4 executive Watershed Profile PDF using matplotlib.PdfPages."""
    buf = io.BytesIO()

    name = str(row.get("display_area_name", "Watershed"))
    district = str(row.get("district", "Maharashtra"))
    taluka = str(row.get("taluka", ""))
    hid = int(row.get("HYBAS_ID", 0))
    tier_k = str(row.get("tier_key", "Tier 3"))
    tier_lbl = TIER_STYLES.get(tier_k, TIER_STYLES["Tier 3"])["label"]
    conf_k = str(row.get("confidence_tier", "Low"))
    conf_lbl = CONFIDENCE_STYLES.get(conf_k, CONFIDENCE_STYLES["Low"])["label"]
    rank_med = int(row.get("rank_median_planning", 0) or 0)
    ahp_score = float(row.get("score_S2_AHP_Expert", 0.0) or 0.0)
    area_km2 = float(row.get("sub_area_km2", 0.0) or 0.0)
    cov_pct = float(row.get("village_coverage_pct", 0.0) or 0.0)

    c_code = str(row.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
    gw_plain = GW_PLAIN_MAP.get(c_code, (c_code, "", ""))[0]
    cg_wells = int(row.get("cgwb_monitoring_well_count", 0) or 0)
    cg_tr_n = int(row.get("cgwb_trend_well_count", 0) or 0)
    gs_wells = int(row.get("gsda_monitoring_well_count", 0) or 0)
    gs_tr_n = int(row.get("gsda_trend_well_count", 0) or 0)
    cg_b = row.get("cgwb_trend_median_m_yr")
    gs_b = row.get("gsda_trend_median_m_yr")
    cg_ci_l, cg_ci_h = row.get("cgwb_sen_ci_low_m_yr"), row.get("cgwb_sen_ci_high_m_yr")
    gs_ci_l, gs_ci_h = row.get("gsda_sen_ci_low_m_yr"), row.get("gsda_sen_ci_high_m_yr")

    mar_txt = short_mar_status(str(row.get("provisional_action_category_MAR", "")))
    swh_txt = short_swh_status(str(row.get("provisional_action_category_SWH", "")))

    with PdfPages(buf) as pdf:
        fig = plt.figure(figsize=(8.27, 11.69), facecolor="#FFFFFF")

        ax_hdr = fig.add_axes([0.06, 0.86, 0.88, 0.10])
        ax_hdr.axis("off")
        ax_hdr.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor=PALETTE["sage_soft"], edgecolor=PALETTE["border"], linewidth=1))
        ax_hdr.text(0.025, 0.76, "JALDRISHTI-AI  |  MAHARASHTRA PILOT  |  WATERSHED PROFILE", fontsize=8.5, fontweight="bold", color=PALETTE["forest"])
        ax_hdr.text(0.025, 0.42, f"{name}", fontsize=16, fontweight="bold", color=PALETTE["text_primary"])
        ax_hdr.text(
            0.025,
            0.14,
            f"District: {district}  |  Taluka: {taluka or 'N/A'}  |  HYBAS_ID: {hid}  |  Area: {area_km2:.1f} sq km  |  Village Coverage: {cov_pct:.1f}%",
            fontsize=8.5,
            color=PALETTE["text_secondary"],
        )

        ax_top = fig.add_axes([0.06, 0.74, 0.88, 0.10])
        ax_top.axis("off")
        ax_top.text(0.0, 0.90, "1. AT A GLANCE", fontsize=10, fontweight="bold", color=PALETTE["forest"])
        summary_lines = [
            f"Priority Rank: #{rank_med} of 518   |   Tier: {tier_lbl}   |   Priority Score: {ahp_score:.2f} / 100",
            f"Evidence Confidence: {conf_lbl}   |   Stability: {row.get('stability_plain', '')}",
            textwrap.fill(f"Primary Stress Drivers: {row.get('top_drivers_summary', 'N/A')}", width=96),
        ]
        y_pos = 0.65
        for ln in summary_lines:
            ax_top.text(0.0, y_pos, ln, fontsize=9, color=PALETTE["text_primary"], va="top")
            y_pos -= 0.24

        ax_bar = fig.add_axes([0.27, 0.51, 0.65, 0.18])
        labels = [m["label"] for m in PILLAR_PLAIN_META][::-1]
        vals = [float(row.get(m["contrib_col"], 0.0) or 0.0) for m in PILLAR_PLAIN_META][::-1]
        maxes = [m["max_pts"] for m in PILLAR_PLAIN_META][::-1]
        y_idx = range(len(labels))
        ax_bar.barh(y_idx, maxes, color="#EEF1EB", edgecolor="none", height=0.52, label="Max pillar weight")
        bars = ax_bar.barh(y_idx, vals, color=PALETTE["forest"], height=0.52, label="Watershed score")
        ax_bar.set_yticks(list(y_idx))
        ax_bar.set_yticklabels(labels, fontsize=9, color=PALETTE["text_primary"])
        ax_bar.set_xlim(0, 42)
        ax_bar.set_xlabel("AHP Points Contributed (out of pillar maximum weight)", fontsize=8.5, color=PALETTE["text_secondary"])
        ax_bar.set_title("2. WHY THIS WATERSHED IS PRIORITISED (FOUR-PILLAR CONTRIBUTIONS)", loc="left", fontsize=9.5, fontweight="bold", color=PALETTE["forest"], pad=10)
        ax_bar.spines["top"].set_visible(False)
        ax_bar.spines["right"].set_visible(False)
        for bar, v, mx in zip(bars, vals, maxes):
            ax_bar.text(v + 0.6, bar.get_y() + bar.get_height() / 2, f"{v:.1f} / {mx:.0f}", va="center", fontsize=8.5, color=PALETTE["text_primary"])

        ax_body = fig.add_axes([0.06, 0.11, 0.88, 0.35])
        ax_body.axis("off")

        y = 0.96
        ax_body.text(0.0, y, "3. GROUNDWATER EVIDENCE (AGENCIES KEPT SEPARATE)", fontsize=10, fontweight="bold", color=PALETTE["forest"])
        y -= 0.08
        cg_ci_txt = f" | 95% CI [{float(cg_ci_l):+.3f}, {float(cg_ci_h):+.3f}]" if (pd.notna(cg_ci_l) and pd.notna(cg_ci_h)) else ""
        gs_ci_txt = f" | 95% CI [{float(gs_ci_l):+.3f}, {float(gs_ci_h):+.3f}]" if (pd.notna(gs_ci_l) and pd.notna(gs_ci_h)) else ""
        cg_line = (
            f"• CGWB Observation Wells (2015–2023): {cg_wells} mapped ({cg_tr_n} trend-eligible) | "
            + (f"Rate: {float(cg_b):+.3f} m/yr{cg_ci_txt}" if pd.notna(cg_b) else "No >=5-year trend (insufficient continuous observations)")
        )
        gs_line = (
            f"• GSDA Shallow Dugwells (2015–2024): {gs_wells} mapped ({gs_tr_n} trend-eligible) | "
            + (f"Rate: {float(gs_b):+.3f} m/yr{gs_ci_txt}" if pd.notna(gs_b) else "No >=5-year trend (insufficient continuous observations)")
        )
        for ln in [f"Plain-Language Status: {gw_plain}", cg_line, gs_line]:
            wrapped = textwrap.fill(ln, width=98)
            ax_body.text(0.0, y, wrapped, fontsize=8.6, color=PALETTE["text_primary"], va="top")
            y -= 0.055 * (wrapped.count("\n") + 1) + 0.015

        y -= 0.03
        ax_body.text(0.0, y, "4. CONSERVATION SCREENING & NEXT FIELD CHECKS", fontsize=10, fontweight="bold", color=PALETTE["forest"])
        y -= 0.075
        mar_conf_pdf = " [Agency conflict flagged — Category A retained pending field VES check]" if bool(row.get("mar_conflict_flag", False)) else ""
        scr_lines = [
            f"• Managed Aquifer Recharge (MAR): {mar_txt}{mar_conf_pdf}",
            f"• Surface Water Harvesting (SWH): {swh_txt}",
            textwrap.fill(f"• Boundary & Coverage Caveat: {row.get('border_caveat_detail', 'Full coverage')}", width=98),
            textwrap.fill(f"• Existing Infrastructure Inventory: {row.get('inventory_status', 'INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS')} ({row.get('inventory_data_policy', 'ABSENT_INVENTORY_IS_NOT_ZERO_INFRASTRUCTURE')})", width=98),
            "• Mandatory Next Checks: Local village well survey (if low confidence), VES resistivity sounding, stream-reach audit, and Gram Sabha alignment.",
        ]
        for ln in scr_lines:
            ax_body.text(0.0, y, ln, fontsize=8.6, color=PALETTE["text_primary"], va="top")
            y -= 0.055 * (ln.count("\n") + 1) + 0.015

        ax_ft = fig.add_axes([0.06, 0.04, 0.88, 0.05])
        ax_ft.axis("off")
        ax_ft.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor=PALETTE["amber_bg"], edgecolor=PALETTE["amber_border"], linewidth=0.8))
        ax_ft.text(
            0.02,
            0.50,
            "REGIONAL SCREENING — NOT FIELD VERIFIED. Screening results support planning and investigation; they are not civil engineering approval.",
            fontsize=8,
            fontweight="bold",
            color="#6E4E1B",
            va="center",
        )

        pdf.savefig(fig)
        plt.close(fig)

    return buf.getvalue()


def _col_letter(idx: int) -> str:
    """Convert 1-based column index to Excel column letters (A, B, ..., AA)."""
    letters = []
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        letters.append(chr(65 + rem))
    return "".join(reversed(letters))


def _df_to_sheet_xml(df: pd.DataFrame) -> str:
    """Serialize a DataFrame into a minimal valid OOXML worksheet."""
    lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        "<sheetData>",
    ]
    # Header row (row 1, bold style s="1")
    hdr_cells = []
    for c_idx, col_name in enumerate(df.columns, start=1):
        ref = f"{_col_letter(c_idx)}1"
        txt = xml_escape(str(col_name))
        hdr_cells.append(f'<c r="{ref}" s="1" t="inlineStr"><is><t>{txt}</t></is></c>')
    lines.append(f'<row r="1">{"".join(hdr_cells)}</row>')

    # Data rows
    for r_idx, row_vals in enumerate(df.itertuples(index=False, name=None), start=2):
        cells = []
        for c_idx, val in enumerate(row_vals, start=1):
            ref = f"{_col_letter(c_idx)}{r_idx}"
            if val is None or (isinstance(val, float) and math.isnan(val)) or pd.isna(val):
                continue
            if isinstance(val, bool):
                b_txt = "TRUE" if val else "FALSE"
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{b_txt}</t></is></c>')
            elif isinstance(val, (int, float)):
                cells.append(f'<c r="{ref}"><v>{val}</v></c>')
            else:
                txt = xml_escape(str(val))
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{txt}</t></is></c>')
        lines.append(f'<row r="{r_idx}">{"".join(cells)}</row>')

    lines.append("</sheetData></worksheet>")
    return "\n".join(lines)


def build_xlsx_workbook(sheets: dict[str, pd.DataFrame]) -> bytes:
    """Create a valid multi-sheet Excel (.xlsx) workbook purely from Python stdlib."""
    buf = io.BytesIO()
    sheet_items = list(sheets.items())

    content_overrides = "\n".join(
        f'  <Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        for i in range(1, len(sheet_items) + 1)
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '  <Default Extension="xml" ContentType="application/xml"/>\n'
        '  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>\n'
        '  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>\n'
        f"{content_overrides}\n</Types>"
    )

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>\n'
        "</Relationships>"
    )

    wb_sheets = "\n".join(
        f'    <sheet name="{xml_escape(name[:31])}" sheetId="{i}" r:id="rId{i}"/>'
        for i, (name, _) in enumerate(sheet_items, start=1)
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">\n'
        f"  <sheets>\n{wb_sheets}\n  </sheets>\n</workbook>"
    )

    wb_rel_rows = "\n".join(
        f'  <Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
        for i in range(1, len(sheet_items) + 1)
    )
    styles_rid = f"rId{len(sheet_items) + 1}"
    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        f"{wb_rel_rows}\n"
        f'  <Relationship Id="{styles_rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>\n'
        "</Relationships>"
    )

    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">\n'
        '  <fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>\n'
        '  <fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>\n'
        '  <borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>\n'
        '  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>\n'
        '  <cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>\n'
        "</styleSheet>"
    )

    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/styles.xml", styles_xml)
        for idx, (_, df_sheet) in enumerate(sheet_items, start=1):
            zf.writestr(f"xl/worksheets/sheet{idx}.xml", _df_to_sheet_xml(df_sheet))

    return buf.getvalue()


def build_action_plan_report_md(row: pd.Series, ip_res: dict[str, Any]) -> str:
    """Build a strictly grounded Catchment Action Plan report matching Sections A–E."""
    hid = int(row["HYBAS_ID"])
    name = str(row.get("unique_short_name", row.get("display_area_name", f"Catchment {hid}")))
    district = str(row.get("district", "Maharashtra"))
    taluka = str(row.get("taluka", ""))
    area_km2 = float(row.get("sub_area_km2", 0.0) or 0.0)
    cov_pct = float(row.get("village_coverage_pct", 0.0) or 0.0)
    tier_lbl = str(row.get("plain_tier_label", row.get("tier_key", "")))
    rank_disp = int(row.get("display_rank", row.get("rank_median_planning", 0)) or 0)
    cg_wells = int(row.get("cgwb_monitoring_well_count", 0) or 0)
    gs_wells = int(row.get("gsda_monitoring_well_count", 0) or 0)
    cg_b = row.get("cgwb_trend_median_m_yr")
    gs_b = row.get("gsda_trend_median_m_yr")
    c_code = str(row.get("conflict_class", "UNAVAILABLE_V3_FALLBACK"))
    gw_plain = GW_PLAIN_MAP.get(c_code, (c_code, "", ""))[0]

    lines = [
        f"# JalDrishti — Catchment Action Plan Screening Report",
        f"**Catchment:** {name} (`HYBAS_ID`: `{hid}`) | **District:** {district} | **Taluka:** {taluka or 'N/A'}",
        f"**Planning Notice:** Regional screening only — NOT field-verified or construction-ready engineering design.",
        "",
        "## A. Catchment Profile",
        f"- **Drainage Area:** {area_km2:.1f} sq km",
        f"- **Maharashtra Priority Tier & Rank:** {tier_lbl} (Rank #{rank_disp} of 518; AHP Score {float(row.get('score_S2_AHP_Expert', 0.0) or 0.0):.2f} / 100)",
        f"- **Village Map Coverage:** {cov_pct:.1f}% across {int(row.get('village_count_intersecting', 0) or 0)} intersected village polygons",
        "",
        "## B. Water Situation",
        f"- **Groundwater Status:** {gw_plain} (`{c_code}`)",
        f"- **CGWB Observation Wells (2015–2023):** {cg_wells} mapped ({int(row.get('cgwb_trend_well_count', 0) or 0)} multi-year) | Trend: {format_trend_plain(cg_b)}",
        f"- **GSDA Shallow Dug Wells (2015–2024):** {gs_wells} mapped ({int(row.get('gsda_trend_well_count', 0) or 0)} multi-year) | Trend: {format_trend_plain(gs_b)}",
        f"- **Primary Stress Drivers:** {row.get('top_drivers_summary', 'N/A')}",
        "",
        "## C. Physical Characteristics",
        f"- **Topsoil Composition:** Sand {float(row.get('village_sand_0_5cm_g_kg', 0.0) or 0.0):.0f} g/kg | Clay {float(row.get('village_clay_0_5cm_g_kg', 0.0) or 0.0):.0f} g/kg | Silt {float(row.get('village_silt_0_5cm_g_kg', 0.0) or 0.0):.0f} g/kg",
        f"- **Slope & Terrain:** Mean slope {float(row.get('village_slope_mean_deg', 0.0) or 0.0):.2f} deg | Flat (0–5 deg): {float(row.get('gentle_slope_0_5_pct', 0.0) or 0.0):.1f}% | Moderate (5–15 deg): {float(row.get('moderate_slope_5_15_pct', 0.0) or 0.0):.1f}% | Steep (>15 deg): {float(row.get('steep_exclusion_gt15_pct', 0.0) or 0.0):.1f}%",
        f"- **Land Cover & Runoff:** Cropland {float(row.get('village_cropland_pct', 0.0) or 0.0):.1f}% | Natural vegetation {float(row.get('village_natural_veg_pct', 0.0) or 0.0):.1f}% | Annual runoff {float(row.get('run_mm_syr', 0.0) or 0.0):.1f} mm/yr | Baseline rainfall {float(row.get('village_rainfall_baseline_mean_mm', 0.0) or 0.0):.0f} mm/yr",
        "",
        "## D. Intervention Assessment (Version 1 Screening Engine)",
    ]

    for s in ip_res.get("interventions", []):
        sup = ", ".join(
            f"{g.get('label', g.get('gate_id', ''))}: {g.get('observed', '')}"
            for g in s.get("gates", [])
            if g.get("status") == "PASS"
        ) or "None confirmed"
        unk = ", ".join(u["condition"] for u in s.get("unknown_conditions", [])) or "None"
        fail = ", ".join(f["condition"] for f in s.get("failed_conditions", [])) or "None"
        lines.extend(
            [
                f"### {s['name']} (`{s['regional_screening_eligibility']}`)",
                f"- **Spatial Extent:** {float(s.get('suitable_village_area_pct', 0.0) or 0.0):.1f}% of mapped area ({float(s.get('suitable_village_area_km2', 0.0) or 0.0):.1f} sq km)",
                f"- **Supporting Evidence:** {sup}",
                f"- **Failed Physical Conditions:** {fail}",
                f"- **Missing / Unknown Evidence:** {unk}",
                f"- **First Field Investigation:** {'; '.join(s.get('required_field_evidence', [])[:2])}",
                "",
            ]
        )

    lines.extend(
        [
            "## E. Catchment Planning Summary & Limits",
            f"- **Overall Priority Status:** `{ip_res.get('overall_priority_status', '')}`",
            f"- **Why Comparative Priority Remains Indeterminate:** {ip_res.get('overall_summary', 'Comparative site yield, structure saturation, and aquifer storativity cannot be observed from regional datasets alone.')}",
            "- **Design Boundary:** Do not use regional screening as construction engineering sanction, cost estimate, or site location blueprint until physical survey checks are completed.",
        ]
    )
    return "\n".join(lines)
