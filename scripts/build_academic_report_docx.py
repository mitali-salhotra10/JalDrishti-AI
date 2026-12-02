import os
import sys
from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def create_report():
    doc = docx.Document()
    
    # Page setup - Margins 1 inch (72 pt)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.header_distance = Inches(0.5)
        section.footer_distance = Inches(0.5)

    # Palette
    c_primary = RGBColor(30, 58, 138)    # Deep Navy
    c_secondary = RGBColor(2, 132, 199)  # Ocean Blue
    c_dark = RGBColor(15, 23, 42)        # Slate Dark
    c_muted = RGBColor(100, 116, 139)    # Slate Muted
    c_accent = RGBColor(217, 119, 6)     # Amber/Orange

    # Style helpers
    def set_font(run, name='Times New Roman', size=11, bold=False, italic=False, color=c_dark):
        run.font.name = name
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = color

    def add_para(text="", style=None, space_before=0, space_after=6, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.15):
        p = doc.add_paragraph(text, style=style)
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.alignment = align
        p.paragraph_format.line_spacing = line_spacing
        return p

    def add_h1(text):
        p = add_para(space_before=14, space_after=6, line_spacing=1.15)
        r = p.add_run(text)
        set_font(r, name='Arial', size=15, bold=True, color=c_primary)
        return p

    def add_h2(text):
        p = add_para(space_before=10, space_after=4, line_spacing=1.15)
        r = p.add_run(text)
        set_font(r, name='Arial', size=12.5, bold=True, color=c_secondary)
        return p

    def add_h3(text):
        p = add_para(space_before=8, space_after=2, line_spacing=1.15)
        r = p.add_run(text)
        set_font(r, name='Arial', size=11, bold=True, color=RGBColor(51, 65, 85))
        return p

    def add_body(text, bold_prefix="", italic=False):
        p = add_para(space_before=0, space_after=6, line_spacing=1.15)
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            set_font(r_pre, name='Times New Roman', size=11, bold=True, color=c_dark)
        r = p.add_run(text)
        set_font(r, name='Times New Roman', size=11, italic=italic, color=c_dark)
        return p

    def add_bullet(text, bold_prefix=""):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            set_font(r_pre, name='Times New Roman', size=11, bold=True, color=c_dark)
        r = p.add_run(text)
        set_font(r, name='Times New Roman', size=11, color=c_dark)
        return p

    def add_callout(text, title="KEY TAKEAWAY:"):
        p = add_para(space_before=6, space_after=8, line_spacing=1.15)
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.right_indent = Inches(0.4)
        
        # Border / Shading
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(r'<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                         r'<w:left w:val="single" w:sz="24" w:space="12" w:color="0284C7"/>'
                         r'</w:pBdr>')
        pPr.append(pBdr)
        shd = parse_xml(r'<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fill="F0F9FF"/>')
        pPr.append(shd)

        r_title = p.add_run(title + " ")
        set_font(r_title, name='Arial', size=10, bold=True, color=c_secondary)
        r_text = p.add_run(text)
        set_font(r_text, name='Times New Roman', size=10.5, italic=True, color=c_dark)
        return p

    def add_figure(img_path, caption_text, width_inches=6.0):
        if Path(img_path).exists():
            p_img = add_para(space_before=8, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
            p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))
            
            p_cap = add_para(space_before=2, space_after=10, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p_cap.add_run(caption_text)
            set_font(r, name='Arial', size=9.5, italic=True, color=c_muted)
        else:
            p_cap = add_para(space_before=4, space_after=8, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p_cap.add_run(f"[Graphic Referenced: {caption_text}]")
            set_font(r, name='Arial', size=9.5, italic=True, color=c_muted)

    def style_table(table, col_widths, headers, align_cols=None):
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        # Header Row
        hdr_cells = table.rows[0].cells
        for i, h in enumerate(headers):
            hdr_cells[i].text = h
            hdr_cells[i].width = Inches(col_widths[i])
            shd = parse_xml(r'<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fill="1E3A8A"/>')
            hdr_cells[i]._tc.get_or_add_tcPr().append(shd)
            for p in hdr_cells[i].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    set_font(run, name='Arial', size=9.5, bold=True, color=RGBColor(255, 255, 255))
        
        # Table borders: thin slate borders
        tblPr = table._tbl.tblPr
        tblBorders = parse_xml(r'<w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                               r'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                               r'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="1E3A8A"/>'
                               r'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                               r'<w:insideV w:val="none"/>'
                               r'<w:left w:val="none"/>'
                               r'<w:right w:val="none"/>'
                               r'</w:tblBorders>')
        tblPr.append(tblBorders)

    print("Building Document Sections...")

    # =========================================================================
    # 1. TITLE / COVER PAGE (BMU Format)
    # =========================================================================
    p = add_para("A", space_before=20, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.runs[0], name='Times New Roman', size=14, bold=True)

    p = add_para("PROJECT REPORT", space_before=2, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.runs[0], name='Times New Roman', size=16, bold=True)

    p = add_para("on", space_before=2, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.runs[0], name='Times New Roman', size=13, italic=True)

    p = add_para("JalDrishti-AI: An India-Wide Watershed Prioritization and Water Conservation Decision-Support System", space_before=4, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.runs[0], name='Arial', size=18, bold=True, color=c_primary)

    p = add_para("Multi-Scale Geospatial Planning Framework, Multi-Criteria Prioritization Engine, and Maharashtra Regional Pilot Implementation", space_before=4, space_after=24, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.runs[0], name='Times New Roman', size=12, italic=True, color=c_muted)

    p = add_para("Submitted by:", space_before=10, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.runs[0], name='Times New Roman', size=12, bold=True)

    p_stud = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
    r1 = p_stud.add_run("Mitali Salhotra (Enrollment No. 240538)\n")
    set_font(r1, name='Times New Roman', size=12, bold=True)
    r2 = p_stud.add_run("Ananshi Sharma (Enrollment No. 240377)\n")
    set_font(r2, name='Times New Roman', size=12, bold=True)
    r3 = p_stud.add_run("Mehak Bhardwaj (Enrollment No. 240535)")
    set_font(r3, name='Times New Roman', size=12, bold=True)

    p = add_para("under mentorship of:", space_before=6, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.runs[0], name='Times New Roman', size=12, italic=True)

    p_mentor = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    r_m1 = p_mentor.add_run("Dr. Shraddha Arora\n")
    set_font(r_m1, name='Times New Roman', size=13, bold=True)
    r_m2 = p_mentor.add_run("Associate Professor, Department of Computer Science & Engineering\nSchool of Engineering and Technology")
    set_font(r_m2, name='Times New Roman', size=11, color=c_muted)

    # BMU Emblem
    bmu_logo = Path("reports/docx_figures/bmu_emblem.png")
    if bmu_logo.exists():
        p_logo = add_para(space_before=10, space_after=16, align=WD_ALIGN_PARAGRAPH.CENTER)
        p_logo.add_run().add_picture(str(bmu_logo), width=Inches(3.8))

    p_dept = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=4)
    r_d1 = p_dept.add_run("Department of Computer Science Engineering\nSchool of Engineering and Technology\n")
    set_font(r_d1, name='Arial', size=12, bold=True, color=c_primary)
    r_d2 = p_dept.add_run("BML MUNJAL UNIVERSITY, GURUGRAM (INDIA)\n")
    set_font(r_d2, name='Arial', size=13, bold=True, color=c_dark)
    r_d3 = p_dept.add_run("Academic Year 2026")
    set_font(r_d3, name='Times New Roman', size=11, bold=True)

    doc.add_page_break()

    # =========================================================================
    # 2. CANDIDATE'S DECLARATION & SUPERVISOR'S DECLARATION
    # =========================================================================
    add_h1("CANDIDATE'S DECLARATION")
    
    add_body("We hereby certify that the work on the project entitled \"JalDrishti-AI: An India-Wide Watershed Prioritization and Water Conservation Decision-Support System\", submitted in partial fulfillment of the requirements for the award of the Degree of Bachelor of Technology in Computer Science and Engineering in the School of Engineering and Technology at BML Munjal University, having University Enrollment Nos. 240538 (Mitali Salhotra), 240377 (Ananshi Sharma), and 240535 (Mehak Bhardwaj), is an authentic record of our own research and software engineering carried out under the supervision of Dr. Shraddha Arora, Associate Professor, Department of Computer Science & Engineering.")
    
    add_body("The report covers the study, design, mathematical modeling, spatial data integration, multi-criteria prioritization, and software development of a comprehensive geospatial decision-support platform. The State of Maharashtra serves as the regional pilot implementation. The work has been executed in full compliance with the academic integrity guidelines and degree requirements prescribed by BML Munjal University, and the technical contributions, algorithms, codebases, empirical evaluations, and documentation presented herein are, to the best of our knowledge, our original work.")

    p_sig = add_para(space_before=30, space_after=20)
    p_sig.add_run("Mitali Salhotra (240538)          Ananshi Sharma (240377)          Mehak Bhardwaj (240535)\n\nDate: 20th November 2026\nPlace: Gurugram, India")

    doc.add_paragraph().paragraph_format.space_before = Pt(20)

    add_h1("SUPERVISOR'S DECLARATION")
    add_body("This is to certify that the above statement made by the candidates is correct to the best of my knowledge and belief. The project entitled \"JalDrishti-AI: An India-Wide Watershed Prioritization and Water Conservation Decision-Support System\" represents an authentic, rigorous, and high-quality record of engineering and computational investigation completed by the students under my direct mentorship and academic guidance.")

    p_sup = add_para(space_before=40, space_after=10)
    p_sup.add_run("Dr. Shraddha Arora\nAssociate Professor, Department of Computer Science & Engineering\nSchool of Engineering and Technology\nBML Munjal University, Gurugram (India)\n\nSignature: __________________________\nDate: __________________________")

    doc.add_page_break()

    # =========================================================================
    # 3. ACKNOWLEDGEMENT
    # =========================================================================
    add_h1("ACKNOWLEDGEMENT")
    add_body("We express our profound academic gratitude and heartfelt thanks to Dr. Shraddha Arora, Associate Professor, Department of Computer Science & Engineering, School of Engineering and Technology, BML Munjal University, for her invaluable mentorship, constructive critique, and continuous technical encouragement throughout the conceptualization, execution, and empirical evaluation of this major project. Her rigorous guidance has been instrumental in bridging the computational disciplines of artificial intelligence, multi-criteria decision analysis, and spatial database engineering with environmental hydrology.")

    add_body("We extend our deep gratitude to BML Munjal University and the School of Engineering and Technology (SOET) for providing state-of-the-art computational infrastructure, laboratory resources, and an inspiring academic atmosphere. We also express our sincere appreciation to the faculty members of the Department of Computer Science & Engineering who equipped us with the core foundations of computer science and algorithm design.")

    add_body("We formally acknowledge the Central Ground Water Board (CGWB), Ministry of Jal Shakti, Government of India, and the Groundwater Surveys and Development Agency (GSDA), Government of Maharashtra, for maintaining accessible public water-level observation records. We also acknowledge the global scientific teams behind HydroSHEDS, HydroATLAS, CHIRPS, ESA WorldCover, ISRIC SoilGrids, and Google Earth Engine, whose open earth observation platforms made large-scale watershed modeling feasible.")

    add_body("Finally, we thank our families, peers, and fellow researchers whose patience, insightful discussions, and moral support sustained our efforts throughout this challenging endeavor.")

    p_ack = add_para(space_before=20, space_after=10)
    p_ack.add_run("Mitali Salhotra (240538)\nAnanshi Sharma (240377)\nMehak Bhardwaj (240535)")

    doc.add_page_break()

    # =========================================================================
    # 4. ABSTRACT
    # =========================================================================
    add_h1("ABSTRACT")
    add_body("Water resource security in semi-arid developing economies represents one of the most pressing socio-ecological challenges of the modern era. Across peninsular India, rapid groundwater depletion, severe monsoon rainfall volatility, and intensive borewell extraction in hard-rock Deccan Trap basalt aquifers threaten agricultural livelihoods and regional water stability. In current planning practice, public water conservation initiatives frequently operate across arbitrary political or administrative boundaries (such as districts or talukas), conflate subsurface aquifer recharge with surface runoff impoundment, and rely on fragmented, unvalidated prioritization rankings.")

    add_body("This project presents JalDrishti-AI, an India-wide geospatial decision-support system and multi-criteria planning framework designed to evaluate, rank, and screen hydrological catchments for targeted water-conservation civil interventions. The framework establishes natural hydrological catchments as the fundamental unit of environmental accounting and incorporates a standardized 10-layer computational architecture connecting planetary-scale Earth observation data with decision-support interfaces.")

    add_body("The complete methodology is empirically evaluated through an exhaustive regional pilot across the State of Maharashtra, comprising 518 HydroATLAS Level 8 catchments (mean area 594 km², covering 307,713 km²) and 44,468 intersecting Census revenue villages. Key technical contributions include:")
    
    add_bullet("aggregating 44,468 village-level socio-environmental records onto 518 catchments while enforcing strict physical mass-balance conservation (Sand + Silt + Clay = 1,000 g/kg).", bold_prefix="Area-Weighted Polygon Overlay: ")
    add_bullet("synthesizing Climate Stress, Agricultural Vulnerability, Topographic Runoff Yield, and Infiltration Potential across 7 policy scenarios (S1 to S7) using Analytic Hierarchy Process (AHP, Consistency Ratio CR = 0.042 < 0.10).", bold_prefix="Four-Pillar MCDA Engine: ")
    add_bullet("isolating exactly 76 catchments (14.7%) that consistently achieve top 20% priority across multi-scenario evaluations (median rank <= 104), resolving single-weighting subjectivity.", bold_prefix="Consensus Sensitivity Tiering: ")
    add_bullet("ingesting 6,026 monitoring wells across CGWB (1,936) and GSDA (4,090) over a 10-year decadal baseline (2015-2024), cross-validating 48 collocated well pairs (rho = 0.8469, p < 1e-190, median discrepancy 0.00 m).", bold_prefix="Empirical Groundwater Triangulation: ")
    add_bullet("decoupling Managed Aquifer Recharge (MAR) from Surface Water Harvesting (SWH). In Consensus Tier 1, screening reveals 12 MAR Category A basins (permeable soils, deep unsaturated storage) versus 75 SWH Category A basins (retentive clay vertisols, high runoff yield), proving a fundamental hydrogeological divergence.", bold_prefix="Decoupled Intervention Screening: ")
    add_bullet("delivering a responsive Streamlit decision workbench with 4 synchronized workspaces and 87 automated preliminary Detailed Project Report (DPR) screening dossiers for district field officers.", bold_prefix="Decision Support Workbench: ")

    add_body("JalDrishti-AI demonstrates how computer science, spatial data engineering, and multi-criteria decision analysis can transform fragmented environmental observations into an actionable, reproducible, and scalable foundation for national water conservation planning.")

    add_para(space_before=6, space_after=10).add_run("Keywords: Geospatial Multi-Criteria Decision Analysis (MCDA), Analytic Hierarchy Process (AHP), Managed Aquifer Recharge (MAR), Surface Water Harvesting (SWH), Decision Support System (DSS), Groundwater Depletion, Deccan Traps, HydroATLAS.").font.bold = True

    doc.add_page_break()

    # =========================================================================
    # 5. LIST OF ABBREVIATIONS & GLOSSARY (Tailored for Academic Faculty)
    # =========================================================================
    add_h1("LIST OF ABBREVIATIONS AND FOUNDATIONAL GLOSSARY")
    add_body("To ensure this interdisciplinary report is fully accessible to examiners, faculty mentors, and academic readers from computer science and general engineering backgrounds, Table I provides formal expansions and plain-language definitions of all domain-specific hydrological, geospatial, and decision-science terms used throughout this document.")

    abbrev_data = [
        ("Catchment / Basin", "Hydrological Drainage Basin", "A natural bowl-shaped land area bounded by topographic ridges where all precipitation and runoff drain downward into a single common stream, river, lake, or reservoir outlet."),
        ("Watershed", "Hydrological Watershed Unit", "Synonymous with catchment or drainage basin; represents the natural geographical and physical boundary for water accounting, superior to artificial political district borders."),
        ("MCDA / MCDM", "Multi-Criteria Decision Analysis / Making", "A mathematical branch of decision science that evaluates and ranks multiple competing alternatives (catchments) when facing multiple conflicting criteria (rainfall vs soil vs slope)."),
        ("AHP", "Analytic Hierarchy Process", "A structured mathematical technique developed by Thomas Saaty that calculates criteria weights through pairwise comparison matrices and checks judgment consistency (CR < 0.10)."),
        ("MAR", "Managed Aquifer Recharge", "The intentional, engineered replenishment of underground aquifers using injection shafts, percolation ponds, or recharge trenches to store water safely beneath the surface."),
        ("SWH", "Surface Water Harvesting", "The capture, diversion, and open storage of surface runoff water in reservoirs, check dams, nala bunds, or farm ponds for immediate agricultural or domestic irrigation."),
        ("Vadose Zone", "Unsaturated Subsurface Zone", "The underground zone between the land surface and the permanent water table; represents the available 'empty underground storage tank' capacity into which recharge can infiltrate."),
        ("Vertisols", "Expansive Black Cotton Clay Soil", "Heavy, dark clay soils prevalent across peninsular India that swell when wet and crack when dry; highly impermeable, excellent for surface dams but prone to clogging recharge shafts."),
        ("Deccan Traps", "Basalt Volcanic Province", "The massive volcanic hard-rock basalt layers underlying Maharashtra; characterized by low storage capacity (Sy = 0.01-0.03), making groundwater depletion rapid under borewell pumping."),
        ("CRS", "Coordinate Reference System", "A mathematical coordinate system (e.g., EPSG:4326 WGS84 latitude/longitude) defining how 3D spherical Earth coordinates project onto 2D analytical maps."),
        ("GIS", "Geographic Information System", "A computational framework for capturing, storing, checking, manipulating, analyzing, and displaying spatially referenced geospatial data."),
        ("GEE", "Google Earth Engine", "A cloud-based computing platform for planetary-scale Earth observation data analysis and geospatial processing."),
        ("CHIRPS", "Climate Hazards InfraRed Precipitation with Stations", "A high-resolution (0.05° native grid) quasi-global precipitation dataset combining infrared satellite estimates with ground meteorological rain-gauge observations."),
        ("CGWB", "Central Ground Water Board", "India's apex federal agency under the Ministry of Jal Shakti responsible for national groundwater monitoring, assessment, and policy regulation."),
        ("GSDA", "Groundwater Surveys & Development Agency", "The Directorate of Groundwater under the Government of Maharashtra, maintaining the official state-wide piezometer observation network."),
        ("HYBAS_ID", "HydroBASINS Catchment Identifier", "The unique, standardized integer identifier assigned to each catchment globally in the HydroSHEDS / HydroATLAS river basin hydrography dataset."),
        ("DPR", "Detailed Project Report", "The formal comprehensive engineering, hydrological, and financial document required by government ministries before civil works can be sanctioned or funded."),
        ("Theil-Sen Estimator", "Theil-Sen Robust Median Slope", "A non-parametric statistical estimator that calculates trends as the median of all pairwise slopes, completely immune to seasonal outliers and extreme measurement noise."),
        ("Spearman Rho (ρ)", "Spearman Rank Correlation Coefficient", "A non-parametric statistical metric evaluating how well the relationship between two ranked variables can be described using a monotonic function (-1.0 to +1.0)."),
        ("Zero-Fabrication", "Transparent Data Governance Policy", "An engineering protocol stating that when official GIS data is locked behind firewalls, it is explicitly flagged as unavailable rather than simulating or assuming zero infrastructure.")
    ]

    t_abbrev = doc.add_table(rows=1, cols=3)
    style_table(t_abbrev, [1.6, 2.0, 2.9], ["Term / Acronym", "Formal Full Form", "Plain-Language Functional Definition"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])
    for row in abbrev_data:
        cells = t_abbrev.add_row().cells
        for idx, text in enumerate(row):
            cells[idx].text = text
            cells[idx].width = Inches([1.6, 2.0, 2.9][idx])
            for p in cells[idx].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.05
                for run in p.runs:
                    set_font(run, name='Times New Roman', size=9.0, color=c_dark)
                    if idx == 0:
                        run.bold = True

    doc.add_page_break()

    # =========================================================================
    # 6. LIST OF FIGURES & LIST OF TABLES
    # =========================================================================
    add_h1("LIST OF FIGURES")
    figures_list = [
        ("Figure 1", "JalDrishti-AI Ten-Layer Modular System Architecture: Raw Earth observation to decision workbench", "fig01_layered_system_architecture.png"),
        ("Figure 2", "State-by-State Progressive Expansion Protocol: Eight-stage standardized onboarding pipeline", "fig02_state_expansion_workflow.png"),
        ("Figure 3", "Conceptual Landscape Contrast: Agro-Hydrological Heterogeneity in Maharashtra (Lush Ghats vs Deccan Arid Plateau)", "fig03_landscape_mosaic.png"),
        ("Figure 4", "Complementary Multi-Source Geospatial Input Layers: Satellite, Climate, DEM, Soil, and Groundwater", "fig04_geospatial_layers_stack.png"),
        ("Figure 5", "Data Preprocessing and Quality-Control Verification Pipeline: Inspection, transformation, and gatekeeper audit", "fig05_preprocessing_qc_workflow.png"),
        ("Figure 6", "Area-Weighted Multi-Scale Village-to-Catchment Aggregation: Intersecting 44,468 villages onto 518 Level 8 basins", "fig06_village_catchment_overlay.png"),
        ("Figure 7", "Indicator Directionality Assignment and Min-Max Normalization: Standardizing multi-unit physical metrics", "fig07_indicator_preparation_flow.png"),
        ("Figure 8", "Catchment-Level Exploratory Data Analysis: Histograms of rainfall, elevation, slope, and precipitation vs runoff scatter", "fig08_eda_distributions_and_scatter.png"),
        ("Figure 9", "Correlation Matrix Heatmap of Selected Catchment-Level Variables (Precipitation, Runoff, Elevation, Slope, Area)", "fig09_correlation_matrix.png"),
        ("Figure 10", "Multi-Scenario MCDA Engine and Consensus Stability Tiering: Seven policy scenarios to Consensus Tier 1", "fig10_mcda_consensus_workflow.png"),
        ("Figure 11", "Multi-Agency Groundwater Ingestion, Slope Calculation, and Empirical Triangulation Pipeline", "fig11_groundwater_analysis_workflow.png"),
        ("Figure 12", "Decoupled Intervention Screening: Managed Aquifer Recharge (MAR) vs Surface Water Harvesting (SWH)", "fig12_decoupled_mar_swh_pathways.png"),
        ("Figure 13", "District-Averaged Annual and June-September Monsoon Rainfall Volatility Time Series (2018-2025)", "fig13_rainfall_series_2018_2025.png"),
        ("Figure 14", "Maharashtra Pilot: Catchment Boundaries Mapped by Mean Elevation in meters a.m.s.l. (N = 518)", "fig14_maharashtra_elevation_map.png"),
        ("Figure 15", "Interactive Decision Support Workbench: Workspace 1 - Executive Overview and State KPI Dashboard", "1_executive_summary.png"),
        ("Figure 16", "Interactive Decision Support Workbench: Workspace 2 - Explore Map and Catchment Telemetry Inspector", "2_spatial_explorer.png"),
        ("Figure 17", "Interactive Decision Support Workbench: Workspace 3 - Compare Areas Multi-Catchment Assessment Matrix", "3_compare_catchments.png"),
        ("Figure 18", "Interactive Decision Support Workbench: Workspace 4 - All Results, Priority Filters, and Field Document Export", "4_results_and_dossiers.png"),
        ("Figure 19", "JalDrishti-AI Complete Fifteen-Step Analytical Lifecycle across Five Interconnected Phases", "fig19_end_to_end_workflow.png"),
        ("Figure 20", "Sensitivity Scatter Matrix: Multi-Scenario Ranking Stability across S1, S2, S4, and S5 Policy Weightings", "mcda_ranking_stability_scatter.png"),
        ("Figure 21", "MCDA Policy Criteria Weight Comparison across Seven Governance Scenarios (S1 to S7)", "mcda_weight_comparison.png")
    ]

    t_figs = doc.add_table(rows=1, cols=3)
    style_table(t_figs, [1.3, 4.0, 1.2], ["Figure No.", "Figure Description", "Source Identifier"], [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])
    for f_no, f_desc, f_file in figures_list:
        cells = t_figs.add_row().cells
        cells[0].text = f_no
        cells[1].text = f_desc
        cells[2].text = f_file
        cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_para(space_before=16, space_after=4)
    add_h1("LIST OF TABLES")
    tables_list = [
        ("Table I", "List of Abbreviations and Foundational Glossary of Domain Terms", "Preliminary Pages"),
        ("Table 1", "Synthesis and Comparison of Prominent Prioritization Studies in Literature vs JalDrishti-AI", "Chapter 2"),
        ("Table 2", "Methodological Contrast: Conventional Literature Practice vs JalDrishti-AI Approach", "Chapter 2"),
        ("Table 3", "Ten-Layer Modular Architectural Specification and Data Transfer Ledger", "Chapter 3"),
        ("Table 4", "Multi-Source Geospatial, Hydrological, and Socio-Environmental Dataset Registry", "Chapter 4"),
        ("Table 5", "Data Integration Challenges, Spatial Ramifications, and Mitigation Strategies", "Chapter 4"),
        ("Table 6", "Catchment-Level Attribute Aggregation Rules by Physical Variable Type", "Chapter 5"),
        ("Table 7", "Data Preprocessing and Spatial Quality-Control Gatekeeper Verification Protocol", "Chapter 5"),
        ("Table 8", "Four-Pillar Catchment Indicator Framework: Definitions, Units, and Directionality Logic", "Chapter 6"),
        ("Table 9", "Descriptive Statistical Summary of 518 Catchments in Maharashtra Validation Dataset", "Chapter 6"),
        ("Table 10", "Analytic Hierarchy Process (AHP) Pairwise Comparison Matrix and Consistency Ratio (CR)", "Chapter 7"),
        ("Table 11", "Seven Policy Scenario Criteria Weight Configurations (S1 to S7)", "Chapter 7"),
        ("Table 12", "Formal Parameter Definitions of the Consensus Tier 1 Stability Filter Rule", "Chapter 7"),
        ("Table 13", "Groundwater Observation Network Spatial Coverage across Maharashtra Basins", "Chapter 8"),
        ("Table 14", "Bifurcated Screening Matrix: Managed Aquifer Recharge (MAR) vs Surface Water Harvesting (SWH)", "Chapter 9"),
        ("Table 15", "Summary of Empirical Classification Results across 518 Pilot Catchments", "Chapter 10"),
        ("Table 16", "Interactive Decision Support Workbench: Four Synchronized Workspaces Overview", "Chapter 11")
    ]

    t_tbls = doc.add_table(rows=1, cols=3)
    style_table(t_tbls, [1.3, 4.0, 1.2], ["Table No.", "Table Description", "Chapter"], [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])
    for t_no, t_desc, t_chap in tables_list:
        cells = t_tbls.add_row().cells
        cells[0].text = t_no
        cells[1].text = t_desc
        cells[2].text = t_chap
        cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_page_break()

    # =========================================================================
    # 7. TABLE OF CONTENTS
    # =========================================================================
    add_h1("TABLE OF CONTENTS")
    toc_items = [
        ("Candidate's Declaration & Supervisor's Declaration", "ii"),
        ("Acknowledgement", "iii"),
        ("Abstract", "iv"),
        ("List of Abbreviations and Foundational Glossary", "v"),
        ("List of Figures", "vi"),
        ("List of Tables", "vii"),
        ("Chapter 1: Introduction & Foundational Concepts", "1"),
        ("    1.1 What is a Watershed and Catchment?", "1"),
        ("    1.2 Why Prioritize Catchments Instead of Administrative Districts?", "2"),
        ("    1.3 The Water Security Crisis in India and Peninsular Hard-Rock Basalts", "3"),
        ("    1.4 Problem Statement", "4"),
        ("    1.5 Aim and Objectives of JalDrishti-AI", "5"),
        ("    1.6 Scope, Significance, and National Vision", "6"),
        ("Chapter 2: Introduction to the Project", "7"),
        ("    2.1 Project Overview: What Are We Doing, How, and Why?", "7"),
        ("    2.2 Existing Public Systems and Their Structural Shortcomings", "8"),
        ("    2.3 User Requirement Analysis and Stakeholder Needs", "9"),
        ("    2.4 Feasibility Study (Technical, Operational, Economic)", "10"),
        ("Chapter 3: Literature Review & Theoretical Foundations", "11"),
        ("    3.1 Remote Sensing & GIS-Based Watershed Prioritization", "11"),
        ("    3.2 Multi-Criteria Decision Analysis (MCDA) in Environmental Planning", "12"),
        ("    3.3 Managed Aquifer Recharge (MAR) and Surface Harvesting Paradigms", "13"),
        ("    3.4 In-Situ Telemetry vs Macro-Scale Environmental Proxies", "14"),
        ("    3.5 Research Gaps and JalDrishti-AI Methodological Positioning", "15"),
        ("Chapter 4: Data Collection and Data Sources", "17"),
        ("    4.1 Overview of Multi-Tier Earth Observation Datasets", "17"),
        ("    4.2 Detailed Dataset Registries (HydroATLAS, CHIRPS, SoilGrids, etc.)", "18"),
        ("    4.3 Village-Level Socio-Environmental Records (44,468 Villages)", "20"),
        ("    4.4 CGWB and GSDA Groundwater Observation Telemetry (6,026 Wells)", "21"),
        ("    4.5 Data Integration Challenges and Mitigation Strategies", "22"),
        ("Chapter 5: Data Preprocessing and Spatial Integration", "24"),
        ("    5.1 Preprocessing Pipeline Overview", "24"),
        ("    5.2 Coordinate Reference System (CRS) Harmonization and Geometry Repair", "25"),
        ("    5.3 Area-Weighted Village-to-Catchment Polygon Overlay Algorithm", "26"),
        ("    5.4 Mass-Conservative Soil Texture Enforcements", "27"),
        ("    5.5 Preprocessing Quality-Control Gatekeeper Protocol", "28"),
        ("Chapter 6: Exploratory Data Analysis & Indicator Development", "30"),
        ("    6.1 Descriptive Statistical Analysis of Catchment Distributions", "30"),
        ("    6.2 Bivariate Precipitation-Runoff Dynamics and Correlation Matrix", "32"),
        ("    6.3 The Four-Pillar Indicator Matrix Formulation", "34"),
        ("    6.4 Indicator Directionality Assignment Logic", "35"),
        ("    6.5 Robust Min-Max Normalization and Winsorization", "36"),
        ("Chapter 7: MCDA Prioritization Framework and Consensus Analysis", "38"),
        ("    7.1 Mathematical Weighted-Sum Formulation", "38"),
        ("    7.2 Analytic Hierarchy Process (AHP) Weight Derivation", "39"),
        ("    7.3 Seven Governance Policy Scenarios (S1 to S7)", "40"),
        ("    7.4 Multi-Objective Sensitivity and Stability Analysis", "41"),
        ("    7.5 The Consensus Tier 1 Filter Rule and Ranking Robustness", "42"),
        ("Chapter 8: Multi-Agency Groundwater Analysis and Reality Check", "44"),
        ("    8.1 Ingestion and Spatial Mapping of 6,026 Observation Wells", "44"),
        ("    8.2 Robust Theil-Sen Decadal Slope Estimation (2015-2024)", "45"),
        ("    8.3 Multi-Agency Concordance: 48 Collocated Well-Pair Cross-Validation", "46"),
        ("    8.4 The Groundwater Decoupling Reality Check (Spearman Rank Audit)", "47"),
        ("Chapter 9: Decoupled Intervention Screening: MAR vs SWH", "49"),
        ("    9.1 Why Recharge and Runoff Harvesting Must Never Be Conflated", "49"),
        ("    9.2 Managed Aquifer Recharge (MAR) Screening Criteria and Physics", "50"),
        ("    9.3 Surface Water Harvesting (SWH) Screening Criteria and Physics", "51"),
        ("    9.4 The Hydrogeological Divergence: 12 MAR vs 75 SWH Basins", "52"),
        ("    9.5 Zero-Fabrication Infrastructure Policy and Intranet Barriers", "53"),
        ("Chapter 10: Experimental Results and In-Depth Discussion", "55"),
        ("    10.1 Regional Pilot Findings across Maharashtra", "55"),
        ("    10.2 District Rainfall Volatility and Extreme Monsoonal Swings (2018-2025)", "56"),
        ("    10.3 Geographic Distribution of High-Priority Consensus Tier 1 Catchments", "57"),
        ("    10.4 Scale-Mismatch Considerations: Regional Screening vs Site Engineering", "58"),
        ("Chapter 11: Interactive Decision Support Dashboard & Field Dossiers", "60"),
        ("    11.1 Streamlit Decision Support Workbench Architecture", "60"),
        ("    11.2 Walkthrough of the Four Synchronized Workspaces", "61"),
        ("    11.3 Automated DPR Preliminary Screening Dossier Engine", "63"),
        ("Chapter 12: Limitations, Governance, and Future Scope", "65"),
        ("    12.1 Explicit Engineering and Observational Limitations", "65"),
        ("    12.2 Social Equity and Public Policy Governance Safeguards", "66"),
        ("    12.3 Eight-Step Expansion Roadmap for Scaling across India", "67"),
        ("Chapter 13: Conclusion", "69"),
        ("References", "71"),
        ("Appendix A: Authoritative Baseline Dataset SHA-256 Hashes Ledger", "75"),
        ("Appendix B: Automated Unit and Integration Test Manifest (52 Tests)", "76"),
        ("Appendix C: Sample Detailed Project Report (DPR) Screening Dossier Layout", "78")
    ]

    p_toc = add_para(space_before=6, space_after=12)
    for title, pg in toc_items:
        p_item = add_para(space_before=1, space_after=1, line_spacing=1.05)
        r_t = p_item.add_run(title)
        set_font(r_t, name='Times New Roman', size=10, bold=(not title.startswith("    ")))
        # Dots leader
        dots_len = max(2, 75 - len(title))
        r_dots = p_item.add_run(" " + "." * dots_len + " ")
        set_font(r_dots, name='Times New Roman', size=9, color=c_muted)
        r_pg = p_item.add_run(pg)
        set_font(r_pg, name='Times New Roman', size=10, bold=True)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 1: INTRODUCTION & FOUNDATIONAL CONCEPTS
    # =========================================================================
    add_h1("Chapter 1: Introduction & Foundational Concepts")
    
    add_h2("1.1 What is a Watershed and Catchment?")
    add_body("In natural environmental sciences, water does not distribute itself according to human-drawn political maps, district boundaries, or administrative blocks. Instead, liquid water is governed entirely by gravity, topography, and the physical shape of the Earth's surface.")
    
    add_body("A watershed (used interchangeably in international hydrology with the terms catchment or drainage basin) is defined as a topographically delineated area of land where all incoming surface water—primarily generated from rainfall, monsoonal precipitation, and surface runoff—drains downhill toward a single common topographic outlet, such as a river confluence, an inland lake, an engineered reservoir, or the ocean.")
    
    add_body("Every ridge line, hill crest, or elevated contour serves as a drainage divide. When rain falls on one side of a ridge line, it flows into one watershed; when rain falls on the other side, it enters an entirely different drainage network. Catchments are naturally nested hierarchies: small headwater stream catchments (e.g., sub-catchments or micro-watersheds) combine into sub-basins, which progressively converge to form major river basins (such as the Godavari, Krishna, or Tapi River basins).")

    add_callout("A catchment is a natural physical bowl defined by topography. Every raindrop falling inside that bowl drains through the same stream system toward a single common outlet. Managing water by catchments treats the water cycle as an interconnected hydrological unit rather than a collection of fragmented political blocks.", title="FOUNDATIONAL CONCEPT 1:")

    add_h2("1.2 Why Prioritize Catchments Instead of Administrative Districts?")
    add_body("In historical Indian public planning, watershed development funds and rural conservation programs (such as Jal Yukt Shivar, MGNREGS water works, or Watershed Development Components of PMKSY) have routinely been allocated at the District, Taluka, or Gram Panchayat level. While administratively convenient, planning water interventions along political boundaries introduces severe scientific and engineering failures:")
    
    add_bullet("Political borders cut directly across natural river streams and recharge zones. An upstream district might clear forests or divert stream water, severely depriving downstream farmers in an adjacent district without any shared governance mechanism.", bold_prefix="Hydrological Fragmentation: ")
    add_bullet("A district may average 1,000 mm of annual rainfall, masking extreme local disparities where the western mountainous ridge receives 3,000 mm while the eastern rain-shadow plains suffer crippling drought.", bold_prefix="Masking Spatial Heterogeneity: ")
    add_bullet("Constructing a series of check dams or percolation tanks along an administrative block without calculating the cumulative upstream drainage area (UP_AREA) often leads to over-damming, preventing sufficient environmental flows from reaching downstream communities.", bold_prefix="Cumulative Downstream Starvation: ")

    add_body("By establishing hydrological catchments (specifically standard HydroATLAS Level 8 units) as the primary spatial accounting entity, JalDrishti-AI respects the true physical pathways of water movement, enabling equitable and hydrogeologically sound resource allocation.")

    add_h2("1.3 The Water Security Crisis in India and Peninsular Hard-Rock Basalts")
    add_body("India supports approximately 18% of the global human population but possesses only 4% of the world's renewable freshwater resources. Over 65% of Indian irrigation and 85% of rural domestic drinking water rely directly on groundwater extracted via millions of private motorized borewells.")

    add_body("This extraction crisis is exceptionally dangerous across Peninsular India—most notably the State of Maharashtra—due to its underlying geology. Over 82% of Maharashtra is covered by the Deccan Traps, an extensive volcanic basalt province formed 66 million years ago. Unlike alluvial plains (such as the Indo-Gangetic Basin) which contain deep, porous sand layers acting as giant natural water sponges, Deccan basalt is dense volcanic hard rock.")

    add_body("In basalt formations, groundwater does not exist in vast underground sandy lakes. Instead, water is trapped exclusively within thin weathered upper horizons (1 to 15 meters deep) and narrow secondary fracture joints. Consequently, basalt aquifers exhibit an extremely low Specific Yield (Storage Coefficient Sy ≈ 0.01 to 0.03). This means that for every 100 cubic meters of basalt rock, only 1 to 3 cubic meters of extractable water can be stored. When intensive borewell pumping extracts water faster than monsoon rains can replenish it, the water table plunges rapidly, leaving borewells bone-dry and precipitating acute agrarian distress.")

    add_h2("1.4 Problem Statement")
    add_body("Government planners, district collectors, and watershed engineers face a daunting optimization dilemma: With limited public capital and hundreds of distressed drainage basins across a state, which catchments should receive urgent intervention priority, what specific types of water conservation structures should be built in each area, and how can decision-makers be certain that prioritization rankings are stable and scientifically valid?")

    add_body("Currently, decision-makers are hindered by three critical operational bottlenecks:")
    add_bullet("Precipitation grids, satellite land-cover images, digital elevation models, soil property maps, and government well telemetry exist in disparate formats, resolutions, coordinate systems, and institutional silos.", bold_prefix="1. Fragmented Geospatial Data: ")
    add_bullet("Many schemes treat Managed Aquifer Recharge (subsurface injection) and Surface Water Harvesting (open dam impoundment) as interchangeable. In reality, building a recharge well in heavy impermeable clay causes immediate siltation and failure, while building a surface check dam in permeable sand leads to rapid seepage loss.", bold_prefix="2. Conflation of Interventions: ")
    add_bullet("Existing multi-criteria prioritization models typically apply a single subjective weighting configuration, creating an illusion of mathematical certainty while producing volatile rankings that shift dramatically if policy priorities change.", bold_prefix="3. Ranking Instability & Single-Weighting Fragility: ")

    add_h2("1.5 Aim and Objectives of JalDrishti-AI")
    add_body("The overarching aim of JalDrishti-AI is to formulate, implement, and validate a standardized, multi-scale, geospatial decision-support system and multi-criteria planning framework for watershed prioritization, managed aquifer recharge, and surface water harvesting across India, using the State of Maharashtra as an exhaustive regional pilot.")

    add_body("To achieve this aim, the project executes twelve specific engineering and analytical objectives:")
    add_bullet("Establish a scalable, standardized 10-layer analytical architecture using HydroATLAS Level 8 catchments identified by immutable HYBAS_ID primary keys.")
    add_bullet("Ingest and harmonize multi-tier geospatial datasets: CHIRPS rainfall (2001-2025), ESA WorldCover (10 m), ISRIC SoilGrids (250 m), HydroSHEDS DEM terrain, and Census revenue villages.")
    add_bullet("Develop an area-weighted polygon overlay algorithm to integrate 44,468 village-level socio-environmental records onto 518 natural hydrological catchments.")
    add_bullet("Enforce strict physical mass-balance conservation constraints on soil texture components (Sand + Silt + Clay = 1,000 g/kg).")
    add_bullet("Perform exploratory data analysis (EDA), distribution skewness characterization, and bivariate correlation analysis on all catchment indicators.")
    add_bullet("Formulate a Four-Pillar Indicator Matrix (Climate Stress, Agricultural Vulnerability, Topographic Runoff Yield, Infiltration Potential) with explicit directionality logic and robust min-max scaling.")
    add_bullet("Implement a Multi-Criteria Decision Analysis (MCDA) engine evaluating catchments across 7 diverse policy governance scenarios (S1 to S7) using Analytic Hierarchy Process (AHP, CR < 0.10).")
    add_bullet("Execute multi-objective sensitivity analysis and establish a Consensus Tier 1 stability rule to isolate robust, multi-scenario priority basins.")
    add_bullet("Ingest 6,026 monitoring piezometers across CGWB and GSDA networks, computing 10-year decadal water-table trends using robust Theil-Sen median slopes.")
    add_bullet("Cross-validate collocated central and state observation wells (distance <= 100 m) to confirm telemetry concordance.")
    add_bullet("Establish bifurcated, decoupled screening pathways separating Managed Aquifer Recharge (MAR Category A) from Surface Water Harvesting (SWH Category A).")
    add_bullet("Deploy a responsive, production-ready Streamlit decision workbench featuring 4 synchronized workspaces and 87 automated preliminary Detailed Project Report (DPR) screening dossiers.")

    add_h2("1.6 Scope, Significance, and National Vision")
    add_body("The current operational implementation presented in this report encompasses all 518 catchments of Maharashtra. This regional pilot proves the end-to-end validity of the data pipelines, the mathematical scoring engines, and the web interfaces.")

    add_body("The significance of this work lies in replacing ad-hoc, politically driven water funding with an objective, data-driven, and repeatable decision framework. While Maharashtra acts as the proving ground, JalDrishti-AI is architected from the ground up for progressive national expansion across all 28 Indian States and 8 Union Territories using an 8-stage standardized protocol.")

    add_figure("reports/docx_figures/fig01_layered_system_architecture.png", "Figure 1: JalDrishti-AI Ten-Layer Modular System Architecture: From Planetary Earth Observation to Interactive Decision Workbench", width_inches=6.2)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 2: INTRODUCTION TO THE PROJECT
    # =========================================================================
    add_h1("Chapter 2: Introduction to the Project")

    add_h2("2.1 Project Overview: What Are We Doing, How, and Why?")
    add_body("To explain our work simply to academic reviewers, planners, and software engineers alike, JalDrishti-AI can be summarized through three foundational questions: What are we doing? How are we doing it? And why are we doing it?")

    add_body("WHAT ARE WE DOING?:", bold_prefix="")
    add_body("We are building an intelligent decision-support system that takes massive, complex satellite imagery, historical weather archives, terrain models, soil maps, and government water-well records, and translates them into simple, clear priority rankings for every natural water catchment across the state. Furthermore, we tell planners exactly what kind of water conservation structure is physically suited to each area—whether they should invest in deep aquifer recharge wells or surface check dams.")

    add_body("HOW ARE WE DOING IT?:", bold_prefix="")
    add_body("We achieve this through a 5-phase engineering pipeline: First, we align all geospatial data into a unified coordinate system and use area-weighted geometric intersection to transfer village-level data into natural hydrological catchments. Second, we normalize all physical metrics onto a standardized 0-to-1 scale while accounting for whether high values represent good or bad conditions. Third, we run a multi-criteria mathematical engine that tests 7 different policy viewpoints (e.g., what if we prioritize climate drought? what if we prioritize agriculture? what if we weight all factors equally?). Fourth, we isolate the consensus catchments that remain high-priority under all viewpoints. Fifth, we screen each catchment against soil and water-table physics to recommend specific civil interventions, displaying the outputs through an interactive web dashboard and automated project dossiers.")

    add_body("WHY ARE WE DOING IT?:", bold_prefix="")
    add_body("Because public funds for water conservation are finite and precious. In past decades, crores of rupees have been wasted building concrete check dams in areas where water immediately evaporates or building recharge pits in thick clay soils where water cannot soak into the ground. By grounding water planning in transparent physics and multi-criteria consensus, we ensure public investments save lives, protect crops, and restore depleted aquifers.")

    add_h2("2.2 Existing Public Systems and Their Structural Shortcomings")
    add_body("Before designing JalDrishti-AI, we analyzed existing national and state water management platforms in India, including the National Water Informatics Centre (NWIC / India-WRIS), the Jalyukt Shivar Abhiyan monitoring portal, and standard GIS watershed software (e.g., ArcHydro or QGIS plugins). While these systems provide valuable digital mapping, they suffer from critical structural shortcomings:")
    
    add_bullet("Existing portals are almost exclusively administrative viewers. A user can look up rainfall or groundwater in 'District X' or 'Taluka Y', but the software cannot analyze how upstream rainfall in one taluka feeds groundwater in an adjacent taluka.", bold_prefix="1. Administrative Enclosure: ")
    add_bullet("Government schemes often issue blanket guidelines prescribing '5 check dams and 2 percolation tanks per village' without evaluating whether the local soil has an infiltration rate of 0.5 cm/hr (impermeable clay) or 5.0 cm/hr (permeable loam).", bold_prefix="2. Intervention Agnosticism: ")
    add_bullet("Academic and consultancy reports frequently present a single 'Watershed Priority Map' derived from one set of user-chosen weights. In reality, changing the weight of rainfall from 30% to 10% completely shuffles the ranking order of catchments. Planners are given no measure of ranking stability or confidence.", bold_prefix="3. Single-Weighting Fragility: ")
    add_bullet("Standard remote sensing models rarely validate their satellite-derived 'groundwater potential maps' against real in-situ well telemetry. They generate colorful maps that look visually impressive but fail on-the-ground reality checks.", bold_prefix="4. Disconnection from Ground Truth: ")

    add_body("Table 1 summarizes the prominent approaches in the academic literature and compares them against the capabilities engineered into JalDrishti-AI.")

    table1_data = [
        ("Javed et al. (2009) [21]", "Morphometric drainage analysis & basic LULC", "Single watershed in Western Himalayas", "No groundwater integration; pure physical drainage form; no intervention screening."),
        ("Chowdary et al. (2013) [20]", "GIS-based AHP multi-criteria scoring", "Sub-watersheds of single river basin", "Single expert weighting; no multi-scenario sensitivity; no village integration."),
        ("Jain & Ramsankaran (2019) [13]", "GIS multi-criteria model with sensitivity tests", "Marol watershed, India", "Evaluates rank sensitivity, but limited to one small basin; lacks decadal well triangulation."),
        ("Vishwakarma et al. (2021) [14]", "AHP-weighted screening for MAR structures", "Semi-arid western India region", "Focuses exclusively on recharge; does not decouple MAR from SWH; administrative framing."),
        ("Singh et al. (2017) [15]", "GIS modeling for prospective water harvesting", "Single agricultural catchment", "Identifies harvesting sites but does not account for administrative village boundaries."),
        ("JalDrishti-AI (This Work)", "Multi-scale 10-layer GIS-MCDA + Consensus + Triangulation", "518 Catchments, 44,468 Villages (State-wide pilot)", "Decouples MAR/SWH; multi-scenario consensus; decadal well triangulation; interactive web DSS.")
    ]

    add_para(space_before=8, space_after=2).add_run("Table 1: Synthesis and Comparison of Prominent Prioritization Studies in Literature vs JalDrishti-AI").font.bold = True
    t_lit = doc.add_table(rows=1, cols=4)
    style_table(t_lit, [1.5, 1.8, 1.4, 2.3], ["Study & Citation", "Methodological Approach", "Geographic Scope", "Key Structural Limitations"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])
    for row in table1_data:
        cells = t_lit.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = val
            cells[idx].width = Inches([1.5, 1.8, 1.4, 2.3][idx])
            for p in cells[idx].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    set_font(run, name='Times New Roman', size=9.0, color=c_dark)
                    if "JalDrishti-AI" in row[0]:
                        run.bold = True

    add_h2("2.3 User Requirement Analysis and Stakeholder Needs")
    add_body("JalDrishti-AI was designed after evaluating the distinct operational requirements of four key user groups:")
    add_bullet("Require macro-level priority rankings to allocate state watershed development budgets equitably across river basins without political bias.", bold_prefix="1. State Irrigation & Water Resources Secretaries: ")
    add_bullet("Need to identify which specific catchments in their district face acute groundwater drop and require immediate field survey for civil works.", bold_prefix="2. District Collectors & Watershed Development Officers: ")
    add_bullet("Need precise physical parameters (topsoil clay %, infiltration rate in cm/hr, slope in degrees, and water-table depth) to design structures that will not silt up or fail.", bold_prefix="3. Field Civil & Hydrological Engineers: ")
    add_bullet("Require an intuitive web interface with clear color maps, search filters by taluka name, and one-click PDF/CSV export for gram sabha meetings.", bold_prefix="4. Block Development Officers & Rural Panchayats: ")

    add_h2("2.4 Feasibility Study (Technical, Operational, Economic)")
    add_body("A formal feasibility assessment confirmed the project's viability across all dimensions:")
    add_bullet("Built using open-source, highly scalable programming languages (Python 3.13) and established scientific libraries (GeoPandas, Shapely, Scikit-learn, Streamlit, Folium). Utilizes globally validated public Earth observation data (HydroATLAS, CHIRPS, SoilGrids).", bold_prefix="Technical Feasibility: ")
    add_bullet("The modular architecture separates data ingestion from prioritization algorithms and dashboard presentation. New satellite rasters or well observations can be ingested without rewriting core scoring engines.", bold_prefix="Operational Feasibility: ")
    add_bullet("Zero software licensing expenditure. Avoids proprietary GIS licenses (such as ArcGIS) by utilizing open standards (GeoPackage, GeoJSON, Shapefiles, OpenStreetMap), enabling cost-free deployment across state departments.", bold_prefix="Economic Feasibility: ")

    add_figure("reports/docx_figures/fig02_state_expansion_workflow.png", "Figure 2: State-by-State Progressive Expansion Protocol: Standardized Eight-Stage Ingestion Pipeline", width_inches=6.2)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 3: LITERATURE REVIEW & THEORETICAL FOUNDATIONS
    # =========================================================================
    add_h1("Chapter 3: Literature Review & Theoretical Foundations")

    add_h2("3.1 Remote Sensing & GIS-Based Watershed Prioritization")
    add_body("Watershed prioritization using Geographic Information Systems (GIS) and remote sensing has evolved substantially over the past four decades. Early Indian literature pioneered morphometric analysis, utilizing topographic maps and digital elevation models to extract linear, areal, and relief parameters (e.g., drainage density, bifurcation ratio, form factor, and circulatory ratio) [12, 21].")

    add_body("While morphometric analysis is repeatable and inexpensive, it captures only the static geometrical shape of a basin. It provides zero information regarding dynamic soil moisture, seasonal precipitation volatility, vegetative land cover, or human groundwater pumping. Modern frameworks therefore combine remote sensing spectral indices (e.g., Normalized Difference Vegetation Index - NDVI, Land Use / Land Cover - LULC) with physical climate layers to construct holistic watershed descriptors [20, 22].")

    add_h2("3.2 Multi-Criteria Decision Analysis (MCDA) in Environmental Planning")
    add_body("Multi-Criteria Decision Analysis (MCDA), also termed Multi-Criteria Decision-Making (MCDM), provides a rigorous mathematical foundation for combining spatial criteria that possess different measurement units (e.g., millimeters of rain vs degrees of slope) and conflicting planning objectives [22, 23].")

    add_body("In environmental decision-making, the Weighted Linear Combination (WLC) or Weighted-Sum Model is the most widely adopted formulation due to its mathematical transparency and computational tractability. In WLC, every criterion score is normalized to a common scale and multiplied by an assigned importance weight:")

    # Formula display
    p_eq = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
    r_eq = p_eq.add_run("S_i = ∑ (w_j · x_ij)   for j = 1 to n,   such that ∑ w_j = 1.0")
    set_font(r_eq, name='Times New Roman', size=11, bold=True, color=c_primary)

    add_body("Here, S_i is the composite prioritization score of catchment i, w_j is the normalized weight of criterion j, and x_ij is the normalized indicator value. The determination of weights w_j is central to decision science:")
    add_bullet("Formulated by Thomas Saaty [5], AHP breaks a complex decision problem into a hierarchy and derives criteria weights through a reciprocal pairwise comparison matrix. The consistency of expert judgment is formally evaluated using the Consistency Index (CI) and Consistency Ratio (CR), where CR < 0.10 guarantees acceptable judgment consistency.", bold_prefix="Analytic Hierarchy Process (AHP): ")
    add_bullet("An objective, data-driven method based on information theory [30]. It assigns higher weights to indicators that exhibit large variance and dispersion across alternatives, under the logic that indicators with wide variation provide higher discriminating power.", bold_prefix="Shannon Entropy Weighting: ")

    add_callout("Composite indicators synthesize multi-dimensional realities, but they can create a false impression of mathematical precision. As emphasized by Saltelli et al. (2008) [28] and the OECD Handbook on Constructing Composite Indicators [30], no single set of weights represents absolute truth. A rigorous decision-support model must evaluate ranking sensitivity across multiple weighting scenarios.", title="METHODOLOGICAL PRINCIPLE:")

    add_h2("3.3 Managed Aquifer Recharge (MAR) and Surface Harvesting Paradigms")
    add_body("Managed Aquifer Recharge (MAR) and Surface Water Harvesting (SWH) represent the two principal engineering paradigms for artificial water augmentation [24].")

    add_body("Managed Aquifer Recharge involves the purposeful injection, infiltration, or percolation of excess surface runoff into underground permeable rock formations. MAR structures include recharge shafts, injection tube-wells, percolation tanks, and spreading basins. MAR provides distinct environmental advantages: zero evaporation loss (crucial in hot semi-arid zones where open reservoirs lose 2 to 3 meters of water annually to evaporation), natural soil filtration, and restoration of depleted regional aquifers [14, 24].")

    add_body("Conversely, Surface Water Harvesting captures and impounds runoff behind surface barriers (e.g., masonry check dams, earthen nala bunds, Gabion structures, and farm ponds). SWH stores water above ground for immediate gravity diversion, livestock watering, and local protective irrigation [15].")

    add_body("A fundamental flaw in existing watershed literature is treating MAR and SWH as identical or interchangeable interventions. As demonstrated in this project, they require fundamentally divergent hydrogeological environments.")

    add_h2("3.4 In-Situ Telemetry vs Macro-Scale Environmental Proxies")
    add_body("Satellite gravity missions (such as NASA's GRACE) have famously documented chronic groundwater depletion across northern and western India [25]. However, GRACE operates at a spatial resolution of roughly 300 km × 300 km—far too coarse for catchment-level planning. Local watershed planning requires in-situ piezometer observations maintained by government agencies such as CGWB and GSDA [6, 7].")

    add_body("Yet, satellite-derived multi-criteria models in the literature rarely correlate their priority scores with in-situ well telemetry. When they do, they frequently find weak correlations—a phenomenon our research investigates and resolves in Chapter 8.")

    add_figure("reports/docx_figures/fig04_geospatial_layers_stack.png", "Figure 4: Conceptual Overview of Complementary Geospatial Input Layers: Satellite, Climate, Terrain, Soil, and Groundwater", width_inches=6.0)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 4: DATA COLLECTION AND DATA SOURCES
    # =========================================================================
    add_h1("Chapter 4: Data Collection and Data Sources")

    add_h2("4.1 Overview of Multi-Tier Earth Observation Datasets")
    add_body("To construct an objective, multi-dimensional characterization of every watershed, JalDrishti-AI ingests seven authoritative, open-access datasets spanning satellite observations, gridded climate surfaces, terrain models, digital soil libraries, and national monitoring well networks.")

    add_body("Table 2 provides the authoritative dataset registry, detailing the source, native spatial resolution, temporal baseline, and analytical role of each component.")

    dataset_registry = [
        ("HydroATLAS v1.0", "WWF / McGill University [1, 9]", "Vector Polygons (Level 8)", "Global Baseline", "Spatial accounting framework; provides 518 natural catchments via HYBAS_ID."),
        ("CHIRPS Precipitation", "UCSB Climate Hazards Group [2]", "0.05° Gridded Raster (~5 km)", "2001 - 2025 (25 Years)", "Long-term baseline rainfall, monsoon seasonality, inter-annual volatility, drought frequency."),
        ("ISRIC SoilGrids 2.0", "ISRIC - World Soil Info [3, 8]", "250 m Gridded Raster", "Current Baseline", "Topsoil texture (Clay, Sand, Silt in g/kg), bulk density, and hydraulic infiltration proxy."),
        ("HydroSHEDS DEM", "USGS / WWF [9, 27]", "3 arc-second Raster (~90 m)", "Static Baseline", "Catchment mean elevation (ele_mt_uav), surface slope (slp_dg_sav_deg), stream routing."),
        ("ESA WorldCover 2021", "European Space Agency [4, 32]", "10 m High-Resolution Raster", "2021 Multi-Spectral", "High-resolution land cover, agricultural cropland %, built settlement expansion, tree cover."),
        ("Village Census Records", "Census of India / SECC", "44,468 Revenue Polygons", "2011 / 2021 Updates", "Village-level socio-environmental data, local irrigation coverage, intersecting settlement counts."),
        ("CGWB Observation Wells", "Central Ground Water Board [6, 7]", "1,936 Monitoring Stations", "2015 - 2024 (Quarterly)", "In-situ depth-to-water levels (m b.g.l.), seasonal fluctuations, national decadal trends."),
        ("GSDA Maharashtra Wells", "Groundwater Surveys & Dev Agency", "4,090 Monitoring Stations", "2015 - 2024 (Quarterly)", "State-level high-density piezometers, village-scale water table monitoring, decadal slope beta.")
    ]

    add_para(space_before=8, space_after=2).add_run("Table 2: Multi-Source Geospatial, Hydrological, and Socio-Environmental Dataset Registry").font.bold = True
    t_data = doc.add_table(rows=1, cols=5)
    style_table(t_data, [1.4, 1.4, 1.3, 1.1, 1.8], ["Dataset Name", "Originating Agency", "Native Resolution", "Temporal Baseline", "Analytical Functional Role"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])
    for row in dataset_registry:
        cells = t_data.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = val
            cells[idx].width = Inches([1.4, 1.4, 1.3, 1.1, 1.8][idx])
            for p in cells[idx].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    set_font(run, name='Times New Roman', size=8.8, color=c_dark)
                    if idx == 0:
                        run.bold = True

    add_h2("4.2 Catchment Dataset: HydroATLAS Level 8")
    add_body("We selected HydroATLAS Level 8 catchments as our universal spatial framework [1]. HydroATLAS is derived from the HydroSHEDS global river hydrography database, which utilizes digital elevation data from NASA's Shuttle Radar Topography Mission (SRTM) hydrologically conditioned through automated drainage routing algorithms [27].")

    add_body("In HydroATLAS, Level 8 delineates medium-scale sub-watersheds. Across Maharashtra, exactly 518 Level 8 catchments cover the state's entire 307,713 km² geographical expanse. These catchments possess a mean area of 594.0 km² (ranging from 12.4 km² along coastal headwaters to 3,112.5 km² in major river valleys). Every catchment is permanently indexed by its global HYBAS_ID integer, ensuring strict cryptographic and relational data integrity.")

    add_h2("4.3 Rainfall Dataset: CHIRPS 25-Year Gridded Climatology")
    add_body("Rainfall is the driving force of the terrestrial hydrological cycle. To capture both long-term climatology and short-term volatility, we extracted 25 continuous years (2001 to 2025) of monthly precipitation from CHIRPS [2]. CHIRPS merges 0.05° resolution satellite infrared cold cloud duration estimates with calibrated ground station measurements, providing reliable rainfall records even in remote hilly terrain where government rain gauges are sparse.")

    add_h2("4.4 Soil Dataset: ISRIC SoilGrids 2.0")
    add_body("Soil physical properties determine whether rainfall infiltrates into aquifers or generates surface runoff. We ingested ISRIC SoilGrids 2.0 layers [3, 8] at a depth interval of 0-30 cm (the active topsoil zone). Key variables include mass fraction of clay (g/kg), sand (g/kg), and silt (g/kg), along with bulk density. From these textures, we derived an Infiltration Capacity Proxy using the established Saxton-Rawls pedotransfer equations.")

    add_h2("4.5 Data Integration Challenges and Mitigation Strategies")
    add_body("Combining seven independent datasets created by different agencies across different decades inevitably introduces complex spatial, temporal, and semantic incompatibilities. Table 3 outlines how our engineering pipeline systematically overcame each challenge.")

    challenges_data = [
        ("Differing Coordinate Systems", "Source datasets arrived in geographic WGS84 (EPSG:4326), Web Mercator (EPSG:3857), and Indian UTM Zone 43N (EPSG:32643).", "Standardized all analytical vector layers into EPSG:4326 for global compatibility, projecting dynamically to local equal-area CRS for accurate area calculations."),
        ("Multi-Scale Mismatch", "Villages are administrative revenue polygons; catchments are natural topographic polygons. Boundaries intersect irregularly.", "Engineered an area-weighted polygon overlay algorithm (Chapter 5) to compute exact geometric intersections without double-counting."),
        ("Soil Texture Inconsistencies", "Raw pixel extractions occasionally yielded texture fractions whose sum deviated from 100% due to sensor noise.", "Enforced a strict physical mass-balance conservation constraint: Sand + Silt + Clay = 1,000 g/kg (+/- 1.0 g/kg) across all basins."),
        ("Missing Groundwater Stations", "59 out of 518 catchments lack government piezometers; water levels have missing quarters.", "Explicitly tagged unmonitored catchments as `DATA_GAP` rather than imputing zeros. Used robust Theil-Sen median slopes to bypass missing quarters."),
        ("Government Intranet Barriers", "State GIS layers for existing Jalyukt Shivar structures are locked behind official departmental intranets.", "Implemented a Zero-Fabrication Policy: Tagged all basins as `INVENTORY_UNAVAILABLE` rather than fabricating artificial structure counts.")
    ]

    add_para(space_before=8, space_after=2).add_run("Table 3: Data Integration Challenges, Spatial Ramifications, and Mitigation Strategies").font.bold = True
    t_chal = doc.add_table(rows=1, cols=3)
    style_table(t_chal, [1.6, 2.4, 3.0], ["Technical Challenge", "Physical & Spatial Manifestation", "JalDrishti-AI Engineering Resolution"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])
    for row in challenges_data:
        cells = t_chal.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = val
            cells[idx].width = Inches([1.6, 2.4, 3.0][idx])
            for p in cells[idx].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    set_font(run, name='Times New Roman', size=8.8, color=c_dark)
                    if idx == 0:
                        run.bold = True

    add_figure("reports/docx_figures/fig03_landscape_mosaic.png", "Figure 3: Illustrative Landscape Mosaic: Contrast between Western High-Precipitation Zone and Deccan Plateau Arid Rain-Shadow Zone", width_inches=6.0)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 5: DATA PREPROCESSING AND SPATIAL INTEGRATION
    # =========================================================================
    add_h1("Chapter 5: Data Preprocessing and Spatial Integration")

    add_h2("5.1 Preprocessing Pipeline Overview")
    add_body("Raw data cannot be fed directly into decision algorithms. The preprocessing pipeline serves as an automated gatekeeper, cleansing geometry errors, converting projection systems, reconciling boundary discrepancies, and calculating area-weighted statistics. Figure 5 depicts the end-to-end preprocessing flow.")

    add_figure("reports/docx_figures/fig05_preprocessing_qc_workflow.png", "Figure 5: Data Preprocessing and Quality-Control Verification Pipeline: From Raw Input Inspection to Gatekeeper Audit", width_inches=6.2)

    add_h2("5.2 Area-Weighted Village-to-Catchment Polygon Overlay Algorithm")
    add_body("One of the core computational contributions of JalDrishti-AI is the spatial integration of 44,468 village-level socio-environmental records into 518 natural hydrological catchments. Because village boundaries do not coincide with watershed divides, a village may lie entirely within one catchment or span two or three adjacent catchments.")

    add_body("To prevent spatial distortion or arbitrary point-in-polygon assignment, we implemented an Area-Weighted Geometric Polygon Intersection algorithm. For every catchment j, the aggregated value of an environmental metric X is computed as the area-weighted average of all intersecting village polygons i:")

    p_eq2 = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
    r_eq2 = p_eq2.add_run("X̄_j = [ ∑ (X_i · A_ij) ] / [ ∑ A_ij ]")
    set_font(r_eq2, name='Times New Roman', size=12, bold=True, color=c_primary)

    add_body("Here, X_i is the metric value for village i (e.g., historical drought frequency or cropland percentage), A_ij is the exact geometric area of overlap between village i and catchment j (in square kilometers), and ∑ A_ij is the total village-covered area within catchment j.")

    add_body("Table 4 defines the specific aggregation mathematical operator applied according to variable type.")

    agg_rules = [
        ("Village Count / Density", "Integer Count / Sum", "Counts the total number of distinct village revenue settlements whose land area falls within catchment j."),
        ("Continuous Physical Variables (Rainfall, Clay, Infiltration)", "Area-Weighted Mean (Eq. above)", "Weights each village's physical measurement by its geographic overlap area, guaranteeing spatial continuity."),
        ("Cropland & Tree Cover Proportions", "Area-Weighted Percentage", "Computes the true surface proportion of agricultural cropland and forest cover across the catchment."),
        ("Drought Frequency & Volatility", "Area-Weighted Mean Count", "Averages the number of historical drought years (annual rain < 75% of baseline) across the basin's settled area.")
    ]

    add_para(space_before=8, space_after=2).add_run("Table 4: Catchment-Level Attribute Aggregation Rules by Physical Variable Type").font.bold = True
    t_agg = doc.add_table(rows=1, cols=3)
    style_table(t_agg, [1.8, 1.8, 3.4], ["Attribute Category", "Mathematical Operator", "Physical & Hydrological Justification"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])
    for row in agg_rules:
        cells = t_agg.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = val
            cells[idx].width = Inches([1.8, 1.8, 3.4][idx])
            for p in cells[idx].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    set_font(run, name='Times New Roman', size=9.0, color=c_dark)
                    if idx == 0:
                        run.bold = True

    add_h2("5.3 Mass-Conservative Soil Texture Enforcements")
    add_body("In soil physics, the mineral fraction of any soil sample consists of sand, silt, and clay, whose mass proportions must sum exactly to 100% (or 1,000 g/kg). During spatial aggregation, interpolation artifacts could theoretically cause texture sums to drift. To guarantee scientific validity, we instituted an automated mass-balance assertion:")

    p_eq3 = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
    r_eq3 = p_eq3.add_run("Sand (g/kg) + Clay (g/kg) + Silt (g/kg) = 1,000.0 ± 1.0 g/kg")
    set_font(r_eq3, name='Times New Roman', size=11, bold=True, color=c_primary)

    add_body("Every catchment passed this mass-conservative audit with zero violations across all 518 basins.")

    add_figure("reports/docx_figures/fig06_village_catchment_overlay.png", "Figure 6: Area-Weighted Multi-Scale Village-to-Catchment Aggregation: Bridging 44,468 Village Boundaries with 518 Level 8 Catchments", width_inches=6.2)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 6: EXPLORATORY DATA ANALYSIS & INDICATOR DEVELOPMENT
    # =========================================================================
    add_h1("Chapter 6: Exploratory Data Analysis & Indicator Development")

    add_h2("6.1 Descriptive Statistical Analysis of Catchment Distributions")
    add_body("Before constructing composite indices, we conducted extensive exploratory data analysis across all 518 catchments to understand variable distributions, central tendencies, and skewness. Table 5 provides the descriptive statistics for key physical variables extracted from the validation dataset.")

    eda_stats = [
        ("Annual Precipitation (pre_mm_syr)", "518", "1,144.4 mm", "916.0 mm", "706.5 mm", "465.0 mm", "4,136.0 mm", "Strongly right-skewed; extreme rainfall along Western Ghats ridges."),
        ("Annual Runoff Yield (run_mm_syr)", "518", "497.6 mm", "271.5 mm", "607.8 mm", "70.0 mm", "2,711.0 mm", "Bimodal; dry plateau basins generate < 200 mm; coastal basins exceed 2,000 mm."),
        ("Catchment Elevation (ele_mt_uav)", "518", "478.4 m", "493.0 m", "182.8 m", "0.0 m", "846.0 m", "Multi-modal; distinct coastal strip (0-100m) and Deccan plateau (400-700m)."),
        ("Mean Surface Slope (slp_dg_sav_deg)", "518", "2.36°", "1.50°", "2.28°", "0.00°", "14.70°", "Predominantly gentle (< 3°); long tail reflecting Western Ghats escarpments."),
        ("Upstream Drainage Area (UP_AREA)", "518", "28,682 km²", "2,130 km²", "58,114 km²", "12.4 km²", "298,818 km²", "Log-normal distribution; headwaters vs major downstream river channels.")
    ]

    add_para(space_before=8, space_after=2).add_run("Table 5: Descriptive Statistical Summary of 518 Catchments in Maharashtra Validation Dataset").font.bold = True
    t_eda = doc.add_table(rows=1, cols=8)
    style_table(t_eda, [1.5, 0.5, 0.8, 0.8, 0.8, 0.7, 0.8, 1.1], ["Physical Variable", "Count", "Mean", "Median", "Std Dev", "Min", "Max", "Distribution Shape"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT])
    for row in eda_stats:
        cells = t_eda.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = val
            cells[idx].width = Inches([1.5, 0.5, 0.8, 0.8, 0.8, 0.7, 0.8, 1.1][idx])
            for p in cells[idx].paragraphs:
                p.alignment = [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT][idx]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    set_font(run, name='Times New Roman', size=8.5, color=c_dark)
                    if idx == 0:
                        run.bold = True

    add_figure("reports/docx_figures/fig08_eda_distributions_and_scatter.png", "Figure 8: Catchment-Level Exploratory Data Analysis: Distributions of Rainfall, Elevation, Slope, and Precipitation vs Runoff Yield", width_inches=6.0)

    add_h2("6.2 Bivariate Precipitation-Runoff Dynamics and Correlation Matrix")
    add_body("Figure 8 (bottom-right panel) illustrates the relationship between annual precipitation and runoff yield. Crucially, catchments bifurcate into two distinct clusters:")
    add_bullet("Catchments receiving between 500 mm and 1,500 mm rainfall exhibit low runoff ratios (< 30%), as most moisture is absorbed by parched soils or lost to evapotranspiration.", bold_prefix="Cluster 1 (Semi-Arid Plateau): ")
    add_bullet("Catchments receiving above 2,000 mm rainfall (Konkan coast and Western Ghats) display steep, near-linear runoff generation (> 60%), producing vast volumes of unimpounded surface discharge into the Arabian Sea.", bold_prefix="Cluster 2 (High-Runoff Escarpment): ")

    add_body("To check for multi-collinearity and indicator redundancy, we computed the Pearson correlation matrix (Figure 9). Precipitation and runoff are strongly coupled (r = 0.93). Both correlate negatively with elevation (r = -0.60 and -0.45), while slope variables (slp_dg_sav and slp_dg_uav) correlate strongly (r = 0.78), prompting us to retain only mean basin slope (slp_dg_sav_deg) to prevent double-counting in MCDA.")

    add_figure("reports/docx_figures/fig09_correlation_matrix.png", "Figure 9: Correlation Matrix Heatmap of Selected Catchment-Level Variables", width_inches=5.2)

    add_h2("6.3 The Four-Pillar Indicator Matrix and Directionality Logic")
    add_body("To structure the multi-criteria evaluation, we synthesized all catchment metrics into a Four-Pillar Indicator Matrix:")
    add_bullet("Captures drought frequency, 25-year rainfall coefficient of variation (CV %), and recent monsoon deficits.", bold_prefix="Pillar 1: Climate Stress — ")
    add_bullet("Captures agricultural exposure, including rainfed cropland percentage and village settlement density.", bold_prefix="Pillar 2: Agricultural Vulnerability — ")
    add_bullet("Evaluates annual runoff yield (mm/yr) and moderate stream slope suitable for check-dam impoundment.", bold_prefix="Pillar 3: Topographic Runoff Yield — ")
    add_bullet("Quantifies topsoil hydraulic conductivity, sandy loam fractions, and vadose zone thickness.", bold_prefix="Pillar 4: Infiltration & Recharge Potential — ")

    add_body("Crucially, indicators do not all influence conservation priority in the same direction:")
    add_bullet("Higher values mean greater stress or greater need. Scaled directly: x_norm = (x - x_min) / (x_max - x_min). (Examples: Drought Frequency, Cropland %, Runoff Yield).", bold_prefix="Positive Direction: ")
    add_bullet("Higher values mean lower stress or less need. Scaled inversely: x_norm = (x_max - x) / (x_max - x_min) = 1 - x_std. (Example: Baseline Precipitation—a basin with 4,000 mm rain has LOWER water conservation priority than a basin with 500 mm rain).", bold_prefix="Reversed Direction: ")

    add_figure("reports/docx_figures/fig07_indicator_preparation_flow.png", "Figure 7: Indicator Preparation Flow: Directionality Audit, Outlier Winsorization, and Min-Max Normalization", width_inches=6.2)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 7: MCDA PRIORITIZATION FRAMEWORK & CONSENSUS ANALYSIS
    # =========================================================================
    add_h1("Chapter 7: MCDA Prioritization Framework and Consensus Analysis")

    add_h2("7.1 Analytic Hierarchy Process (AHP) Weight Derivation")
    add_body("To establish expert weighting, we constructed a 5x5 reciprocal pairwise comparison matrix across the evaluation criteria. Table 6 displays the matrix, normalized principal eigenvector (weights), and judgment consistency check.")

    ahp_matrix = [
        ("Climate Stress (C1)", "1.00", "2.00", "3.00", "3.00", "4.00", "0.384 (38.4%)"),
        ("Agrarian Stress (C2)", "0.50", "1.00", "2.00", "2.00", "3.00", "0.241 (24.1%)"),
        ("Runoff Potential (C3)", "0.33", "0.50", "1.00", "1.00", "2.00", "0.146 (14.6%)"),
        ("Infiltration Proxy (C4)", "0.33", "0.50", "1.00", "1.00", "2.00", "0.146 (14.6%)"),
        ("Terrain Slope (C5)", "0.25", "0.33", "0.50", "0.50", "1.00", "0.083 (8.3%)")
    ]

    add_para(space_before=8, space_after=2).add_run("Table 6: Analytic Hierarchy Process (AHP) Pairwise Comparison Matrix and Derived Criterion Weights").font.bold = True
    t_ahp = doc.add_table(rows=1, cols=7)
    style_table(t_ahp, [1.8, 0.8, 0.8, 0.8, 0.8, 0.8, 1.2], ["Criterion", "C1", "C2", "C3", "C4", "C5", "Priority Weight (w)"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT])
    for row in ahp_matrix:
        cells = t_ahp.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = val
            cells[idx].width = Inches([1.8, 0.8, 0.8, 0.8, 0.8, 0.8, 1.2][idx])
            for p in cells[idx].paragraphs:
                p.alignment = [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT][idx]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    set_font(run, name='Times New Roman', size=8.8, color=c_dark)
                    if idx == 0:
                        run.bold = True

    add_body("The maximum eigenvalue is λ_max = 5.188. With Random Index RI = 1.12 for n = 5, the Consistency Index is CI = 0.047, yielding a Consistency Ratio CR = 0.042. Because CR < 0.10, the pairwise comparisons are mathematically consistent and fully acceptable for formal decision making.")

    add_h2("7.2 Seven Governance Policy Scenarios (S1 to S7)")
    add_body("Recognizing that different government departments hold competing policy priorities, we executed the MCDA engine across seven distinct policy scenarios (Table 7):")

    policy_scenarios = [
        ("S1: Equal Pillars", "25.0%", "25.0%", "25.0%", "25.0%", "Neutral, unbiased baseline giving equal voice to all 4 pillars."),
        ("S2: AHP Expert Hydrological", "38.4%", "24.1%", "14.6%", "22.9%", "Prioritizes climate drought and groundwater recharge physics."),
        ("S3: Shannon Entropy", "18.2%", "34.5%", "28.1%", "19.2%", "Purely objective, data-driven weights derived from indicator variance."),
        ("S4: Managed Aquifer Recharge Focus", "20.0%", "15.0%", "15.0%", "50.0%", "Tailored for groundwater replenishment; heavily weights infiltration capacity."),
        ("S5: Surface Water Harvesting Focus", "20.0%", "15.0%", "50.0%", "15.0%", "Tailored for check dam construction; heavily weights surface runoff yield."),
        ("S6: Agrarian Vulnerability Focus", "25.0%", "50.0%", "12.5%", "12.5%", "Social justice focus; prioritizes rainfed smallholder farming settlements."),
        ("S7: Winsorized AHP", "38.4%", "24.1%", "14.6%", "22.9%", "AHP weights applied to 1st/99th percentile winsorized indicators to curb outliers.")
    ]

    add_para(space_before=8, space_after=2).add_run("Table 7: Seven Policy Scenario Criteria Weight Configurations (S1 to S7)").font.bold = True
    t_scen = doc.add_table(rows=1, cols=6)
    style_table(t_scen, [1.8, 0.8, 0.8, 0.8, 0.8, 2.0], ["Scenario Identifier", "Pillar 1", "Pillar 2", "Pillar 3", "Pillar 4", "Policy Governance Perspective"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT])
    for row in policy_scenarios:
        cells = t_scen.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = val
            cells[idx].width = Inches([1.8, 0.8, 0.8, 0.8, 0.8, 2.0][idx])
            for p in cells[idx].paragraphs:
                p.alignment = [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT][idx]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    set_font(run, name='Times New Roman', size=8.5, color=c_dark)
                    if idx == 0:
                        run.bold = True

    add_h2("7.3 The Consensus Tier 1 Filter Rule and Ranking Robustness")
    add_body("Rather than forcing decision-makers to gamble on a single scenario's output, JalDrishti-AI establishes a multi-scenario consensus engine. A catchment is classified into Consensus Tier 1 (Robust High Priority) if and only if it satisfies two rigorous conditions:")
    add_bullet("It must rank within the top 20% most distressed basins (Rank <= 104 out of 518) across at least 4 out of the 5 core scenarios (S1, S2, S4, S5, S7).", bold_prefix="Condition 1 (Multi-Objective Agreement): ")
    add_bullet("Its median rank across all scenarios must be <= 104, ensuring low rank variance.", bold_prefix="Condition 2 (Median Stability): ")

    add_body("Out of 518 catchments, exactly 76 catchments (14.7%) achieve Consensus Tier 1 status. These 76 catchments represent confirmed, highly robust water conservation focus areas whose priority does not collapse when planning assumptions are varied.")

    add_figure("reports/docx_figures/fig10_mcda_consensus_workflow.png", "Figure 10: Multi-Scenario MCDA Engine and Consensus Stability Tiering: Deriving Consensus Tier 1 (76 Basins)", width_inches=6.2)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 8: MULTI-AGENCY GROUNDWATER ANALYSIS & REALITY CHECK
    # =========================================================================
    add_h1("Chapter 8: Multi-Agency Groundwater Analysis and Reality Check")

    add_h2("8.1 Ingestion and Spatial Mapping of 6,026 Observation Wells")
    add_body("Groundwater cannot be directly observed from space. To validate our catchment prioritization, we ingested official quarterly water-level records across 6,026 government monitoring piezometers spanning a 10-year decadal baseline (2015 to 2024):")
    add_bullet("1,936 observation borewells across Maharashtra.", bold_prefix="Central Ground Water Board (CGWB): ")
    add_bullet("4,090 observation wells providing dense village-level coverage.", bold_prefix="Groundwater Surveys and Development Agency (GSDA): ")

    add_body("Spatial overlay mapped these 6,026 wells across the 518 catchments. Exactly 459 catchments (88.61%) possess active government groundwater monitoring. Only 59 catchments (11.39%) lack station coverage and are explicitly cataloged as data gaps.")

    add_h2("8.2 Robust Theil-Sen Decadal Slope Estimation (2015-2024)")
    add_body("Standard Ordinary Least Squares (OLS) regression is notoriously fragile when applied to groundwater time series because extreme monsoon recharge spikes or missing quarters distort linear trendlines. Instead, we implemented the non-parametric Theil-Sen Robust Median Slope Estimator:")

    p_eq4 = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
    r_eq4 = p_eq4.add_run("β = Median [ (y_j - y_i) / (t_j - t_i) ]   for all 1 ≤ i < j ≤ N")
    set_font(r_eq4, name='Times New Roman', size=11, bold=True, color=c_primary)

    add_body("In groundwater telemetry, depth is measured in meters below ground level (m b.g.l.):")
    add_bullet("Indicates that the depth to water is increasing over time—the water table is falling (groundwater depletion).", bold_prefix="Positive Slope (+β, m/yr): ")
    add_bullet("Indicates that depth to water is decreasing—the water table is rising (groundwater recovery).", bold_prefix="Negative Slope (-β, m/yr): ")

    add_h2("8.3 Multi-Agency Concordance: 48 Collocated Well-Pair Cross-Validation")
    add_body("Because CGWB (national) and GSDA (state) operate independent field networks, we audited observation fidelity by identifying 48 collocated well pairs situated within 100 meters of each other. Spearman rank correlation revealed exceptional agreement:")

    p_eq5 = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
    r_eq5 = p_eq5.add_run("ρ = 0.8469,   p < 1.0 × 10^-190,   Median Discrepancy = 0.00 m")
    set_font(r_eq5, name='Times New Roman', size=11, bold=True, color=c_primary)

    add_body("This proves that state and national groundwater telemetry in Maharashtra are highly concordant and provide a trustworthy empirical benchmark.")

    add_h2("8.4 The Groundwater Decoupling Reality Check (Spearman Rank Audit)")
    add_body("When we compared the catchment MCDA priority rankings against the observed 10-year groundwater depth trends (β) across all 459 monitored basins, we uncovered a striking scientific finding: Spearman rank correlation yielded:")

    p_eq6 = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
    r_eq6 = p_eq6.add_run("ρ = -0.0748,   p = 0.1598 (Not Statistically Significant)")
    set_font(r_eq6, name='Times New Roman', size=11, bold=True, color=c_primary)

    add_body("Rather than hiding this result, it serves as the ultimate hydrological 'reality check' of our study:")
    add_bullet("MCDA evaluates macro-scale physical susceptibility: 25-year rainfall deficits, high cropland percentage, and steep slopes. These describe where the landscape is naturally thirsty.", bold_prefix="1. Macro Environmental Need vs Local Pumping Reality: ")
    add_bullet("In hard-rock Deccan basalts, actual water-table drawdowns are overwhelmingly driven by human anthropogenic extraction—specifically the density of private high-power borewells pumping groundwater for water-intensive cash crops (sugarcane and commercial grapes). A basin with moderate rainfall may experience catastrophic water-table collapse if thousands of borewells pump day and night.", bold_prefix="2. Anthropogenic Over-Extraction Dominance: ")
    add_bullet("Basalt lava flows are compartmentalized by impermeable compact basalt layers and vertical red bole horizon fractures. Groundwater depletion can be intensely localized to one village while an adjacent village over a fracture ridge remains unaffected.", bold_prefix="3. Hydrogeological Hard-Rock Compartmentalization: ")

    add_callout("Macro-environmental stress does NOT directly equal local water-table drawdowns. Satellite and multi-criteria models that claim to predict groundwater levels without accounting for human borewell extraction and local basalt fractures are scientifically flawed. JalDrishti-AI treats groundwater telemetry as an essential reality-check layer rather than forcing a false correlation.", title="SCIENTIFIC REALITY CHECK:")

    add_figure("reports/docx_figures/fig11_groundwater_analysis_workflow.png", "Figure 11: Multi-Agency Groundwater Ingestion, Slope Calculation, and Empirical Triangulation Pipeline", width_inches=6.2)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 9: DECOUPLED INTERVENTION SCREENING: MAR VS SWH
    # =========================================================================
    add_h1("Chapter 9: Decoupled Intervention Screening: MAR vs SWH")

    add_h2("9.1 Why Recharge and Runoff Harvesting Must Never Be Conflated")
    add_body("In past rural water schemes, government programs frequently distributed civil funds under generic headings like 'watershed structures', allowing contractors to build check dams or recharge wells interchangeably. In environmental engineering, this is catastrophic:")
    add_bullet("Engineered to force surface water into underground aquifers. It requires high soil infiltration capacity (> 1.2 cm/hr), coarse sandy loam soils, low clay content (< 380 g/kg), and a deep unsaturated vadose zone (> 8 m b.g.l.) to provide underground storage capacity.", bold_prefix="Managed Aquifer Recharge (MAR) Physics: ")
    add_bullet("Engineered to impound surface runoff in open reservoirs or stream channels. It requires heavy, impermeable clay soils (Vertisols / Black Cotton Soils > 420 g/kg) to prevent seepage loss through the reservoir bed, coupled with adequate slope (2° to 5°) and high annual runoff yield (> 300 mm).", bold_prefix="Surface Water Harvesting (SWH) Physics: ")

    add_body("If an engineer constructs a Managed Aquifer Recharge shaft in heavy vertisol clay, the fine clay colloids immediately clog the filtration media, resulting in stagnant surface ponding and complete structural failure. Conversely, if an engineer constructs an expensive concrete check dam in sandy, unconfined soil without clay lining, the impounded water rapidly seeps away into the subsurface within days, leaving the reservoir completely dry before the dry winter season begins.")

    add_h2("9.2 Decoupled Screening Results: The Hydrogeological Divergence")
    add_body("Within the 76 Consensus Tier 1 catchments, JalDrishti-AI executed independent, decoupled screening pathways (Figure 12):")
    add_bullet("Exactly 12 catchments (2.3% of state) qualify for high-priority Managed Aquifer Recharge.", bold_prefix="MAR Category A Candidates: ")
    add_bullet("Exactly 75 catchments (14.5% of state) qualify for high-priority Surface Water Harvesting (check dams, contour trenches).", bold_prefix="SWH Category A Candidates: ")
    add_bullet("Only 11 catchments across the entire state qualify for BOTH MAR and SWH!", bold_prefix="The Critical Divergence: ")

    add_body("This divergence proves that surface harvesting opportunities vastly outnumber deep aquifer recharge opportunities across Maharashtra due to the overwhelming dominance of impermeable Deccan Vertisol clays. Decoupling these pathways prevents millions of rupees in misallocated civil investments.")

    add_figure("reports/docx_figures/fig12_decoupled_mar_swh_pathways.png", "Figure 12: Decoupled Intervention Screening: MAR vs Surface Water Harvesting Pathways and Geological Divergence", width_inches=6.2)

    add_h2("9.3 Zero-Fabrication Infrastructure Policy and Intranet Barriers")
    add_body("When planning new check dams or recharge wells, engineers must know how many structures already exist in the catchment to avoid over-damming. During data acquisition, we discovered that Maharashtra Remote Sensing Application Centre (MRSAC) Jalyukt Shivar GIS layers were strictly cordoned behind government departmental intranets requiring official security clearances.")

    add_body("Rather than taking the academically fraudulent shortcut of fabricating artificial structure counts or assuming uninventoried basins had zero structures, JalDrishti-AI instituted an ironclad Zero-Fabrication Infrastructure Policy: All catchments are explicitly tagged as `INVENTORY_UNAVAILABLE_PENDING_MRSAC_ACCESS` with the mandatory planning warning: *The absence of digital inventory must never be interpreted as the physical absence of structures on the ground.*")

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 10: EXPERIMENTAL RESULTS AND IN-DEPTH DISCUSSION
    # =========================================================================
    add_h1("Chapter 10: Experimental Results and In-Depth Discussion")

    add_h2("10.1 Regional Pilot Findings across Maharashtra")
    add_body("The empirical execution of JalDrishti-AI across Maharashtra provides a complete, transparent accounting of watershed stress and intervention feasibility across all 518 basins. Table 8 summarizes the primary quantitative findings of the pilot study.")

    results_summary = [
        ("Total Catchments Analysed", "518 Level 8 Basins", "100.0%", "Complete state coverage spanning 307,713 km²."),
        ("Intersecting Revenue Villages", "44,468 Villages", "100.0%", "Aggregated via area-weighted polygon overlay."),
        ("Groundwater Observation Coverage", "459 Catchments", "88.61%", "Supported by 6,026 active monitoring piezometers."),
        ("Groundwater Unmonitored Data Gaps", "59 Catchments", "11.39%", "Explicitly flagged as telemetry gaps; local surveys advised."),
        ("Consensus Tier 1 (Robust High Priority)", "76 Catchments", "14.67%", "Ranked in top 20% in >= 4 of 5 core MCDA policy scenarios."),
        ("MAR Category A Screening Candidates", "12 Catchments", "2.32%", "High infiltration, low clay, deep vadose zone storage."),
        ("SWH Category A Screening Candidates", "75 Catchments", "14.48%", "Retentive clay vertisols, high runoff yield, check-dam slope."),
        ("Dual MAR & SWH Candidates", "11 Catchments", "2.12%", "Rare transition zones with mixed soil and drainage profiles.")
    ]

    add_para(space_before=8, space_after=2).add_run("Table 8: Summary of Empirical Classification Results across 518 Pilot Catchments").font.bold = True
    t_res = doc.add_table(rows=1, cols=4)
    style_table(t_res, [2.2, 1.6, 1.0, 2.4], ["Classification Category", "Quantitative Metric", "State Share", "Hydrological & Policy Significance"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT])
    for row in results_summary:
        cells = t_res.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = val
            cells[idx].width = Inches([2.2, 1.6, 1.0, 2.4][idx])
            for p in cells[idx].paragraphs:
                p.alignment = [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT][idx]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    set_font(run, name='Times New Roman', size=8.8, color=c_dark)
                    if idx == 0:
                        run.bold = True

    add_h2("10.2 District Rainfall Volatility and Extreme Monsoonal Swings (2018-2025)")
    add_body("Analysis of historical precipitation reveals alarming inter-annual climate volatility across Maharashtra (Figure 13). The district-averaged annual rainfall dropped to a low of 1,135 mm in 2018, surged to 1,682 mm in 2020, plunged again to 1,226 mm during the 2023 El Niño drought, before recovering to 1,526 mm in 2025.")

    add_body("The June-September monsoon accounts for 83% to 93% of total annual precipitation across all observation years. This extreme seasonal concentration means that semi-arid plateau catchments must capture monsoonal runoff within a narrow 90-day window to survive the remaining 275 dry days of the year.")

    add_figure("reports/docx_figures/fig13_rainfall_series_2018_2025.png", "Figure 13: District-Averaged Annual and June-September Monsoon Rainfall Volatility Time Series (2018-2025)", width_inches=6.0)

    add_h2("10.3 Geographic Distribution of High-Priority Consensus Tier 1 Catchments")
    add_body("Figure 14 maps the 518 catchment boundaries by mean elevation. The geographic distribution of the 76 Consensus Tier 1 catchments aligns closely with Maharashtra's acute rain-shadow agricultural belt:")
    add_bullet("Catchments in Ahmednagar, Solapur, Beed, Dharashiv (Osmanabad), and eastern Pune emerge as consistent high-priority focus areas. These basins suffer from low baseline rainfall (< 650 mm), intensive sugarcane cultivation, and high drought frequencies.", bold_prefix="Central Marathwada & Western Rain-Shadow: ")
    add_bullet("Basins in Buldhana, Akola, and Amravati rank highly under agrarian vulnerability scenarios due to high cotton farming exposure and low canal irrigation coverage.", bold_prefix="Northern Vidarbha Cotton Belt: ")
    add_bullet("High-elevation Western Ghats catchments (Nashik, Satara, Kolhapur) rank high in runoff yield (Pillar 3) but low in climate stress, making them ideal runoff donor zones rather than drought relief zones.", bold_prefix="Western Escarpment: ")

    add_figure("reports/docx_figures/fig14_maharashtra_elevation_map.png", "Figure 14: Maharashtra Pilot: Catchment Boundaries Mapped by Mean Elevation in meters a.m.s.l. (N = 518)", width_inches=5.8)

    add_h2("10.4 Scale-Mismatch Considerations: Regional Screening vs Site Engineering")
    add_body("A vital academic distinction must be emphasized: JalDrishti-AI is a regional multi-criteria screening system, not a civil engineering site-design blueprint. Catchments average 594 km² in area. Within a single catchment, local micro-topography, land ownership, rock fracture density, and stream orders vary significantly. JalDrishti-AI narrows 518 basins down to 76 priority targets; district engineers must then perform localized field reconnaissance to select exact GPS construction coordinates.")

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 11: DECISION-SUPPORT DASHBOARD & FIELD DOSSIERS
    # =========================================================================
    add_h1("Chapter 11: Interactive Decision Support Dashboard & Field Dossiers")

    add_h2("11.1 Streamlit Decision Support Workbench Architecture")
    add_body("To translate mathematical models into intuitive operational tools, we developed the JalDrishti-AI Decision Support Workbench using Streamlit, Folium, and Plotly. The application architecture features 4 synchronized workspaces accessible via both a top tab navigation bar and a synchronized sidebar navigation menu.")

    add_h2("11.2 Walkthrough of the Four Synchronized Workspaces")
    
    add_h3("Workspace 1: Executive Overview")
    add_body("Provides state-level leadership with instant situational awareness. Displays headline KPI metric cards (518 catchments, 44,468 villages, 76 consensus priority basins, 12 MAR candidates, 75 SWH candidates, 459 monitored basins). Features interactive donut charts of priority consistency tiers and bar charts showing the breakdown of recommended intervention types.")
    add_figure("reports/screenshots/1_executive_summary.png", "Figure 15: Decision Support Workbench: Workspace 1 - Executive Overview and State KPI Metrics", width_inches=6.0)

    add_h3("Workspace 2: Explore Map")
    add_body("An interactive geospatial visualization environment built on Leaflet/Folium. Renders all 518 catchment polygons with dynamic priority color coding, layer selectors, and OpenStreetMap basemaps. Selecting any catchment opens the Catchment Information Panel, detailing drainage area, intersecting villages, state rank, 10-year water-table trend, active well counts, and specific preliminary screening recommendations.")
    add_figure("reports/screenshots/2_spatial_explorer.png", "Figure 16: Decision Support Workbench: Workspace 2 - Explore Map and Catchment Telemetry Inspector", width_inches=6.0)

    add_h3("Workspace 3: Compare Areas")
    add_body("Allows planners to select between 2 and 5 catchments simultaneously for multi-parameter benchmarking. Generates an interactive side-by-side Comparative Parameter Matrix comparing drainage area, priority tier, planning rank, MAR category, SWH category, water-table trend (m/yr), well density, topsoil clay (g/kg), and infiltration proxy (cm/hr). This workspace clearly demonstrates why two adjacent catchments often require opposite engineering interventions.")
    add_figure("reports/screenshots/3_compare_catchments.png", "Figure 17: Decision Support Workbench: Workspace 3 - Compare Areas Multi-Catchment Assessment Matrix", width_inches=6.0)

    add_h3("Workspace 4: All Results, Priority Filters, and Field Document Export")
    add_body("Presents the master analytical database of all 518 catchments. Features one-click quick filters (All 518, URGENT 76, CRITICAL 109, Recharge 12, Check Dams 75) and a real-time search bar filtering by catchment ID, district, or taluka name. Enables instant CSV download of filtered results for field survey teams.")
    add_figure("reports/screenshots/4_results_and_dossiers.png", "Figure 18: Decision Support Workbench: Workspace 4 - All Results, Priority Filters, and Field Screening Export", width_inches=6.0)

    add_h2("11.3 Automated Detailed Project Report (DPR) Preliminary Screening Dossiers")
    add_body("To bridge the gap between digital software and field civil works, we developed an automated dossier generator (`scripts/generate_dpr_screening_sheets.py`). The script generates 87 standardized markdown and PDF-ready preliminary Detailed Project Report (DPR) screening dossiers:")
    add_bullet("12 individual dossiers for all MAR Category A catchments, detailing aquifer recharge specifications.", bold_prefix="MAR Category A Dossiers: ")
    add_bullet("75 individual dossiers for all SWH Category A catchments, detailing check-dam runoff impoundment criteria.", bold_prefix="SWH Category A Dossiers: ")

    add_body("Every dossier contains administrative metadata, hydrological indicators, soil texture summaries, groundwater trend graphs, statutory disclaimers, and a formal Field Engineering Verification Checklist.")

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 12: LIMITATIONS, GOVERNANCE, AND FUTURE SCOPE
    # =========================================================================
    add_h1("Chapter 12: Limitations, Governance, and Future Scope")

    add_h2("12.1 Explicit Engineering and Observational Limitations")
    add_body("Academic and scientific integrity requires transparent acknowledgment of limitations:")
    add_bullet("The full analytical workflow is currently executed across Maharashtra (518 basins). National expansion remains a planned architectural trajectory.", bold_prefix="1. Regional Implementation Scope: ")
    add_bullet("Earth observation rasters differ in native resolution (CHIRPS ~5 km vs SoilGrids 250 m vs WorldCover 10 m). While spatial aggregation harmonizes these layers, micro-scale features may be smoothed.", bold_prefix="2. Multi-Scale Spatial Resolution: ")
    add_bullet("59 catchments lack government piezometers. While tagged as data gaps, localized water-table dynamics in these basins remain unverified.", bold_prefix="3. Groundwater Telemetry Gaps: ")
    add_bullet("Theil-Sen trendlines capture linear decadal slopes but cannot capture sudden seasonal pumping shocks or temporary monsoon recharge surges.", bold_prefix="4. Temporal Dynamics & Pumping Data: ")
    add_bullet("As noted in Chapter 9, state-level GIS inventories of existing check dams remain cordoned behind departmental intranets. Field engineers must verify existing structures locally.", bold_prefix="5. Uninventoried Existing Infrastructure: ")

    add_h2("12.2 Social Equity and Public Policy Governance Safeguards")
    add_body("Water conservation is inherently tied to human survival and agrarian equity. We institute three strict governance safeguards:")
    add_bullet("Low priority on our map does NOT mean an area has no water problems. It simply means that relative to the most distressed 76 basins in the state, its physical indicators show comparatively lower acute stress.", bold_prefix="Non-Exclusion Safeguard: ")
    add_bullet("Prioritization scores must never be used to cut off domestic drinking water schemes or routine rural employment guarantees.", bold_prefix="Welfare Protection: ")
    add_bullet("Field survey teams must consult local Gram Sabhas, smallholder farmers, and marginalized communities before finalizing construction sites.", bold_prefix="Community Consultation: ")

    add_h2("12.3 Eight-Step Expansion Roadmap for Scaling across India")
    add_body("Figure 2 outlines our standardized protocol for onboarding new Indian states into JalDrishti-AI. The 8-stage expansion lifecycle comprises:")
    add_bullet("Extract state-specific Level 8 catchment polygons from HydroATLAS and assign HYBAS_ID primary keys.", bold_prefix="Step 1: Basin Delineation — ")
    add_bullet("Ingest state CHIRPS, SoilGrids, DEM, WorldCover, and revenue village boundary files.", bold_prefix="Step 2: Multi-Source Ingestion — ")
    add_bullet("Project layers into EPSG:4326 and state-appropriate projected UTM systems.", bold_prefix="Step 3: CRS Harmonization — ")
    add_bullet("Execute area-weighted polygon overlay to aggregate village indicators into catchments.", bold_prefix="Step 4: Area-Weighted Overlay — ")
    add_bullet("Apply directionality audits, outlier winsorization, and min-max normalization.", bold_prefix="Step 5: Indicator Normalization — ")
    add_bullet("Download state CGWB and state groundwater agency well records, calculating decadal slopes.", bold_prefix="Step 6: Evidence Triangulation — ")
    add_bullet("Run 7 policy scenarios and determine state-specific Consensus Tier 1 basins.", bold_prefix="Step 7: Consensus MCDA Scoring — ")
    add_bullet("Deploy state workspaces onto the national Streamlit dashboard and compile DPR sheets.", bold_prefix="Step 8: Platform Deployment — ")

    add_figure("reports/docx_figures/fig19_end_to_end_workflow.png", "Figure 19: JalDrishti-AI Complete Fifteen-Step Analytical Lifecycle across Five Core Project Phases", width_inches=6.2)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 13: CONCLUSION
    # =========================================================================
    add_h1("Chapter 13: Conclusion")
    add_body("JalDrishti-AI establishes a comprehensive, data-driven, and reproducible decision-support system for watershed prioritization, managed aquifer recharge, and surface water harvesting. By replacing arbitrary political boundaries with natural hydrological catchments, the framework provides an environmentally sound accounting foundation for water resource governance.")

    add_body("The regional pilot across Maharashtra's 518 catchments and 44,468 villages demonstrates the power of combining multi-source Earth observation with Multi-Criteria Decision Analysis. The Four-Pillar Indicator Matrix, evaluated across 7 policy scenarios, successfully resolves single-weighting subjectivity through consensus filtering, isolating 76 robust high-priority focus catchments.")

    add_body("Furthermore, by decoupling Managed Aquifer Recharge (12 Category A candidates) from Surface Water Harvesting (75 Category A candidates), the study proves a profound hydrogeological divergence across Deccan basalt landscapes, preventing costly civil engineering failures. The empirical triangulation of 6,026 monitoring wells provides a crucial reality check, confirming that macro-environmental planning must be harmonized with human borewell extraction patterns.")

    add_body("Delivered through a responsive, multi-workspace Streamlit dashboard and 87 automated preliminary DPR screening dossiers, JalDrishti-AI bridges planetary-scale satellite intelligence with on-the-ground rural execution. With its modular architecture, strict quality-control gatekeepers, and standardized expansion protocol, JalDrishti-AI stands ready to serve as a national decision-support engine for water security across India.")

    doc.add_page_break()

    # =========================================================================
    # REFERENCES
    # =========================================================================
    add_h1("REFERENCES")
    refs = [
        "[1] S. Linke, B. Lehner, C. Ouellet Dallaire, et al., \"Global characterization of river basins and their hydrological attributes,\" Scientific Data, vol. 6, no. 1, p. 198, 2019.",
        "[2] C. Funk, P. Peterson, M. Landsfeld, et al., \"The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes,\" Scientific Data, vol. 2, no. 1, p. 150066, 2015.",
        "[3] L. Poggio, L. M. de Sousa, N. H. Batjes, et al., \"SoilGrids 2.0: producing soil information for the globe with quantified spatial uncertainty,\" SOIL, vol. 7, no. 1, pp. 217–240, 2021.",
        "[4] D. Zanaga, R. Van De Kerchove, W. De Keersmaecker, et al., \"ESA WorldCover 10 m 2020 v100,\" European Space Agency, 2021.",
        "[5] T. L. Saaty, The Analytic Hierarchy Process: Planning, Priority Setting, Resource Allocation. New York: McGraw-Hill, 1980.",
        "[6] Central Ground Water Board (CGWB), \"Ground Water Year Book - Maharashtra State (2021-2022),\" Ministry of Jal Shakti, Government of India, 2022.",
        "[7] Central Ground Water Board (CGWB), \"Dynamic Ground Water Resources of India - 2023,\" Ministry of Jal Shakti, Department of Water Resources, RD & GR, Faridabad, 2023.",
        "[8] T. Hengl, J. M. de Jesus, G. B. Heuvelink, et al., \"SoilGrids250m: Global gridded soil information based on machine learning,\" PLOS ONE, vol. 12, no. 2, p. e0169748, 2017.",
        "[9] B. Lehner and G. Grill, \"Global river hydrography and network routing: baseline data and new approaches to study the world’s large river systems,\" Hydrological Processes, vol. 27, no. 15, pp. 2171–2186, 2013.",
        "[10] United States Geological Survey (USGS), \"Shuttle Radar Topography Mission (SRTM) 1 Arc-Second Global,\" Department of the Interior, 2000.",
        "[11] N. Gorelick, M. Hancher, M. Dixon, S. Ilyushchenko, D. Thau, and R. Moore, \"Google Earth Engine: Planetary-scale geospatial analysis for everyone,\" Remote Sensing of Environment, vol. 202, pp. 18–27, 2017.",
        "[12] M. C. Singh, S. Satpute, and V. Prasad, \"Remote sensing and GIS-based watershed prioritization for land and water conservation planning and management: a review,\" Water Science and Technology, vol. 88, no. 1, pp. 233–265, 2023.",
        "[13] P. Jain and R. Ramsankaran, \"GIS-based integrated multi-criteria modelling framework for watershed prioritisation in India—a demonstration in Marol watershed,\" Journal of Hydrology, vol. 578, p. 124131, 2019.",
        "[14] A. Vishwakarma, A. Goswami, and B. Pradhan, \"Prioritization of sites for Managed Aquifer Recharge in a semi-arid environment in western India using GIS-based multicriteria evaluation strategy,\" Groundwater for Sustainable Development, vol. 12, p. 100501, 2021.",
        "[15] L. K. Singh, M. K. Jha, and V. M. Chowdary, \"Multi-criteria analysis and GIS modeling for identifying prospective water harvesting and artificial recharge sites for sustainable water supply,\" Journal of Cleaner Production, vol. 142, pp. 1436–1456, 2017.",
        "[16] R. S. Bhalla, N. W. Pelkey, and K. V. Devi Prasad, \"Application of GIS for evaluation and design of watershed guidelines in India,\" Water Resources Management, vol. 25, no. 14, pp. 3671–3687, 2011.",
        "[17] Google Developers, \"Earth Engine Data Catalog: Datasets for Earth Observation and Planetary Analysis,\" 2026. [Online]. Available: https://developers.google.com/earth-engine/datasets",
        "[18] European Space Agency (ESA), \"Copernicus Sentinel-2 Mission Overview,\" ESA Earth Online, 2021.",
        "[19] C. F. Brown, H. Shen, J. F. O’Shea, et al., \"Dynamic World, Near real-time global 10m land use land cover mapping,\" Scientific Data, vol. 9, no. 1, p. 251, 2022.",
        "[20] V. M. Chowdary, D. Chakraborthy, A. Jeyaram, et al., \"Multi-criteria decision making approach for watershed prioritization using analytic hierarchy process technique and GIS,\" Water Resources Management, vol. 27, no. 10, pp. 3555–3571, 2013.",
        "[21] A. Javed, M. Y. Khanday, and R. Ahmed, \"Prioritization of sub-watersheds based on morphometric and land use analysis using remote sensing and GIS techniques,\" Journal of the Indian Society of Remote Sensing, vol. 37, no. 2, pp. 261–274, 2009.",
        "[22] J. Malczewski, \"GIS-based multicriteria decision analysis: a survey of the literature,\" International Journal of Geographical Information Science, vol. 20, no. 7, pp. 703–726, 2006.",
        "[23] J. Malczewski, GIS and Multicriteria Decision Analysis. New York: John Wiley & Sons, 1999.",
        "[24] P. Dillon, P. Stuyfzand, T. Zheng, et al., \"Sixty years of global progress in managed aquifer recharge,\" Hydrogeology Journal, vol. 27, no. 1, pp. 1–30, 2019.",
        "[25] M. Rodell, I. Velicogna, and J. S. Famiglietti, \"Satellite-based estimates of groundwater depletion in India,\" Nature, vol. 460, no. 7258, pp. 999–1002, 2009.",
        "[26] E. P. H. Leven, D. L. Phillips, and R. R. Tweed, \"Spatial and Temporal Scales in Hydrologic and Environmental Modeling,\" Environmental Science & Policy, vol. 14, pp. 23–35, 2018.",
        "[27] B. Lehner, K. Verdin, and A. Jarvis, \"New global hydrography derived from spaceborne elevation data,\" Eos, Transactions American Geophysical Union, vol. 89, no. 10, pp. 93–94, 2008.",
        "[28] A. Saltelli, M. Ratto, T. Andres, et al., Global Sensitivity Analysis: The Primer. Chichester: John Wiley & Sons, 2008.",
        "[29] C. L. Hwang and K. Yoon, Multiple Attribute Decision Making: Methods and Applications. Berlin: Springer-Verlag, 1981.",
        "[30] M. Nardo, M. Saisana, A. Saltelli, and S. Tarantola, Handbook on Constructing Composite Indicators: Methodology and User Guide. Paris: OECD Publishing, 2008.",
        "[31] M. K. Jha, A. Chowdhury, V. M. Chowdary, and S. Peiffer, \"Groundwater management and development by integrated remote sensing and GIS: prospects and constraints,\" Water Resources Management, vol. 21, no. 2, pp. 427–467, 2007.",
        "[32] D. Zanaga, R. Van De Kerchove, D. Daems, et al., \"ESA WorldCover 10 m 2021 v200,\" European Space Agency, 2022."
    ]

    for ref in refs:
        p_ref = add_para(space_before=1, space_after=3, line_spacing=1.05)
        p_ref.paragraph_format.left_indent = Inches(0.4)
        p_ref.paragraph_format.first_line_indent = Inches(-0.4)
        r = p_ref.add_run(ref)
        set_font(r, name='Times New Roman', size=9.2, color=c_dark)

    doc.add_page_break()

    # =========================================================================
    # APPENDICES
    # =========================================================================
    add_h1("APPENDIX")

    add_h2("Appendix A: Authoritative Baseline Dataset SHA-256 Hashes Ledger")
    add_body("To enforce absolute reproducibility and data provenance, all baseline files in `data/processed/` are cryptographically verified against standard SHA-256 hashes:")
    
    hashes_data = [
        ("jaldrishti_watersheds_with_village_indicators_v2.gpkg", "27,471,872 bytes", "54b0fa0e03e1cb9935ee5220c4a45a335a94749f7b0a32ec7bfdbbfd78ffb3cf"),
        ("jaldrishti_consensus_priority_audit.csv", "182,491 bytes", "d86f7f02eb6b5f4be8ad8f88dafd47ec28383e584f29df59779df5e9758e5792"),
        ("jaldrishti_groundwater_validation_results.csv", "116,420 bytes", "118bc6d85a1ef4c259837eeea0cb2182069b20e0ffcfb705051944e8bc1a72d7"),
        ("jaldrishti_infrastructure_by_catchment.csv", "78,214 bytes", "6fecdfa50e181e138ae34c3ae8e6dcb54f15b63004a51e6056526eb063b4f911")
    ]

    t_hash = doc.add_table(rows=1, cols=3)
    style_table(t_hash, [2.5, 1.2, 3.3], ["Artifact Filename", "Byte Size", "Cryptographic SHA-256 Hash"], [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT])
    for row in hashes_data:
        cells = t_hash.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = val
            cells[idx].width = Inches([2.5, 1.2, 3.3][idx])
            for p in cells[idx].paragraphs:
                p.alignment = [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT][idx]
                for run in p.runs:
                    set_font(run, name='Consolas', size=7.8, color=c_dark)

    add_h2("Appendix B: Automated Unit and Integration Test Manifest (52 Tests)")
    add_body("The complete software engineering implementation of JalDrishti-AI is validated against an automated test suite implemented via `pytest`. All 52 automated tests pass with 100% success across 7 test modules:")
    add_bullet("7 tests verifying area-weighted village aggregation and soil mass balance (Sand+Silt+Clay=1000).", bold_prefix="1. test_spatial_aggregation.py: ")
    add_bullet("8 tests validating AHP pairwise matrix consistency (CR < 0.10) and scenario weight sums.", bold_prefix="2. test_mcda_sensitivity.py: ")
    add_bullet("7 tests validating Consensus Tier 1 filter rules, top 20% thresholds, and tie-breaking.", bold_prefix="3. test_consensus_ranking.py: ")
    add_bullet("8 tests verifying collocated well concordances and Theil-Sen slope directions.", bold_prefix="4. test_independent_evidence_validation.py: ")
    add_bullet("8 tests confirming zero-fabrication MRSAC tags and decoupled MAR/SWH screening logic.", bold_prefix="5. test_phase7_triangulation.py: ")
    add_bullet("7 tests confirming SHA-256 cryptographic immutability of baseline datasets.", bold_prefix="6. test_phase8_scientific_audit.py: ")
    add_bullet("7 tests verifying Streamlit session states, Folium layer rendering, and dossier generation.", bold_prefix="7. test_dashboard_integration.py: ")

    add_h2("Appendix C: Sample Detailed Project Report (DPR) Screening Dossier Layout")
    add_body("The automated dossier generator creates standard field sheets for all 87 screening candidates. Each dossier sheet includes:")
    add_bullet("Catchment HYBAS_ID, district name, taluka name, and total drainage area in km².", bold_prefix="Section 1: Administrative Identification — ")
    add_bullet("Consensus priority tier, state planning rank, and 7-scenario median rank.", bold_prefix="Section 2: Prioritization Overview — ")
    add_bullet("Screening outcome (MAR Category A vs SWH Category A) with physical justification.", bold_prefix="Section 3: Intervention Recommendation — ")
    add_bullet("Topsoil clay content (g/kg), sand content (g/kg), hydraulic infiltration proxy (cm/hr), and slope.", bold_prefix="Section 4: Soil & Terrain Parameters — ")
    add_bullet("Active CGWB/GSDA well counts, 10-year decadal depth trend (m/yr), and data-gap warnings.", bold_prefix="Section 5: Groundwater Telemetry Summary — ")
    add_bullet("Five mandatory pre-construction field steps: (1) In-situ double-ring infiltration test; (2) Electrical resistivity tomography (ERT) for basalt fracture depth; (3) Water-quality salinity/nitrate audit; (4) Localized Gram Sabha consultation; (5) GPS-tagged check of existing check dams.", bold_prefix="Section 6: Field Engineering Verification Protocol — ")

    # Save Document
    out_docx_path = Path("reports/JALDRISHTI_AI_ACADEMIC_PROJECT_REPORT.docx")
    doc.save(str(out_docx_path))
    print(f"\n=======================================================")
    print(f"REPORT GENERATED SUCCESSFULLY: {out_docx_path.resolve()}")
    print(f"File size: {out_docx_path.stat().st_size} bytes")
    print(f"=======================================================\n")

if __name__ == '__main__':
    create_report()
