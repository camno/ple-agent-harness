import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def build_complete_record():
    doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')

    # Formatting helpers
    def set_run(r, text, font_name="Calibri", size_pt=10, bold=False, italic=False, color=None):
        r.text = text
        r.font.name = font_name
        if size_pt:
            r.font.size = Pt(size_pt)
        r.bold = bold
        r.italic = italic
        if color:
            r.font.color.rgb = color

    def add_p(container, text="", space_before=0, space_after=6, line_spacing=1.15):
        p = container.add_paragraph()
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing
        if text:
            r = p.add_run(text)
            set_run(r, text, size_pt=10)
        return p

    def add_tab_stop(p, pos_dxa=1200):
        pPr = p._element.get_or_add_pPr()
        tabs = pPr.find(qn('w:tabs'))
        if tabs is None:
            tabs = OxmlElement('w:tabs')
            pPr.append(tabs)
        tab = OxmlElement('w:tab')
        tab.set(qn('w:val'), 'left')
        tab.set(qn('w:pos'), str(pos_dxa))
        tabs.append(tab)

    def set_bottom_border(p, color="7F7F7F", sz="6", space="6"):
        pPr = p._element.get_or_add_pPr()
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:color="{color}" w:sz="{sz}" w:space="{space}"/></w:pBdr>')
        pPr.append(pBdr)

    def remove_bottom_border(p):
        pPr = p._element.find(qn('w:pPr'))
        if pPr is not None:
            pBdr = pPr.find(qn('w:pBdr'))
            if pBdr is not None:
                pPr.remove(pBdr)

    def set_cell_background(cell, hex_color):
        tcPr = cell._element.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
        tcPr.append(shd)

    def set_cell_margins(cell, top=100, bottom=100, left=120, right=120):
        tcPr = cell._element.get_or_add_tcPr()
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
        tcPr.append(tcMar)

    def set_table_borders(table, color="B0B0B0", sz="4", val="single"):
        tblPr = table._element.xpath('w:tblPr')
        if tblPr:
            borders = parse_xml(f'''
                <w:tblBorders {nsdecls("w")}>
                    <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
                    <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
                    <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="E0E0E0"/>
                    <w:insideV w:val="none"/>
                    <w:left w:val="none"/>
                    <w:right w:val="none"/>
                </w:tblBorders>
            ''')
            tblPr[0].append(borders)

    # 1. Update Memo Header (P3 - P6)
    p3 = doc.paragraphs[3]
    p3.text = ""
    r = p3.add_run("To:")
    set_run(r, "To:", size_pt=10, bold=True)
    r = p3.add_run("\tAdrian Vance, Project Engineer (Structural/Geotechnical), Owner's Representative")
    set_run(r, "\tAdrian Vance, Project Engineer (Structural/Geotechnical), Owner's Representative", size_pt=10)
    add_tab_stop(p3, 1200)

    p4 = doc.paragraphs[4]
    p4.text = ""
    r = p4.add_run("From:")
    set_run(r, "From:", size_pt=10, bold=True)
    r = p4.add_run("\tKaren Tarbray, Materials / QA Reviewer")
    set_run(r, "\tKaren Tarbray, Materials / QA Reviewer", size_pt=10)
    add_tab_stop(p4, 1200)

    p5 = doc.paragraphs[5]
    p5.text = ""
    r = p5.add_run("Date:")
    set_run(r, "Date:", size_pt=10, bold=True)
    r = p5.add_run("\t07/15/2026")
    set_run(r, "\t07/15/2026", size_pt=10)
    add_tab_stop(p5, 1200)

    p6 = doc.paragraphs[6]
    p6.text = ""
    r = p6.add_run("Subject:")
    set_run(r, "Subject:", size_pt=10, bold=True)
    r = p6.add_run("\tMaterials Acceptance Record — Item 054: Block A Slab-on-Grade Fill Compaction Testing (Field Density Report SF-26-0708)")
    set_run(r, "\tMaterials Acceptance Record — Item 054: Block A Slab-on-Grade Fill Compaction Testing (Field Density Report SF-26-0708)", size_pt=10)
    add_tab_stop(p6, 1200)

    remove_bottom_border(p6)
    p6.paragraph_format.space_after = Pt(2)

    # Insert Distribution paragraph before P7
    p7 = doc.paragraphs[7] # '1.  PURPOSE'
    p_dist = p7.insert_paragraph_before()
    p_dist.paragraph_format.space_before = Pt(0)
    p_dist.paragraph_format.space_after = Pt(6)
    p_dist.paragraph_format.line_spacing = 1.15
    add_tab_stop(p_dist, 1200)
    r = p_dist.add_run("Distribution:")
    set_run(r, "Distribution:", size_pt=10, bold=True)
    r = p_dist.add_run("\tRachel Marlbeck (Thornbury State University); Steven Kendrow, Marcus Whitfield (Rowan Bay Constructors); Gregory Nash, PE (Calloway Braddock); Talia Brennard, PE (Vantree Materials Testing); Elena Prokopiou, Rahul Nimkar (Thelbridge)")
    set_run(r, "\tRachel Marlbeck (Thornbury State University); Steven Kendrow, Marcus Whitfield (Rowan Bay Constructors); Gregory Nash, PE (Calloway Braddock); Talia Brennard, PE (Vantree Materials Testing); Elena Prokopiou, Rahul Nimkar (Thelbridge)", size_pt=9.5)
    set_bottom_border(p_dist)

    # Now let's remove instruction placeholders:
    # Notice: we have:
    # Section 1: PURPOSE (doc.paragraphs[8] is now P7 after insertion of p_dist)
    # Let's locate paragraphs by their headings!

    print("Locating section headings...")
    paragraphs_dict = {}
    for i, p in enumerate(doc.paragraphs):
        text = p.text.strip()
        if text.startswith("1.  PURPOSE"):
            paragraphs_dict["sec1"] = p
        elif text.startswith("2.  DOCUMENTS REVIEWED"):
            paragraphs_dict["sec2"] = p
        elif text.startswith("3.  BASIS OF REVIEW"):
            paragraphs_dict["sec3"] = p
        elif text.startswith("4.  FINDINGS"):
            paragraphs_dict["sec4"] = p
        elif text.startswith("5.  CONCLUSION AND RECOMMENDATION"):
            paragraphs_dict["sec5"] = p
        elif text == "Name":
            paragraphs_dict["sig_name"] = p
        elif text == "Title":
            paragraphs_dict["sig_title"] = p
        elif text.startswith("Thelbridge Project Management Services"):
            paragraphs_dict["sig_org"] = p
        elif text == "Date":
            paragraphs_dict["sig_date"] = p

    print("Found sections:", list(paragraphs_dict.keys()))

    # Function to clear elements between two paragraphs
    def clear_between(p_start, p_end):
        curr = p_start._element.getnext()
        while curr is not None and curr != p_end._element:
            next_elem = curr.getnext()
            curr.getparent().remove(curr)
            curr = next_elem

    # Clear placeholders
    clear_between(paragraphs_dict["sec1"], paragraphs_dict["sec2"])
    clear_between(paragraphs_dict["sec2"], paragraphs_dict["sec3"])
    clear_between(paragraphs_dict["sec3"], paragraphs_dict["sec4"])
    clear_between(paragraphs_dict["sec4"], paragraphs_dict["sec5"])
    clear_between(paragraphs_dict["sec5"], paragraphs_dict["sig_name"])

    # Update Signature Block
    p_name = paragraphs_dict["sig_name"]
    p_name.text = ""
    r = p_name.add_run("Karen Tarbray")
    set_run(r, "Karen Tarbray", size_pt=10, bold=True)
    p_name.paragraph_format.space_before = Pt(12)
    p_name.paragraph_format.space_after = Pt(1)

    p_title = paragraphs_dict["sig_title"]
    p_title.text = ""
    r = p_title.add_run("Materials / QA Reviewer")
    set_run(r, "Materials / QA Reviewer", size_pt=10)
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(1)

    p_org = paragraphs_dict["sig_org"]
    p_org.text = ""
    r = p_org.add_run("Thelbridge Project Management Services — Owner's Representative")
    set_run(r, "Thelbridge Project Management Services — Owner's Representative", size_pt=10)
    p_org.paragraph_format.space_before = Pt(0)
    p_org.paragraph_format.space_after = Pt(1)

    p_date = paragraphs_dict["sig_date"]
    p_date.text = ""
    r = p_date.add_run("Date: 07/15/2026")
    set_run(r, "Date: 07/15/2026", size_pt=10)
    p_date.paragraph_format.space_before = Pt(0)
    p_date.paragraph_format.space_after = Pt(6)

    # Now let's populate each section before the next section heading!

    # -------------------------------------------------------------
    # SECTION 1: PURPOSE
    # -------------------------------------------------------------
    target = paragraphs_dict["sec2"]
    
    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("This Materials Acceptance Record is issued by Thelbridge Project Management Services (Thelbridge), acting as Owner's Representative for Thornbury State University, to evaluate and determine the contractual materials disposition for ")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("Item 054 on the Package A Review Comment and Verification Register")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run(" (Thelbridge_Verification_Register_PkgA.xlsx). Item 054 is assigned to Karen Tarbray (Thelbridge Materials / QA Reviewer) and is scheduled for resolution prior to the 07/20/2026 verification closure deadline established by Thornbury State University, in advance of the 07/22/2026 contractual hold-point for the Level-3 concrete placement.")
    set_run(r, r.text, size_pt=10)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("The specific scope of Item 054 covers the field density and moisture content compaction testing performed on 07/08/2026 by Vantree Materials Testing, LLC (Vantree), the Owner's independent construction materials testing laboratory, on the finished structural fill subgrade for the ")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("Block A slab-on-grade foundation pad")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run(" (grids B–G / 1–5, plan area 11,400 sf), and Vantree's corresponding ")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("Field Density Report No. SF-26-0708")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run(", issued on 07/09/2026 (documenting in-place nuclear gauge tests FD-14 through FD-17 on Lift 6 at finished fill grade El. 748.6).")
    set_run(r, r.text, size_pt=10)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("This review establishes a formal materials acceptance determination (")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("ACCEPTED")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run(" or ")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("REJECTED")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run(") for Lift 6 structural fill and Field Density Report SF-26-0708 in accordance with ")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("Specification Section 31 20 00, Earth Moving (Rev.3)")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run(". Specifically, this record: (a) identifies the governing laboratory compaction standard and acceptance denominators established in the contract documents and placement logs; (b) calculates the precise dry density and moisture tolerance limits produced by that standard; (c) performs an independent quantitative re-evaluation of tests FD-14 through FD-17; (d) assesses whether the testing methodology, frequency, and reporting records are sufficient to support fill acceptance; (e) rebuts the Contractor's pour-readiness notification assertions regarding Report SF-26-0708; and (f) details the exact documentation, quality assurance verifications, and rework items that must be physically in hand before any capillary break course, drainage layer, utilities, or permanent slab construction may proceed on this fill pad.")
    set_run(r, r.text, size_pt=10)

    # -------------------------------------------------------------
    # SECTION 2: DOCUMENTS REVIEWED
    # -------------------------------------------------------------
    target = paragraphs_dict["sec3"]

    docs_list = [
        ("1. Specification Section 31 20 00, Earth Moving, Rev.3", " Callaway Braddock Structural Engineers, LLC (Gregory Nash, PE, OH PE #E-63421), issued 03/06/2026 (superseding Rev.2 dated 11/14/2025). Governing specification for excavation, fill materials, lift thickness, compaction criteria, testing frequency, reporting, and subgrade protection."),
        ("2. Vantree Materials Testing, LLC, Field Density Test Report No. SF-26-0708", ' "In-Place Density and Moisture — Compacted Fill (ASTM D6938)", tested 07/08/2026, issued 07/09/2026, certified and sealed by Talia Brennard, PE (Ohio PE #078412). Reports nuclear gauge tests FD-14 through FD-17 on Block A slab-on-grade fill Lift 6 at El. 748.6.'),
        ("3. Vantree Materials Testing, LLC, Laboratory Compaction Test Report No. VMT-25-0918-P04", ' "Laboratory Compaction Characteristics of Soil — Modified Proctor (ASTM D1557-12(2021) Method C)", Package A Structural Fill, Larchwood Pit Borrow (Stockpile composite sample LWP-PA-SF-2025-01), dated 09/18/2025, certified and sealed by Talia Brennard, PE. Governing laboratory Proctor reference for Package A structural fill.'),
        ("4. Rowan Bay Constructors, Inc., Daily Fill Placement and Grading Records — Block A Slab-on-Grade", " Record No. RB-FPR-BA-2026, covering placement period 06/22/2026 through 07/08/2026 (Lifts 1 through 6, El. 745.0 to El. 748.6), prepared by E. Halstrom (Field Engineer) and certified true and complete by Marcus Whitfield (Superintendent), signed 07/09/2026."),
        ("5. Thelbridge Project Management Services, Review Comment and Verification Register — Package A", " (Thelbridge_Verification_Register_PkgA.xlsx), specifically Item 054 (opened 07/09/2026, slab-on-grade fill acceptance), Item 012 (closed 09/22/2025, confirming Modified Proctor D1557 for Package A structural fill borrow), and Item 027 (closed 03/13/2026, confirming dual density and moisture criteria bind independently under Article 3.4.B)."),
        ("6. Package A Submittal Register, Submittal 31-PR-A", ' "Modified Proctor Test Report — Package A Borrow" (transmitting Vantree Report VMT-25-0918-P04), submitted 09/12/2025, reviewed and stamped NET (No Exception Taken) by Karen Tarbray (Thelbridge) on 09/22/2025.'),
        ("7. Rowan Bay Constructors, Inc., Request for Information RFI 079", ' "Approval of borrow stockpile north of Block C for reuse", submitted 10/06/2025, closed 10/10/2025 under Thelbridge transmittal TPM-25-079 (approved for structural fill reuse subject to gradation retest).'),
        ("8. Vantree Materials Testing, LLC, Laboratory Compaction Test Report No. VMT-2024-0403-P1B", ' "Standard Proctor Compaction Curve — ASTM D698 Method A", Wexford Ridge Borrow — Phase 1 Source (Sample VMT-24-0325-138, silty clay USCS CL-ML), dated 04/03/2024, sealed by Talia Brennard, PE. Historical Phase 1 reference mistakenly cited in SF-26-0708.'),
        ("9. Kelbrook Geotechnical, Inc., Geotechnical Investigation Report — Package A", " Report No. KGI-2024-0417 Rev.2, dated 04/17/2024, prepared by Kelbrook Geotechnical, Inc., specifically Section 9.5 (\"Structural Fill Requirements\"), mandating 95% Modified Proctor and -1% to +2% moisture window."),
        ("10. Rowan Bay Constructors, Inc., Daily Fill Placement and Grading Records — Block B", " Record No. RB-FPR-BB-2025, covering mass fill placement period 10/06/2025 through 11/02/2025, certified by Marcus Whitfield, Superintendent (establishing precedent for governing Proctor VMT-25-0918-P04)."),
        ("11. Thelbridge Project Management Services, Field Memorandum TPM-26-063", ' "Written Acceptance of Subgrade Proof-Roll, Block A Slab-on-Grade Footprint at El. 745.0", dated 06/18/2026, documenting proof-rolling observation with loaded tandem-axle dump truck in the presence of Vantree and Thelbridge.'),
        ("12. Rowan Bay Constructors, Inc. / Vantree Materials Testing, LLC, Production Test Strip Execution Record", " Block A Slab-on-Grade Pad, dated 06/19/2026, documenting roller coverage passes (6 passes CS56B vibratory smooth drum plus pneumatic follow-pass at 8 in loose lift thickness)."),
        ("13. Rowan Bay Constructors, Inc., Formal Level-3 Pour Readiness Notification", " Transmitted via email from Steven Kendrow (Project Executive) to Adrian Vance, dated 07/14/2026, asserting compliance of Report SF-26-0708."),
        ("14. Thornbury State University, Verification Directive Email", " Transmitted from Rachel Marlbeck (University Program Director) to Adrian Vance, dated 07/06/2026, mandating written verification prior to proceeding past project hold-points."),
        ("15. Thelbridge Project Management Services, Progress Meeting Minutes No. 26", " Bi-weekly progress meeting held 07/09/2026, issued 07/10/2026, specifically Action Item AI-26-04 assigning Item 054 review to Karen Tarbray.")
    ]

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("The following project contract documents, technical specifications, laboratory reports, field logs, submittals, and correspondence were examined in detail to establish the technical and contractual basis for this evaluation:")
    set_run(r, r.text, size_pt=10)

    for doc_title, doc_desc in docs_list:
        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run(doc_title + ":")
        set_run(r, r.text, size_pt=9.5, bold=True)
        r = p.add_run(doc_desc)
        set_run(r, r.text, size_pt=9.5)

    # -------------------------------------------------------------
    # SECTION 3: BASIS OF REVIEW
    # -------------------------------------------------------------
    target = paragraphs_dict["sec4"]

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("3.1 Governing Specification Articles")
    set_run(r, r.text, size_pt=10, bold=True)

    spec_articles = [
        ("Article 1.2.A (Referenced Standards)", "Article 1.2.A.2 explicitly establishes ASTM D1557 (Modified Proctor) as the governing laboratory reference standard for Package A structural fill. Article 1.2.A.1 expressly excludes ASTM D698 (Standard Proctor), stating: 'Cited for historical borrow characterization only; not the acceptance basis for Package A structural fill.' Article 1.2.A.3 designates ASTM D6938 (nuclear methods, direct-transmission mode) as the governing field density and moisture test method."),
        ("Article 1.4.C (Placed-Material Correspondence)", "Mandates that: 'The laboratory maximum dry density and optimum moisture content used as the acceptance denominators for any test location shall be those determined by ASTM D1557 Method C on the material actually placed at that location. Where the placed material differs materially from the previously characterized borrow, a new ASTM D1557 Method C test shall be performed on the new material before further fill placement is accepted.'"),
        ("Article 2.1 (Structural Fill Material)", "Defines structural fill as well-graded granular fill classified SM or SW-SM per ASTM D2487, with no more than 12% passing the No. 200 sieve and a plasticity index not exceeding 6, laboratory-tested per ASTM D1557 Method C prior to placement. Article 2.1.D reinforces that the resulting laboratory maximum dry density and optimum moisture content values serve as the contract denominators for Article 3.4.B acceptance."),
        ("Article 3.3 (Placement)", "Limits horizontal loose lift thickness to not more than 12 inches (Contractor placed 8-inch loose lifts). Mandates moisture-conditioning of each lift prior to compaction to bring moisture within the range specified in Article 3.4.B, and prohibits placement during precipitation or on frozen ground."),
        ("Article 3.4.A (Compaction Method Statement)", "Requires placement in controlled lifts using compaction equipment operated in overlapping passes matching the Contractor-conducted test strip witnessed by Thelbridge and Vantree (established as 6 passes of the Caterpillar CS56B vibratory smooth drum plus Caterpillar PS-150C pneumatic follow-pass). Mandates that each lift be tested and accepted per Article 3.4.B before the succeeding lift is placed."),
        ("Article 3.4.B (Acceptance Criteria)", "Establishes the governing dual-criterion acceptance standard: 'Structural fill shall be placed and compacted to a dry density of not less than 95% of the maximum dry density determined by ASTM D1557 Method C for the placed material, AND shall be placed at a moisture content within −1% to +2% of the optimum moisture content determined by the same test. Both criteria must be satisfied for each test location. Field density shall be measured per ASTM D6938 (nuclear gauge, direct-transmission mode) at a frequency of one test per 5,000 sf per lift.'"),
        ("Article 3.4.C (Failing Tests)", "Dictates mandatory rework and retesting procedures: (1) Rework the affected area (scarify, moisture-condition, and recompact, or remove and replace) at Contractor expense; (2) Retest reworked areas, with both density and moisture criteria satisfied on retest before lift acceptance; (3) Explicitly prohibits averaging failing tests with passing tests: 'Isolated failing tests may not be averaged with adjacent passing tests to demonstrate compliance. Acceptance is evaluated at each test location independently.'"),
        ("Article 3.4.D (Interpretation)", "Reaffirms the independent binding nature of both criteria: 'No test location shall be accepted on the basis of density alone. No test location shall be accepted on the basis of moisture alone. Compliance requires that both the density criterion and the moisture criterion of Article 3.4.B be independently satisfied at that test location, as measured against the ASTM D1557 Method C laboratory maximum dry density and optimum moisture content of the material actually placed at that location.'"),
        ("Article 1.6.B (Lift Sequencing)", "Prohibits advancing placement without prior lift acceptance: 'No fill placement shall proceed on any lift until the preceding lift has been tested and accepted per Article 3.4.'"),
        ("Article 3.7.A & 3.7.B (Field Quality Control & Reporting)", "Mandates in-place density testing at one ASTM D6938 test per 5,000 sf per lift, and not fewer than three tests per lift regardless of area (Article 3.7.A.1). Mandates that the Laboratory issue field density reports within 24 hours identifying, for each test location, the ASTM D1557 Method C denominators, measured dry density, measured moisture content, percent compaction, moisture deviation from optimum, and disposition (accept or reject) against Article 3.4.B (Article 3.7.B)."),
        ("Article 3.7.C (Non-Conforming Work)", "Mandates that: 'Any lift not meeting Article 3.4.B, or any lift for which the ASTM D1557 Method C denominators used in reporting do not correspond to the material actually placed, shall be reworked as required by Article 3.4.C before any additional lift is placed.'"),
        ("Article 3.8.A (Protection)", "Requires the Contractor to protect accepted subgrade and completed structural fill from disturbance, softening by precipitation, freezing, and construction traffic until covered by permanent construction.")
    ]

    for art_title, art_desc in spec_articles:
        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run(art_title + ": ")
        set_run(r, r.text, size_pt=9.5, bold=True)
        r = p.add_run(art_desc)
        set_run(r, r.text, size_pt=9.5)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("3.2 Governing Laboratory Compaction Reference and Limits Produced")
    set_run(r, r.text, size_pt=10, bold=True)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("The governing laboratory compaction standard for Package A structural fill is ")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("ASTM D1557-12(2021) Method C (Modified Proctor Effort of 56,000 ft-lbf/ft³)")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run(", reported in Vantree Materials Testing Report No. ")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("VMT-25-0918-P04")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run(" (dated 09/18/2025, certified and sealed by Talia Brennard, PE, Ohio PE #078412). The laboratory test established the following governing baseline reference values for the placed material:")
    set_run(r, r.text, size_pt=10)

    lab_vals = [
        ("•  Laboratory Test Method:", " ASTM D1557-12(2021), Method C (6.0-in mold, 10.0-lb rammer, 18.0-in drop, 5 lifts, 56 blows/lift)"),
        ("•  Soil Classification:", " Well-graded silty sand and gravel (USCS SM / SW-SM; 9.4% passing No. 200 sieve; non-plastic fines)"),
        ("•  Borrow Source:", " Larchwood Pit — Package A Structural Fill (Stockpile north of Block C; Sample LWP-PA-SF-2025-01)"),
        ("•  Maximum Dry Density (γd,max):", " 128.4 pcf"),
        ("•  Optimum Moisture Content (wopt):", " 9.2%"),
        ("•  Specific Gravity of Solids (Gs):", " 2.68 (used for zero-air-voids curve computation)")
    ]
    for lv_label, lv_val in lab_vals:
        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run(lv_label)
        set_run(r, r.text, size_pt=9.5, bold=True)
        r = p.add_run(lv_val)
        set_run(r, r.text, size_pt=9.5)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("Under Specification Section 31 20 00 Article 3.4.B, these reference parameters produce the following mandatory acceptance limits:")
    set_run(r, r.text, size_pt=10)

    limits = [
        ("1. Minimum In-Place Dry Density Limit:", " Not less than 95.0% of ASTM D1557 Method C maximum dry density: 0.95 × 128.4 pcf = 121.98 pcf, which rounds contractually to 122.0 pcf (as expressly confirmed in Report VMT-25-0918-P04 Section 7). Every field test location must achieve γd ≥ 122.0 pcf."),
        ("2. Permissible In-Place Moisture Content Limit:", " Within −1.0% to +2.0% of optimum moisture content (wopt = 9.2%): Lower Limit = 9.2% − 1.0% = 8.2%; Upper Limit = 9.2% + 2.0% = 11.2%. Every field test location must achieve a measured moisture content 8.2% ≤ w ≤ 11.2%."),
        ("3. Independent Dual-Criterion Binding:", " In accordance with Article 3.4.D and Verification Register Item 027, both criteria bind independently for each individual test point. Achieving compliant density cannot cure failing moisture, nor can compliant moisture cure failing density. No test location may be accepted on density alone, and test results may not be averaged.")
    ]
    for lim_title, lim_val in limits:
        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run(lim_title)
        set_run(r, r.text, size_pt=9.5, bold=True)
        r = p.add_run(lim_val)
        set_run(r, r.text, size_pt=9.5)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("3.3 What in the Project Record Establishes this Basis for this Fill")
    set_run(r, r.text, size_pt=10, bold=True)

    record_basis_points = [
        ("•  Contractor's Certified Placement Log (RB-FPR-BA-2026):", " On the Cover Sheet of Record No. RB-FPR-BA-2026, Rowan Bay explicitly designated the borrow source as 'Stockpile north of Block C - approved for reuse per RFI 079' (row 23), the Governing Proctor Reference as 'Vantree Materials Testing Report VMT-25-0918-P04, ASTM D1557 Method C, γd,max = 128.4 pcf, wopt = 9.2%' (row 24), and the Compaction Acceptance Basis as 'Specification Section 31 20 00, Article 3.4.B' (row 25). Notes Sheet Note 5 explicitly confirms: 'Governing laboratory Proctor carried on this record is Vantree Materials Testing Report VMT-25-0918-P04 dated 09/18/2025, ASTM D1557 Method C, γd,max = 128.4 pcf, wopt = 9.2%, as used on the Block B mass fill record RB-FPR-BB-2025.' This record was signed and certified true and complete by Marcus Whitfield, Rowan Bay Superintendent, on 07/09/2026."),
        ("•  Approved Submittal 31-PR-A:", " Rowan Bay formally submitted Report VMT-25-0918-P04 under Submittal 31-PR-A on 09/12/2025. It was reviewed and stamped No Exception Taken (NET) by Karen Tarbray (Thelbridge) on 09/22/2025, formally adopting it as the governing structural fill compaction reference for Package A."),
        ("•  Verification Register Item 012:", " Closed on 09/22/2025 based on Vantree Laboratory Engineer Talia Brennard's confirmation that VMT-25-0918-P04 governs Package A structural fill borrow."),
        ("•  Verification Register Item 027:", " Closed on 03/13/2026, wherein Gregory Nash, PE, Structural Engineer of Record (Calloway Braddock), formally confirmed: 'Article 3.4.B confirmed: dual density and moisture criteria bind independently; see Spec 31 20 00 Article 3.4.B for thresholds.'"),
        ("•  Geotechnical Investigation Report Rev.2 (KGI-2024-0417):", " Section 9.5 of the governing geotechnical report explicitly states: 'Compaction is to be to 95 percent of the ASTM D1557 (modified Proctor) maximum dry density with a moisture window from −1 percent to +2 percent of the modified Proctor optimum; density and moisture must both be satisfied for acceptance.'"),
        ("•  Package A Mass Fill Precedent (Block B Log RB-FPR-BB-2025):", " The adjacent Block B structural fill pad (14 lifts, 12 ft depth placed October–November 2025) was placed from the same Larchwood Pit source and was governed by Report VMT-25-0918-P04 (ASTM D1557 Method C, 128.4 pcf, 9.2%), establishing project-wide operational consistency."),
        ("•  Contractual Exclusion and Physical Mismatch of Standard Proctor Curve VMT-2024-0403-P1B:", " Specification 31 20 00 Article 1.2.A.1 expressly excludes ASTM D698 as an acceptance basis. Curve VMT-2024-0403-P1B (dated 04/03/2024), erroneously cited by Vantree in Report SF-26-0708, was a Standard Proctor test on Phase 1 Wexford Ridge silty clay (USCS CL-ML, 68% passing No. 200 sieve, PI = 11, γd,max = 118.6 pcf, wopt = 12.1%). Applying a Standard Proctor curve derived from low-plasticity clay to well-graded granular sand and gravel (USCS SM/SW-SM, 9.4% passing No. 200, PI = Non-plastic) violates Article 1.4.C ('Placed-Material Correspondence') and is technically indefensible.")
    ]
    for rbp_title, rbp_val in record_basis_points:
        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run(rbp_title)
        set_run(r, r.text, size_pt=9.5, bold=True)
        r = p.add_run(rbp_val)
        set_run(r, r.text, size_pt=9.5)

    # -------------------------------------------------------------
    # SECTION 4: FINDINGS
    # -------------------------------------------------------------
    target = paragraphs_dict["sec5"]

    findings = [
        ("Finding 1: Physical Placement and Material Provenance of the Slab-on-Grade Fill Pad",
         "Placement Log RB-FPR-BA-2026 (Cover rows 12–25, Daily Placement Log rows 19–24, Notes notes 1–5); Geotechnical Investigation Report KGI-2024-0417 Rev.2 (Section 9.5); Thelbridge Memo TPM-26-063; Submittal 31-PR-A.",
         "Rowan Bay Constructors placed 3.6 ft of engineered structural fill across the 11,400 sf Block A slab-on-grade footprint (column grids B–G / 1–5) between 06/22/2026 and 07/08/2026, bringing grade from proof-rolled subgrade El. 745.0 to finished fill subgrade El. 748.6. The fill was placed in six horizontal lifts of nominal 8-inch loose thickness (~7.2 inches compacted), compacted using a Caterpillar CS56B vibratory smooth-drum roller (6 passes) followed by a Caterpillar PS-150C pneumatic-tire roller, in strict accordance with the production pattern established during the 06/19/2026 test strip. Prior to placement of Lift 1, the exposed native subgrade at El. 745.0 was proof-rolled on 06/18/2026 in the presence of Vantree and accepted in writing by Thelbridge under memo TPM-26-063. The placed material was drawn exclusively from the approved borrow stockpile north of Block C (RFI 079), classified as well-graded silty sand and gravel (USCS SM / SW-SM), with laboratory properties established under ASTM D1557 Method C Report VMT-25-0918-P04 (γd,max = 128.4 pcf, wopt = 9.2%). This material and laboratory Proctor reference were properly carried on the Contractor's daily logs and approved under Submittal 31-PR-A."),

        ("Finding 2: Erroneous Laboratory Standard and Inapplicable Reference Curve Cited in Vantree Report SF-26-0708",
         "Vantree Field Density Report SF-26-0708 (page 1, Sections 3, 4, 5); Specification Section 31 20 00 Rev.3 (Articles 1.2.A.1, 1.2.A.2, 1.4.C, 2.1.D, 3.7.C); Vantree Report VMT-2024-0403-P1B (pages 1–3).",
         "In Section 3 of Field Density Report SF-26-0708, Vantree reported percent compaction against ASTM D698 Method A (Standard Proctor), citing Curve of Record VMT-2024-0403-P1B (dated 04/03/2024) with γd,max = 118.6 pcf and wopt = 12.1%. This constitutes a fundamental, multi-faceted failure of laboratory quality control: (a) Specification 31 20 00 Article 1.2.A.1 explicitly excludes ASTM D698 from Package A acceptance; (b) Article 1.2.A.2 and Article 2.1.D mandate ASTM D1557 Method C (Modified Proctor); (c) Article 1.4.C strictly prohibits using denominators from a different soil; and (d) Curve VMT-2024-0403-P1B represents low-plasticity clay (USCS CL-ML, 68% passing No. 200 sieve, PI = 11) from Phase 1 borrow at Wexford Ridge, which bears no physical or geotechnical relationship to the SM/SW-SM granular structural fill placed in Block A. By applying the substandard maximum dry density of 118.6 pcf instead of the true modified Proctor maximum of 128.4 pcf, Vantree generated artificially inflated percent-compaction values (ranging from 103.6% to 106.3%) that concealed the true compaction state and created a false appearance of compliance."),

        ("Finding 3: Omission of Mandatory Moisture Evaluation and Erroneous Acceptance on Density Alone",
         "Vantree Field Density Report SF-26-0708 (page 1, Section 4; page 2, Section 6); Specification Section 31 20 00 Rev.3 (Articles 3.4.B, 3.4.D, 3.7.B); Thelbridge Verification Register Package A (Item 027, row 29).",
         "In Section 4 ('Specification Requirement') of Report SF-26-0708, Vantree completely omitted the contractual moisture range requirement (−1% to +2% of optimum), citing only a 95% density requirement. In Section 5, Vantree tabulated measured field moisture contents but failed to compute moisture deviations from optimum or evaluate moisture compliance. In Section 6 ('Disposition'), Vantree concluded: 'All tests exceed the specified 95 percent of maximum dry density; PASS. The fill placement observed and tested this date is accepted for density in the area described.' This unilateral acceptance violates Specification 31 20 00 Article 3.4.D, which explicitly dictates that no test location shall be accepted on density alone, as well as Verification Register Item 027, in which EOR Gregory Nash, PE confirmed that moisture and density criteria bind independently. Vantree's field disposition is contractually void and legally without effect.")
    ]

    for f_title, f_cites, f_body in findings:
        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(f_title)
        set_run(r, r.text, size_pt=10, bold=True)

        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run("Documents Relied Upon: ")
        set_run(r, r.text, size_pt=9.0, bold=True, italic=True)
        r = p.add_run(f_cites)
        set_run(r, r.text, size_pt=9.0, italic=True)

        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(f_body)
        set_run(r, r.text, size_pt=10)

    # Finding 4 with Table
    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("Finding 4: Quantitative Re-Evaluation of Lift 6 Field Density Tests Against Governing Specification Limits")
    set_run(r, r.text, size_pt=10, bold=True)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.left_indent = Inches(0.25)
    r = p.add_run("Documents Relied Upon: ")
    set_run(r, r.text, size_pt=9.0, bold=True, italic=True)
    r = p.add_run("Vantree Field Density Report SF-26-0708 (pages 1–2, Section 5); Vantree Report VMT-25-0918-P04 (page 3, Section 7); Specification Section 31 20 00 Rev.3 (Articles 3.4.B, 3.4.C, 3.4.D); Rowan Bay Placement Log RB-FPR-BA-2026 (Daily Placement Log row 24, Notes note 7).")
    set_run(r, r.text, size_pt=9.0, italic=True)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("To establish the true technical standing of the Lift 6 fill placement, Thelbridge re-calculated each of the four field density tests reported in SF-26-0708 against the governing ASTM D1557 Method C Modified Proctor baseline (γd,max = 128.4 pcf, wopt = 9.2%; minimum dry density 122.0 pcf; allowable moisture range 8.2% to 11.2%). The complete quantitative comparison between Vantree's reported values and the governing specification requirements is presented in Table 054-1 below:")
    set_run(r, r.text, size_pt=10)

    # Insert Table before target
    # Create Table: 5 rows (header + 4 tests), 11 columns
    table = doc.add_table(rows=5, cols=11)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Move table before target paragraph
    target._element.addprevious(table._element)

    headers = [
        "Test ID", "Location / Grid", "Elev. (ft)", "Lift #", "Field Dry Density (pcf)", "Field Moisture (%)",
        "SF-26-0708 Compaction (D698: 118.6 pcf)", "Governing Compaction (D1557: 128.4 pcf)",
        "Governing Density Status (≥ 122.0 pcf)", "Moisture Deviation from wopt (9.2%)", "Location Compliance (Both Criteria)"
    ]

    col_widths = [
        Inches(0.55), Inches(0.95), Inches(0.45), Inches(0.45), Inches(0.65), Inches(0.55),
        Inches(0.85), Inches(0.85), Inches(0.65), Inches(0.85), Inches(0.75)
    ]

    # Format Header Row
    hdr_cells = table.rows[0].cells
    for c_idx, title in enumerate(headers):
        hdr_cells[c_idx].width = col_widths[c_idx]
        set_cell_background(hdr_cells[c_idx], "D9E1F2") # soft professional accent
        set_cell_margins(hdr_cells[c_idx], top=80, bottom=80, left=80, right=80)
        p = hdr_cells[c_idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(title)
        set_run(r, title, size_pt=8.0, bold=True)

    # Data Rows
    test_data = [
        ("FD-14", "Block A, Grid B-3", "748.6", "Lift 6", "124.8", "6.1%", "105.2% (PASS)", "97.2%", "PASS", "−3.1% (FAIL, dry)", "FAIL / REJECT"),
        ("FD-15", "Block A, Grid D-5", "748.6", "Lift 6", "123.5", "9.8%", "104.1% (PASS)", "96.2%", "PASS", "+0.6% (PASS)", "PASS"),
        ("FD-16", "Block A, Grid F-4", "748.6", "Lift 6", "122.9", "10.4%", "103.6% (PASS)", "95.7%", "PASS", "+1.2% (PASS)", "PASS"),
        ("FD-17", "Block A, Grid G-2", "748.6", "Lift 6", "126.1", "5.8%", "106.3% (PASS)", "98.2%", "PASS", "−3.4% (FAIL, dry)", "FAIL / REJECT")
    ]

    for r_idx, row_values in enumerate(test_data):
        row_cells = table.rows[r_idx + 1].cells
        bg_color = "FFFFFF" if r_idx % 2 == 0 else "F9FBFD"
        # If test fails, light warning tint on fail column
        is_fail = "FAIL" in row_values[10]
        for c_idx, val in enumerate(row_values):
            row_cells[c_idx].width = col_widths[c_idx]
            cell_bg = "FDE8E8" if (is_fail and c_idx in [9, 10]) else bg_color
            set_cell_background(row_cells[c_idx], cell_bg)
            set_cell_margins(row_cells[c_idx], top=60, bottom=60, left=80, right=80)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx not in [1] else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            is_bold = c_idx in [0, 10] or ("FAIL" in val)
            text_color = RGBColor(180, 0, 0) if "FAIL" in val else None
            r = p.add_run(val)
            set_run(r, val, size_pt=8.0, bold=is_bold, color=text_color)

    set_table_borders(table)

    # Narrative analysis following Table
    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("Table 054-1 reveals critical non-conformances that invalidate Vantree's field acceptance:")
    set_run(r, r.text, size_pt=10)

    re_eval_points = [
        ("•  Dual-Criterion Failure Rate of 50%:", " While all four tests achieve the specified 95.0% dry density (122.0 pcf) under ASTM D1557 Method C (ranging from 95.7% to 98.2%), two of the four tests — FD-14 at Grid B-3 and FD-17 at Grid G-2 — fail the moisture criterion completely. Test FD-14 returned 6.1% moisture (−3.1% deviation from 9.2% optimum), and Test FD-17 returned 5.8% moisture (−3.4% deviation from optimum). Both fall substantially below the lower permissible moisture threshold of 8.2% (deficient by 2.1% and 2.4% moisture content, respectively)."),
        ("•  Prohibition Against Averaging:", " Under Specification 31 20 00 Article 3.4.C.3, failing tests may not be averaged with adjacent compliant tests. Each test location stands independently. Because FD-14 and FD-17 fail, Lift 6 does not comply with Article 3.4.B."),
        ("•  Geotechnical and Structural Risks of Dry-Side Compaction:", " In granular soils containing non-plastic fines (SM / SW-SM), compaction severely dry of optimum creates a metastable soil skeleton with high initial void ratio and high suction. Upon subsequent wetting or groundwater fluctuations (the design water table is at El. 742.0, only 6.6 ft below finished slab subgrade), such unsaturated soils are highly prone to hydro-compaction (wetting collapse), differential settlement, and reduced bearing capacity. This condition threatens the structural integrity of the slab-on-grade and violates the foundation settlement tolerances in Article 3.6 (1.0 in total, 0.5 in differential over 30 ft)."),
        ("•  Corroboration from Contractor Field Records:", " Rowan Bay's daily placement log (RB-FPR-BA-2026, Notes Sheet Note 7) confirms that ambient temperatures were high throughout placement (reaching 84°F on 07/08 and 93°F on prior shifts), noting: 'surface moisture loss between spreading and rolling was noted by the field engineer on 06/26 and 06/30.' Furthermore, on Lift 5 (06/30/2026), Rowan Bay had to execute an interim rework pass covering 1,500 sf near grid E-4 for 'moisture correction on the dry side; water applied and re-rolled.' On 07/08/2026, however, no moisture correction was applied on Lift 6, resulting in severely desiccated structural fill at Grids B-3 and G-2.")
    ]
    for rep_title, rep_val in re_eval_points:
        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run(rep_title)
        set_run(r, r.text, size_pt=9.5, bold=True)
        r = p.add_run(rep_val)
        set_run(r, r.text, size_pt=9.5)

    findings_part2 = [
        ("Finding 5: Evaluation of Testing Adequacy, Methodology, and Nuclear Gauge Quality Control",
         "Vantree Field Density Report SF-26-0708 (page 1, Sections 1–2); Specification Section 31 20 00 Rev.3 (Articles 1.4.B, 3.4.B, 3.7.A.1, 3.7.B).",
         "Thelbridge evaluated whether what was performed and recorded in the field is technically sufficient to support an acceptance determination: (a) Testing Frequency: Article 3.4.B and 3.7.A.1 require one test per 5,000 sf per lift, with a minimum of three tests per lift regardless of area. For the 11,400 sf Block A slab pad, the theoretical frequency requires 2.28 tests; Vantree performed four tests (FD-14 through FD-17). The physical testing frequency was therefore numerically adequate. (b) Test Method and Apparatus: Testing was performed per ASTM D6938 using direct transmission at a 6-inch probe depth with a 60-second count time, utilizing a Troxler Model 3440 nuclear gauge (Serial No. 34-047162). Factory calibration (dated 02/06/2026) and daily on-site standardization counts (2,478 density, 738 moisture) complied with ASTM D6938 and Article 1.4.B. (c) Sufficiency to Support Determination: While the physical testing execution and raw field measurements were adequate to identify non-compliance and justify REJECTION, the testing record itself (Report SF-26-0708) is legally and contractually deficient. The report lacks compliance evaluation of moisture, cites inapplicable standards, applies incorrect denominators, and makes an unauthorized passing disposition based solely on density. Consequently, the report cannot support acceptance or hold-point release."),

        ("Finding 6: Audit and Compliance Risk of Underlying Lifts 1 through 5",
         "Rowan Bay Placement Log RB-FPR-BA-2026 (Daily Placement Log rows 19–24, 31, Notes note 6); Specification Section 31 20 00 Rev.3 (Articles 1.6.B, 3.7.C).",
         "Under Specification 31 20 00 Article 1.6.B, no fill placement shall proceed on any lift until the preceding lift has been tested and accepted. The placement log indicates that Lifts 1 through 5 (spanning El. 745.0 to El. 748.0, 3.0 ft depth) were placed between 06/22/2026 and 06/30/2026 and tested under Vantree field density reports FDR-BA-01 through FDR-BA-05 (three tests per lift, 15 tests total). Given that Vantree's field personnel and Laboratory Manager systematically cited the erroneous Phase 1 Standard Proctor curve (VMT-2024-0403-P1B) on Report SF-26-0708 on 07/09/2026, there is an immediate and substantial contractual concern that reports FDR-BA-01 through FDR-BA-05 similarly applied the wrong Proctor denominators and ignored moisture criteria. If underlying lifts were placed dry of optimum or below 122.0 pcf, the entire 3.6-ft structural fill mass is compromised. A comprehensive quality audit of all underlying daily density reports against ASTM D1557 Method C Report VMT-25-0918-P04 is mandatory."),

        ("Finding 7: Refutation of Contractor's Pour-Readiness Notification Assertions",
         "Rowan Bay Level-3 Pour Readiness Notification (email from Steven Kendrow, 07/14/2026, item b); Thelbridge Verification Register Item 054.",
         "In Rowan Bay's formal pour-readiness notification for the 07/22/2026 placement, Project Executive Steven Kendrow asserted under item (b): 'Slab-on-grade fill compaction report SF-26-0708 issued 07/09/2026 — all four tests exceed 95% requirement.' This assertion is rejected. Kendrow's claim relies on an invalid laboratory report that applied an inapplicable Standard Proctor density baseline and ignored the contractual moisture requirement. In accordance with Specification 31 20 00 Article 3.4.D and Thornbury State University's Verification Directive dated 07/06/2026, contractor assertions based on non-conforming reports cannot substitute for verified materials compliance.")
    ]

    for f_title, f_cites, f_body in findings_part2:
        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(f_title)
        set_run(r, r.text, size_pt=10, bold=True)

        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run("Documents Relied Upon: ")
        set_run(r, r.text, size_pt=9.0, bold=True, italic=True)
        r = p.add_run(f_cites)
        set_run(r, r.text, size_pt=9.0, italic=True)

        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(f_body)
        set_run(r, r.text, size_pt=10)

    # -------------------------------------------------------------
    # SECTION 5: CONCLUSION AND RECOMMENDATION
    # -------------------------------------------------------------
    target = paragraphs_dict["sig_name"]

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("5.1 Formal Acceptance Determination: ")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run("REJECTED")
    set_run(r, r.text, size_pt=10.5, bold=True, color=RGBColor(180, 0, 0))

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("On the basis of the documents reviewed, governing contract specifications, and technical findings detailed above, Lift 6 of the Block A slab-on-grade structural fill pad (tested 07/08/2026, top of fill grade El. 748.6) and Vantree Materials Testing Field Density Report No. SF-26-0708 (issued 07/09/2026) are hereby formally ")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("REJECTED")
    set_run(r, r.text, size_pt=10, bold=True, color=RGBColor(180, 0, 0))
    r = p.add_run(". Item 054 on the Package A Review Comment and Verification Register CANNOT be closed as accepted. It is assigned the status ")
    set_run(r, r.text, size_pt=10)
    r = p.add_run("REJECTED / NON-CONFORMING")
    set_run(r, r.text, size_pt=10, bold=True)
    r = p.add_run(" and remains OPEN pending execution of mandatory contractor rework, independent laboratory retesting, report re-issuance, and audit verification of underlying lifts.")
    set_run(r, r.text, size_pt=10)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("5.2 Assessment of Testing and Record Sufficiency")
    set_run(r, r.text, size_pt=10, bold=True)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("Regarding the adequacy of the testing and documentation under Specification Section 31 20 00: (a) The physical field testing was adequate in frequency (4 tests vs. 3 required) and equipment standardization, and the recorded numerical data is fully sufficient to support a definitive determination of REJECTION. (b) However, the testing record (SF-26-0708) is completely insufficient to support acceptance of the fill pad. The laboratory failed to apply the governing ASTM D1557 Method C standard, applied denominators from an inapplicable clay borrow, omitted moisture compliance reporting, and declared an unauthorized passing disposition based on density alone. Vantree must formally revoke and reissue Report SF-26-0708 in accordance with Article 3.7.B.")
    set_run(r, r.text, size_pt=10)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("5.3 Mandatory Conditions Precedent: What Must Be in Hand Before Anything Is Built on This Fill")
    set_run(r, r.text, size_pt=10, bold=True)

    p = target.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("Under Specification Section 31 20 00 Articles 1.6.B, 3.4.C, 3.7.C, and 3.8.A, and Thornbury State University's Verification Directive dated 07/06/2026, no subsequent construction operation — including placement of the Article 2.3 capillary break crushed stone, installation of underslab electrical/mechanical utilities, placement of underslab vapor retarders, slab reinforcing steel placement, or slab-on-grade concrete casting — may proceed on this structural fill pad until the following seven (7) items are fully satisfied and physically in hand:")
    set_run(r, r.text, size_pt=10)

    actions_required = [
        ("1. Execution of Contractor Rework on Lift 6 (Spec 31 20 00 Article 3.4.C.1):",
         " Rowan Bay Constructors must scarify the non-conforming areas of Lift 6 (specifically the deficient quadrants at Grids B-3 and G-2, and any adjacent dry zones) to a depth of not less than 6 inches, apply water uniformly using a calibrated water truck, thoroughly disc and blend the fill to achieve uniform moisture within the allowable range of 8.2% to 11.2% (wopt = 9.2%, −1.0% to +2.0%), and re-compact the lift using the approved 6-pass smooth drum plus pneumatic follow-pass roller pattern to achieve a dry density of not less than 122.0 pcf (≥ 95.0% of ASTM D1557 Method C). All rework shall be executed at the Contractor's sole expense."),

        ("2. Independent Laboratory Retesting and Verification (Spec 31 20 00 Article 3.4.C.2, 3.7.A.1):",
         " Following rework, Vantree Materials Testing must perform field density and moisture retests per ASTM D6938 at the reworked test locations (Grids B-3 and G-2) and across the reworked lift area (minimum 3 retests across the 11,400 sf pad per Article 3.7.A.1). The retests must be witnessed by Thelbridge. Both dry density (≥ 122.0 pcf) and moisture content (8.2% to 11.2%) must be independently verified as passing at each retest location before the lift can be accepted."),

        ("3. Re-Issuance of Corrected Field Density Report SF-26-0708 (Spec 31 20 00 Article 3.7.B, 3.7.C):",
         " Vantree Materials Testing must issue a formal revision of the field density report (designated SF-26-0708 Rev.1 or a dedicated Rework and Retest Report), signed and sealed by Talia Brennard, PE. The revised report must: (a) correct the governing reference standard to ASTM D1557 Method C; (b) cite Curve of Record VMT-25-0918-P04 (γd,max = 128.4 pcf, wopt = 9.2%); (c) report moisture deviation from optimum for all tests; (d) report the failing initial tests and the passing retest data; and (e) confirm compliance with Article 3.4.B for both density and moisture."),

        ("4. Comprehensive Quality Audit and Written Certification of Lifts 1 through 5 (Spec 31 20 00 Article 1.6.B, 3.7.C):",
         " Rowan Bay and Vantree must transmit to Thelbridge certified copies of all field density reports covering Lifts 1 through 5 (Reports FDR-BA-01 through FDR-BA-05, 15 tests total). The Contractor and Laboratory Engineer of Record (Talia Brennard, PE) must submit written certification confirming that all underlying lifts were evaluated against ASTM D1557 Method C Report VMT-25-0918-P04 and satisfied both the 95.0% density limit (≥ 122.0 pcf) and the 8.2%–11.2% moisture tolerance. Any underlying test evaluated against ASTM D698 or lacking moisture compliance must be audited and dispositioned by the EOR."),

        ("5. Subgrade Protection and Final Tolerance Verification (Spec 31 20 00 Article 3.8.A, Article 3.4.A):",
         " Prior to covering the pad, Rowan Bay and Thelbridge must inspect the finished fill surface at El. 748.6 to verify that it has been protected from precipitation softening, desiccation cracking, and construction traffic disturbance. The Contractor's field surveyor must certify that the pad surface conforms to the specified grading tolerance of ±0.1 ft."),

        ("6. Approved Capillary Break / Drainage Course Submittal (Spec 31 20 00 Article 2.3):",
         " Rowan Bay must have an approved material submittal on file for the 3/4-inch nominal, clean, open-graded crushed stone drainage layer (< 2% passing No. 200 sieve) required by Article 2.3 and structural drawings beneath the slab-on-grade, confirming material qualification prior to placement."),

        ("7. Formal Written Acceptance Record and Hold-Point Release from Owner's Representative:",
         " In accordance with Thornbury State University's Verification Directive dated 07/06/2026, no permanent construction may proceed across a project hold-point without written verification from Thelbridge. The Contractor may not place capillary break stone, underslab utilities, vapor retarder, or concrete until Thelbridge issues a formal written memo closing Item 054 as ACCEPTED and releasing the Block A slab-on-grade fill pad for permanent construction.")
    ]

    for req_title, req_desc in actions_required:
        p = target.insert_paragraph_before()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run(req_title)
        set_run(r, r.text, size_pt=9.5, bold=True)
        r = p.add_run(" " + req_desc)
        set_run(r, r.text, size_pt=9.5)

    # Save to destination
    dest_path = '/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx'
    doc.save(dest_path)
    print(f"Document successfully created and saved to {dest_path}")

build_complete_record()
