"""Regression and acceptance tests for the 5+1 JalDrishti structural UI redesign."""

from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from jaldrishti.intervention_priority import assess_watershed_interventions
from jaldrishti.ui.data_access import (
    build_results_export_df,
    build_statewide_intervention_table,
    compute_authoritative_ahp_verification,
    load_dashboard_data,
)
from jaldrishti.ui.pdf_export import (
    build_action_plan_report_md,
    build_watershed_profile_pdf,
    build_xlsx_workbook,
)


def test_authoritative_ahp_cr_and_no_cm_hr_in_ui_modules():
    """Verify AHP CR < 0.10 (true CR ~0.0004), conservation.py removal, and zero cm/hr labels in UI files."""
    chk = compute_authoritative_ahp_verification()
    assert abs(chk["cr_exact"] - 0.000398) < 1e-4
    assert chk["cr_exact"] < 0.10

    assert not (ROOT / "src" / "jaldrishti" / "ui" / "pages" / "conservation.py").exists()

    ui_files = [ROOT / "app.py"] + list((ROOT / "src" / "jaldrishti" / "ui").rglob("*.py"))
    for path in ui_files:
        assert "cm/hr" not in path.read_text(encoding="utf-8"), f"Disallowed cm/hr in {path}"


def test_exports_pdf_xlsx_and_action_plan_markdown():
    """Verify real PDF profiles, valid multi-sheet Excel workbooks, and grounded Action Plan Markdown exports."""
    df, _, _ = load_dashboard_data(ROOT)
    ip_tbl = build_statewide_intervention_table(df)
    res_df = build_results_export_df(df, ip_tbl)
    assert len(res_df) == 518
    assert "HYBAS_ID" in res_df.columns
    assert "Small Check Dams" in res_df.columns
    assert "S6 Ex-Border Score" in res_df.columns

    xlsx_bytes = build_xlsx_workbook({"Results": res_df.head(15), "Summary": res_df[["HYBAS_ID", "District"]].head(5)})
    with zipfile.ZipFile(io.BytesIO(xlsx_bytes)) as zf:
        names = set(zf.namelist())
        assert "[Content_Types].xml" in names
        assert "xl/workbook.xml" in names
        assert "xl/worksheets/sheet1.xml" in names
        assert "xl/worksheets/sheet2.xml" in names

    for hid in (4081078260, 4080031100, 4081008980):
        row = df[df["HYBAS_ID"] == hid].iloc[0]
        pdf_bytes = build_watershed_profile_pdf(row, prov_status={"registry_available": True})
        assert pdf_bytes.startswith(b"%PDF-1."), f"Invalid PDF header for {hid}"
        assert b"/Type /Page" in pdf_bytes
        assert b"%%EOF" in pdf_bytes
        assert len(pdf_bytes) > 5000

        md_txt = build_action_plan_report_md(row, assess_watershed_interventions(row))
        assert "## A. Catchment Profile" in md_txt
        assert "## D. Intervention Assessment" in md_txt
        assert "## E. Catchment Planning Summary & Limits" in md_txt


def test_home_navigation_and_action_plan_handoff():
    """Verify 5-item primary navigation, statewide Home focus, and handoff to Catchment Action Plans."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45)
    at.run()
    assert len(at.exception) == 0

    sidebar_labels = [b.label for b in at.sidebar.button]
    assert sidebar_labels == [
        "Home",
        "Explore Catchments",
        "Groundwater Assessment",
        "Results & Downloads",
        "Catchment Action Plans",
    ]

    blob = "\n".join(m.value for m in at.markdown)
    assert "Understand where water needs attention." in blob
    assert "518" in blob
    assert "76" in blob
    assert "12" in blob
    assert "75" in blob
    assert "59 catchments" in blob
    assert "87 catchments" in blob

    at.button(key="ov_open_selected").click().run()
    assert len(at.exception) == 0
    ap_blob = "\n".join(m.value for m in at.markdown)
    assert "Catchment Action Plans" in ap_blob
    assert "A. Catchment profile" in ap_blob


def test_explore_catchments_search_compare_and_handoff():
    """Verify Explore Catchments filtering, empty state reset, 3-way compare, and handoff."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45)
    at.run()
    at.sidebar.button(key="nav_btn_explore_catchments").click().run()
    assert len(at.exception) == 0

    blob = "\n".join(m.value for m in at.markdown)
    assert "Explore Catchments" in blob
    assert "Compare up to three catchments side by side" in blob
    assert len(at.multiselect(key="ws_compare_multi").value) == 3

    at.text_input(key="ws_search").set_value("NONEXISTENT_BASIN_XYZ").run()
    assert len(at.exception) == 0
    assert any("No catchments match" in m.value for m in at.markdown)
    at.button(key="ws_empty_clear").click().run()
    assert len(at.exception) == 0
    assert at.text_input(key="ws_search").value == ""
    assert "Showing <strong>518 of 518</strong> catchments" in "\n".join(m.value for m in at.markdown)


def test_action_plans_sections_a_through_f_for_contrasting_catchments():
    """Verify Sections A–F across Malshiras, Pen, and Akrani on Catchment Action Plans."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45)
    at.run()
    at.sidebar.button(key="nav_btn_catchment_action_plans").click().run()
    assert len(at.exception) == 0

    ap_blob = "\n".join(m.value for m in at.markdown)
    for sec in (
        "A. Catchment profile",
        "B. Water situation",
        "C. Physical characteristics",
        "D. Intervention assessment",
        "E. Catchment planning summary",
        "F. Report export",
    ):
        assert sec in ap_blob, f"Missing Action Plan section: {sec}"

    # 1. Malshiras (4081078260) -> indeterminate among multiple worth-investigating options + slope scale note
    mal_opt = next(o for o in at.selectbox(key="ap_picker").options if "Malshiras" in o)
    at.selectbox(key="ap_picker").set_value(mal_opt).run()
    assert len(at.exception) == 0
    mal_blob = "\n".join(m.value for m in at.markdown)
    assert "INDETERMINATE_AMONG_ELIGIBLE" in mal_blob
    assert "Not identified at village scale" in mal_blob

    # 2. Pen (4080031100) -> 0 wells -> insufficient evidence for Percolation ponds
    pen_opt = next(o for o in at.selectbox(key="ap_picker").options if "Pen, Raigad" in o)
    at.selectbox(key="ap_picker").set_value(pen_opt).run()
    assert len(at.exception) == 0
    pen_blob = "\n".join(m.value for m in at.markdown)
    assert "Insufficient evidence" in pen_blob
    assert "INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS" in pen_blob

    # 3. Akrani (4081008980) -> Single provisional candidate (Slope trenches & stone plugs)
    akr_opt = next(o for o in at.selectbox(key="ap_picker").options if "Akrani" in o)
    at.selectbox(key="ap_picker").set_value(akr_opt).run()
    assert len(at.exception) == 0
    akr_blob = "\n".join(m.value for m in at.markdown)
    assert "SINGLE_PROVISIONAL_CANDIDATE" in akr_blob


def test_groundwater_results_downloads_and_methodology():
    """Verify Groundwater Assessment, Results & Downloads portal (518 rows), and 7-section Methodology."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45)
    at.run()

    # Page 3 — Groundwater Assessment
    at.sidebar.button(key="nav_btn_groundwater_assessment").click().run()
    assert len(at.exception) == 0
    gw_blob = "\n".join(m.value for m in at.markdown)
    assert "What is happening to underground water?" in gw_blob
    assert "Deep Government Wells (2015–2023)" in gw_blob
    assert "Shallow Village Dug Wells (2015–2024)" in gw_blob
    assert "N = 355" in gw_blob
    assert "N = 449" in gw_blob

    # Page 4 — Results & Downloads
    at.sidebar.button(key="nav_btn_results_downloads").click().run()
    assert len(at.exception) == 0
    res_blob = "\n".join(m.value for m in at.markdown)
    assert "Results &amp; Downloads" in res_blob or "Results & Downloads" in res_blob
    assert "Showing <strong>518 of 518</strong> catchments" in res_blob
    assert len(at.dataframe) >= 1

    at.selectbox(key="res_view").set_value("Consensus & Scenarios (S1–S7)").run()
    assert len(at.exception) == 0

    at.text_input(key="res_search").set_value("NO_SUCH_CATCHMENT_XYZ").run()
    assert len(at.exception) == 0
    at.button(key="res_reset").click().run()
    assert len(at.exception) == 0
    assert "Showing <strong>518 of 518</strong> catchments" in "\n".join(m.value for m in at.markdown)

    # Footer -> About & Methodology
    at.button(key="footer_about_btn").click().run()
    assert len(at.exception) == 0
    meth_blob = "\n".join(m.value for m in at.markdown)
    for sec in (
        "1. About JalDrishti",
        "2. Data used",
        "3. How priorities are calculated",
        "4. How groundwater is assessed",
        "5. How interventions are screened",
        "6. Scientific assumptions and limitations",
        "7. Data sources and references",
    ):
        assert sec in meth_blob, f"Missing Methodology section: {sec}"
    assert "0.000398" in meth_blob or "0.0004" in meth_blob
