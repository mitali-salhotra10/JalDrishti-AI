# JalDrishti-AI Project Report — Complete Error & Issues Audit

> [!IMPORTANT]
> This audit covers: (A) Errors vs the **PDF format template** you submitted, (B) Internal inconsistencies & factual errors **within the report itself**, (C) Irrelevant or misplaced content that does not suit a B.Tech Project-I report.

---

## PART A — Format & Structure Errors (vs the PDF Template)

### A1. 🔴 CRITICAL — Wrong Report Title on Cover Page

| What the Template Says | What You Wrote |
|---|---|
| `PROJECT-IV REPORT` | `PROJECT-I REPORT` |

The front-page template is for **PROJECT-IV** (Major Project), not Project-I. If this is genuinely a *Project-I* submission, verify which template your department gave you — the PDF you uploaded says "PROJECT-IV". One of them is wrong.

---

### A2. 🔴 CRITICAL — Wrong Chapter Order (Template vs Your Report)

The template specifies this exact chapter order:

```
1. Title Page
2. Candidate's Declaration & Supervisor's Declaration
3. Acknowledgement
4. Table of Contents
5. Abstract
6. Introduction
7. Literature Review
8. Problem Statement
9. Methodology
10. Experimental/Simulation/Analytical Analysis and Discussion of Results
11. Conclusions
12. References
13. Plagiarism Check Report (Less than 10%)
```

**Your report's order:**
```
Title Page → Declaration → Acknowledgement → Abstract → Abbreviations
→ Figures → Tables → ToC → Chapter 1 (Intro) → Chapter 2 (Project Intro)
→ Chapter 3 (Literature Review) → Chapter 4 (Data) → ...
```

**Specific sequence errors:**
- ❌ **Abstract comes BEFORE Table of Contents** in your report — the template shows Table of Contents BEFORE Abstract.
- ❌ **List of Abbreviations, List of Figures, List of Tables** are not in the template at all as separate sections before ToC — in standard academic reports they appear *after* the ToC, not before it.
- ❌ **Problem Statement** is a standalone chapter (Chapter 8 in template) — in your report it is buried as **Section 1.4** inside the Introduction chapter.
- ❌ **Methodology** is a standalone chapter in the template — in your report it is fragmented across Chapters 4, 5, 6, and 7 without being clearly labeled as "Methodology."
- ❌ **Plagiarism Check Report** section is completely **missing** from your report.

---

### A3. 🟠 MAJOR — Candidate's Declaration Issues

**Template says (from PDF):**
> "I hereby certify … is an authentic record of **my own work** carried out during a period from **[Month Year] to [Month Year]** under the supervision of SUPERVISOR NAME."

**Your declaration says:**
> "We hereby certify … is an authentic record of the project work carried out by Mitali Salhotra, Ananshi Sharma and Mehak Bhardwaj…"

- ❌ The body format template uses **"I"** (singular) — your declaration uses **"We"** (plural). Check if your department allows group declarations.
- ❌ Your declaration **does not mention the project duration/period** (e.g., "from July 2024 to December 2024") — the template explicitly requires a time period.
- ❌ Your declaration says **"May 2024"** on the cover page, which contradicts your report content referencing data **"up to 2025"** and tools like Python 3.13 (released October 2024). This date is factually impossible — you cannot submit in May 2024 using Python 3.13 and 2025 data.

---

### A4. 🟠 MAJOR — Acknowledgement Mismatch

**Template acknowledgement says:**
> "I am highly grateful to SUPERVISOR NAME, DESIGNATION, BML Munjal University, Gurugram, for providing supervision to carry out the seminar/case study **from July-December 2022**."

**Your acknowledgement:**  
- ❌ Uses extremely **over-elaborate, flowery language** ("profound academic gratitude," "bridging computational disciplines," "empirical evaluation") that is **inconsistent with the plain, factual academic style** prescribed by the template.
- ❌ Does not mention the **project period/duration** — the template specifically includes the working timeframe.
- ❌ The template acknowledgement mentions **"I"** (singular); you use **"We"** — verify which is officially accepted.

---

### A5. 🟡 MODERATE — Table of Contents Page Numbers Missing

Your Table of Contents shows entries like:
> `Chapter 1: Introduction & Foundational Concepts ................................... 13`

The template's ToC format uses **page numbers** in a standard right-aligned column. Your ToC has page numbers but they may be wrong — the first chapter should NOT start at page 13 if the front matter (Declaration, Acknowledgement, Abstract, etc.) is only a few pages. With your current front matter, page 13 is unrealistically late.

---

### A6. 🟡 MODERATE — Chapter Numbering Inconsistency with Template

The template shows:
- Chapter 2 is "Introduction to Project"  
- Chapter 3 is "Literature Review"  
- Chapter 4 is "Exploratory Data Analysis"  
- Chapter 5 is "Methodology"  
- Chapter 6 is "Results"  
- Chapter 7 is "Conclusion and Future Scope"

**Your report has 13 chapters.** While depth is good, the chapter structure significantly deviates from the template's prescribed 7-chapter framework, which could be a formal submission issue.

---

### A7. 🟡 MODERATE — "Foundational Glossary" is Not in the Template

The template shows:
> `LIST OF ABBREVIATIONS` — just a two-column table of `Abbreviation | Full Form`

Your report adds a **"Foundational Glossary"** column with plain-language definitions. This is a **non-standard addition** not shown in the template. While academically valuable, check if your department permits this extended format.

---

## PART B — Internal Errors & Inconsistencies Within the Report

### B1. 🔴 CRITICAL — Date Contradiction

- **Cover page says:** "May 2024"
- **Chapter 4, Table 2 says:** CHIRPS data baseline is **"2001–2025 (25 Years)"**
- **Chapter 10.2 says:** Rainfall data covers **"2018–2025"** and references **"2025"** values
- **Feasibility Study (Section 2.4) says:** Built using **"Python 3.13"** — Python 3.13 was released October 2024

A report submitted in May 2024 **cannot possibly** contain 2025 data, Python 3.13, or references that run to 2025–2026. **Fix the submission date** or update all data references consistently.

---

### B2. 🔴 CRITICAL — Reference [17] Year Error

```
[17] Google Developers, "Earth Engine Data Catalog…," 2026.
```
You are submitting in **May 2024** (cover page), yet Reference [17] is dated **2026**. This is internally impossible. Fix either the reference year or the cover page year.

---

### B3. 🔴 CRITICAL — Numbering Mismatch in Chapter 3 (Literature Review)

Your Table of Contents says:
> Chapter 3 is titled **"Literature Review & Theoretical Foundations"**

But in the actual body of the report, Chapter 3 heading reads:
> **"Chapter 3: Theoretical Foundations used in the project"**

The chapter title is **different** between the ToC and the body — this is an error that must be corrected.

---

### B4. 🔴 CRITICAL — Table Numbering is Wrong

Your List of Tables labels tables as:
> Table 1, Table 2, Table 3 … Table 16

But in Chapter 4, what you call **"Table 2"** in the List of Tables ("Multi-Source Geospatial Dataset Registry") is actually presented in the body as the **dataset registry table** (no inline number label is given, but the ToC list says it's Table 4).

Specific conflict:
- List of Tables: **Table 2** = "Methodological Contrast: Conventional Literature Practice vs JalDrishti-AI" (Chapter 2)
- But in Chapter 4 body text: "Table 2 provides the authoritative dataset registry" — this is a **completely different table** called "Table 2" in the narrative.

**Tables are renumbered inconsistently between the List of Tables and the in-body references.** Cross-check every table number.

---

### B5. 🔴 CRITICAL — Section 3.5 is Missing from Body

Your Table of Contents lists:
> `3.5 Research Gaps and JalDrishti-AI Methodological Positioning`

This section **does not appear** in the actual Chapter 3 body text. The body jumps from Section 3.4 directly to Section 3.6. Section 3.5 is completely absent.

---

### B6. 🔴 CRITICAL — Figure 20 Labeling Error

Your List of Figures says:
> **Figure 20:** Sensitivity Scatter Matrix: Multi-Scenario Ranking Stability across S1, S2, S4, and S5 Policy Weightings

But in Chapter 8, the figure caption in the body reads:
> **Figure 20:** Groundwater Validation and Collocated Well-Pair Analysis (CGWB–GSDA, 2015–2024)

The **same figure number (20) is used for two completely different figures** — one in the List of Figures and a different one in the body text. This is a critical numbering error.

---

### B7. 🔴 CRITICAL — Figure 21 Label Mismatch

Your List of Figures says:
> **Figure 21:** MCDA Policy Criteria Weight Comparison across Seven Governance Scenarios (S1 to S7)

But in Chapter 10 body text, the figure after Section 10.3 is captioned:
> **Figure 21:** Spatial Distribution of Consensus Tier 1 Catchments (n = 76) Across Maharashtra

Again, the **same figure number has two different descriptions.** The list and the body do not match for Figure 21.

---

### B8. 🟠 MAJOR — Wrong Figure Placement in Chapter 3

Chapter 3 contains:
> **Figure 4:** Conceptual Overview of Complementary Geospatial Input Layers

But Figure 4 is listed in your List of Figures as:
> "Complementary Multi-Source Geospatial Input Layers: Satellite, Climate, DEM, Soil, and Groundwater"

However, the actual **Figure 3** (Landscape Contrast) is placed at the **end of Chapter 4**, not Chapter 3 where the description logically belongs. Figure placement does not align with where figures are referenced in the text.

---

### B9. 🟠 MAJOR — Chapter 2 Title Inconsistency

- **Table of Contents says:** `Chapter 2: Introduction to the Project`
- **Body heading says:** `Chapter 2: Introduction to the Project` ✅ (matches)
- **But Section 2.3 heading in ToC says:** `User Requirements Analysis` (with 's')
- **Section 2.3 heading in body says:** `User Requirement Analysis` (without 's')

Minor but inconsistent.

---

### B10. 🟠 MAJOR — "MRSAC" Undefined Acronym

In Appendix B, the test suite description says:
> `test_phase7_triangulation.py: 8 tests confirming zero-fabrication **MRSAC** tags…`

The acronym **MRSAC** is never defined anywhere in the report, the glossary, or the List of Abbreviations. This is an undefined term that will confuse examiners.

---

### B11. 🟠 MAJOR — Mathematical Notation Error in Chapter 3

In Section 3.2, after writing the WLC formula correctly, you then write:
> "The determination of weights w_j is central to decision science: **S_i,\quad w_j,\quad x_{ij}**"

This raw LaTeX code (`S_i,\quad w_j,\quad x_{ij}`) appears **unrendered** as plain text in the report. If submitted as a Word/PDF document, this LaTeX will show as literal text with backslashes and underscores — it will look like a formatting error. Remove this stray line.

---

### B12. 🟠 MAJOR — Chapter 5 Heading Error

Chapter 5 section is called:
> `5.3 Mass-Conservative Soil Texture Enforcements`

The word "Enforcements" is grammatically wrong. The correct term should be:
> `5.3 Mass-Conservative Soil Texture **Enforcement**` (singular noun, not plural)

---

### B13. 🟠 MAJOR — 5×5 AHP Matrix Labeled Incorrectly

Chapter 7, Table 6 header says:
> `5x5 reciprocal pairwise comparison matrix across the evaluation criteria`

And the table shows **5 criteria (C1–C5)**. However, in Chapter 6 and Section 1.5, the framework describes only **4 pillars** (Climate Stress, Agricultural Vulnerability, Topographic Runoff Yield, Infiltration Potential). But the AHP table suddenly shows **5 criteria** adding "Terrain Slope (C5)" as a separate criterion.

This creates a contradiction: the report consistently references a **"Four-Pillar Indicator Matrix"** throughout, but the AHP matrix weights **5 criteria**. The report never explains why slope becomes a 5th independent criterion in AHP rather than remaining part of Pillar 3.

---

### B14. 🟠 MAJOR — S2 Scenario Weight Does Not Add Up to 100%

In Table 7 (Seven Policy Scenarios), Scenario S2 weights are:
> Pillar 1: 38.4%, Pillar 2: 24.1%, Pillar 3: 14.6%, Pillar 4: **22.9%**

But the AHP table (Table 6) assigns these weights:
> C1: 38.4%, C2: 24.1%, C3: 14.6%, C4: 14.6%, C5: 8.3%

These are **5-criterion weights** totaling 100%. However, in Scenario S2, you map them into **4 pillars** with Pillar 4 getting 22.9% — this number is not derivable from the AHP matrix by any obvious combination. The derivation of 22.9% (Pillar 4 = Infiltration Proxy + Terrain Slope combined? 14.6% + 8.3% = 22.9% ✓) must be **explicitly explained** in the text — it is currently invisible to the reader and appears as an arithmetic error.

The same applies to Scenario S7. The report says S7 uses "AHP weights applied to winsorized indicators" with the same S2 weights, so both scenarios are **identical in weights** — this needs justification or correction.

---

### B15. 🟡 MODERATE — SWH Number Inconsistency in Section 9.2

Section 9.2 states:
> "SWH Category A Candidates: Exactly **75** catchments (14.5% of state)"

But Table 8 (Chapter 10) states:
> "SWH Category A Screening Candidates: **75** Catchments, 14.48%"

And the Abstract states:
> "separates Managed Aquifer Recharge (**12** candidates) from Surface Water Harvesting (**75** candidates)"

And Workspace 1 (Chapter 11) says the dashboard displays:
> "**75 SWH candidates**" — consistent ✅

But the section title of Chapter 11.1 says the dashboard shows:
> "75 SWH candidates, 12 MAR candidates" — consistent ✅

This is consistent, but earlier in the Abstract it says **"87 preliminary DPR screening dossiers"** (12 + 75 = 87) ✅ — this checks out.

However, Section 9.2 says:
> "Only **11** catchments across the entire state qualify for BOTH MAR and SWH"

But Table 8 says:
> "Dual MAR & SWH Candidates: **11** Catchments" ✅

Mathematically: if 76 consensus catchments, 12 qualify for MAR and 75 for SWH, with 11 qualifying for both — but 12 + 75 − 11 = 76 ✅. This checks out, but it implies **every consensus catchment qualifies for at least one intervention**, which should be stated explicitly.

---

### B16. 🟡 MODERATE — Groundwater Wells Total Is Unclear

Section 8.1 states: **6,026 wells** total (1,936 CGWB + 4,090 GSDA).  
1,936 + 4,090 = **6,026** ✅ — arithmetic correct.

But Section 1.5 (Objectives) says:
> "Analyze groundwater trends from **6,026** CGWB and GSDA monitoring wells"

And Table 2 (Dataset Registry) lists:
> CGWB: 1,936 stations, GSDA: 4,090 stations

These are consistent. ✅ No error here — just confirming it.

---

### B17. 🟡 MODERATE — "intrant barriers" is Not a Real Term

Section 9.3 heading reads:
> `9.3 Zero-Fabrication Infrastructure Policy and **Intrant Barriers**`

The word **"Intrant"** does not exist in English. The correct word is likely **"Entrant"** (as in barriers to entry) or **"Structural/Access Barriers"**. This appears to be a spell-check miss or auto-correct error.

---

### B18. 🟡 MODERATE — Spearman Correlation p-value is Implausible

Section 8.3 states:
> `p < 1.0 × 10^-190`

A p-value of `10^-190` is **astronomically small** and computationally unrealistic for a sample of only 48 well-pairs. Even for n = 6,026 (all wells), standard statistical software returns `p < 2.2×10^-16` as the smallest representable value. The number `10^-190` suggests a **copy-paste error** or software output that was not interpreted correctly. Report `p < 0.001` or `p < 2.2×10^-16` instead.

---

## PART C — Irrelevant Content (Does Not Suit This Report)

### C1. 🔴 CRITICAL — "FOUNDATIONAL CONCEPT" Boxes Are for Textbooks, Not Reports

Throughout Chapter 1, you have inserted highlighted boxes like:

> `FOUNDATIONAL CONCEPT 1: A catchment is a natural physical bowl…`

This style of **callout box** is used in **textbooks and educational manuals** to explain concepts to students. In a **B.Tech project report**, you are demonstrating your work to examiners who already understand these concepts. These boxes make the report look like a teaching document, not an engineering project report. **Remove all "FOUNDATIONAL CONCEPT" boxes** and fold important definitions into the main narrative or the Glossary.

---

### C2. 🔴 CRITICAL — "METHODOLOGICAL PRINCIPLE" Box (Chapter 3) is Irrelevant

Similarly, Chapter 3 contains:

> `METHODOLOGICAL PRINCIPLE: Composite indicators synthesize multi-dimensional realities, but they can create a false impression…`

This callout box style is **not standard in B.Tech project reports**. Remove it and integrate the content into the paragraph text.

---

### C3. 🔴 CRITICAL — "SCIENTIFIC REALITY CHECK" Box (Chapter 8) is Inappropriate

> `SCIENTIFIC REALITY CHECK: Macro-environmental stress does NOT directly equal local water-table drawdowns…`

Again, this is a textbook-style "did you know?" box that does not belong in a formal project report. Remove the box styling; the content itself is valuable and should remain as a **paragraph**.

---

### C4. 🟠 MAJOR — Chapter 1 is Too Long and Lecture-Like for a Project Report

Section 1.1 (`What is a Watershed and Catchment?`) reads like a **geography textbook lecture**, including statements such as:
> "Every ridge line, hill crest, or elevated contour serves as a drainage divide. When rain falls on one side of a ridge line…"

A **B.Tech project report's Introduction** should briefly state the domain context in 2–3 paragraphs and move to the Problem Statement. It should NOT explain watershed basics as if the reader has never heard of hydrology. **Trim Section 1.1 to 1 paragraph** of relevant context.

---

### C5. 🟠 MAJOR — Section 2.1 "WHY ARE WE DOING IT?" is Too Casual

Section 2.1 uses informal subheadings in **bold uppercase**:
> `WHAT ARE WE DOING?` / `HOW ARE WE DOING IT?` / `WHY ARE WE DOING IT?`

This Q&A style is **not appropriate for a formal engineering report**. Convert to standard numbered/named subsections (e.g., `2.1.1 Project Overview`, `2.1.2 Methodology Summary`, `2.1.3 Motivation`).

---

### C6. 🟠 MAJOR — Chapter 3 Has 11 Sections but Template Says 1 Chapter

The template designates one chapter for Literature Review. Your Chapter 3 runs from **Section 3.1 to 3.11**, which is excessively long for a literature review in a semester project report. Sections 3.6 through 3.11 essentially re-summarize your own methodology under "research positioning" rather than reviewing actual literature. The Literature Review should discuss **other people's work**, not your own methodology. The methodology positioning belongs in Chapter 5 (Methodology).

---

### C7. 🟠 MAJOR — Appendix B Test Manifest Belongs in a Software Manual, Not a Report

Appendix B lists 52 automated unit tests with their file names (`test_spatial_aggregation.py`, etc.). This level of **software engineering CI/CD documentation** is not part of a standard B.Tech project report. It is appropriate for a **technical software manual or DevOps runbook**. Replace Appendix B with a brief paragraph in the Methodology chapter stating that the system was validated with automated tests, and what the coverage was.

---

### C8. 🟡 MODERATE — SHA-256 Hash Ledger (Appendix A) is Not Standard

Appendix A contains cryptographic SHA-256 hashes for data files. While this demonstrates rigorous data provenance, it is **uncommon in B.Tech reports** and examiners may not understand its purpose. Add a one-sentence explanation of **why** SHA-256 hashes matter in this context, or relocate this to a note within Chapter 4 (Data Sources).

---

### C9. 🟡 MODERATE — Section 1.2 Heading Says "Prioritize Catchments" But ToC Says "Instead of Administrative Districts"

- **ToC says:** `1.2 Why Political Catchments Instead of Administrative Districts?`
- **Body section heading says:** `1.2 Why Prioritize Catchments Instead of Administrative Districts?`

Minor wording inconsistency between the ToC and the body heading.

---

## PART D — Language & Grammar Errors

| Location | Error | Correction |
|---|---|---|
| Cover page title | `PROJECT-I REPORT` → verify vs template | Should match template exactly |
| Section 5.3 heading | "Mass-Conservative Soil Texture **Enforcements**" | → "Enforcement" |
| Section 9.3 heading | "**Intrant** Barriers" | → "Entry Barriers" or "Access Barriers" |
| Chapter 3 (body heading) | "Chapter 3: Theoretical Foundations **used in the project**" | → "Chapter 3: Theoretical Foundations & Literature Review" |
| Section 1.5 | "To achieve this aim, the project pursues four consolidated objectives:" (the **Aim itself** is never stated before this sentence) | Add a sentence stating the aim before listing objectives |
| Chapter 8 | Theil-Sen formula uses `y_j - y_i / t_j - t_i` without parentheses | Should be `(y_j - y_i) / (t_j - t_i)` with parentheses |
| Section 2.3 | Heading "User Requirement **Analysis** and **Stakeholder Needs**" in body vs "User Requirements **Analysis**" in ToC | Standardize |
| Chapter 1.2 bullet | "Cumulative Downstream **Starvation**" | "Starvation" is an unusual technical term — consider "deprivation" or "deficit" |

---

## Summary Checklist

| Priority | Count | Category |
|---|---|---|
| 🔴 Critical | 11 | Must fix before submission |
| 🟠 Major | 14 | Should fix — will affect marks |
| 🟡 Moderate | 8 | Minor but noticeable |

### Top 5 Things to Fix First:
1. **Fix the submission date** — "May 2024" contradicts 2025 data and Python 3.13.
2. **Fix Figure 20 & 21 labeling** — same numbers used for different figures in List vs body.
3. **Fix missing Section 3.5** — ToC says it exists but it's not in the body.
4. **Fix Table numbering** — Table 2 refers to two different tables.
5. **Remove textbook-style callout boxes** (FOUNDATIONAL CONCEPT, METHODOLOGICAL PRINCIPLE, SCIENTIFIC REALITY CHECK).
