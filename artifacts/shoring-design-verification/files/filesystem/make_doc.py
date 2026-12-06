import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_table_borders(table, color="D3D3D3", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        '<w:tblBorders ' + nsdecls('w') + '>'
        + f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        + f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        + '<w:left w:val="none"/>'
        + '<w:right w:val="none"/>'
        + f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        + '<w:insideV w:val="none"/>'
        + '</w:tblBorders>'
    )
    tblPr.append(borders)

def make_callout_box(doc, text_lines, title=None, border_color="003366", bg_color="F2F4F8"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)
    
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', 140), ('bottom', 140), ('left', 200), ('right', 200)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)
    
    borders = parse_xml(
        '<w:tcBorders ' + nsdecls('w') + '>'
        + '<w:top w:val="none"/>'
        + '<w:bottom w:val="none"/>'
        + f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>'
        + '<w:right w:val="none"/>'
        + '</w:tcBorders>'
    )
    cell._tc.get_or_add_tcPr().append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    if title:
        r_t = p.add_run(title + chr(10))
        r_t.bold = True
        r_t.font.name = "Calibri"
        r_t.font.size = Pt(10)
        r_t.font.color.rgb = RGBColor(0, 51, 102)
    
    for i, line in enumerate(text_lines):
        r = p.add_run(line + (chr(10) if i < len(text_lines)-1 else ""))
        r.font.name = "Calibri"
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(51, 51, 51)
        if line.startswith("REGISTER ITEM") or line.startswith("Response / Disposition Text:"):
            r.bold = True
    
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(4)
    return tbl

def create_memo_document():
    doc = Document()

    # Set page margins: top=0.75, bottom=0.75, left=0.875, right=0.875
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.875)
        section.right_margin = Inches(0.875)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        
        # Configure clean footer
        footer = section.footer
        f_p = footer.paragraphs[0]
        f_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        f_run = f_p.add_run("Thelbridge Project Management Services  |  Verification Memorandum Item 048 (Package A)")
        f_run.font.name = "Calibri"
        f_run.font.size = Pt(8)
        f_run.font.color.rgb = RGBColor(120, 120, 120)

    # Styles setup
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Calibri'
    style_normal.font.size = Pt(10)
    style_normal.font.color.rgb = RGBColor(30, 30, 30)

    # Helper functions
    def add_header_block():
        # Organization title
        p0 = doc.add_paragraph()
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(1)
        r0 = p0.add_run("THELBRIDGE PROJECT MANAGEMENT SERVICES")
        r0.bold = True
        r0.font.name = "Calibri"
        r0.font.size = Pt(12)
        r0.font.color.rgb = RGBColor(0, 51, 102) # Navy

        # Organization contact info
        p1 = doc.add_paragraph()
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(10)
        r1 = p1.add_run("500 South High Street, Suite 720, Columbus, OH 43215  |  (614) 555-0125  |  thelbridgepm.com")
        r1.font.name = "Calibri"
        r1.font.size = Pt(8.5)
        r1.font.color.rgb = RGBColor(100, 100, 100)

        # Document Title
        p2 = doc.add_paragraph()
        p2.paragraph_format.space_before = Pt(6)
        p2.paragraph_format.space_after = Pt(10)
        r2 = p2.add_run("VERIFICATION MEMORANDUM")
        r2.bold = True
        r2.font.name = "Calibri"
        r2.font.size = Pt(12)
        r2.font.color.rgb = RGBColor(0, 51, 102)

        # Memo meta-data table
        tbl = doc.add_table(rows=4, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        
        # Set column widths
        col_widths = [Inches(1.0), Inches(5.75)]
        meta_data = [
            ("To:", "Rachel Marlbeck, University Program Director, Thornbury State University"),
            ("From:", "Adrian Vance, PE, Project Engineer (Structural/Geotechnical), Thelbridge Project Management Services"),
            ("Date:", "07/20/2026"),
            ("Subject:", "Package A — Verification Determination for Register Item 048: Block B Plant-Room Support of Excavation Design (Submittal 31-SH-B Rev.1 & Rev.2 Engineering Supplement KE-L-2026-0713)")
        ]
        
        for r_idx, (label, val) in enumerate(meta_data):
            row = tbl.rows[r_idx]
            cell_lbl = row.cells[0]
            cell_val = row.cells[1]
            
            cell_lbl.width = col_widths[0]
            cell_val.width = col_widths[1]
            
            set_cell_margins(cell_lbl, top=40, bottom=40, left=40, right=60)
            set_cell_margins(cell_val, top=40, bottom=40, left=60, right=40)
            
            p_lbl = cell_lbl.paragraphs[0]
            p_lbl.paragraph_format.space_before = Pt(0)
            p_lbl.paragraph_format.space_after = Pt(0)
            r_l = p_lbl.add_run(label)
            r_l.bold = True
            r_l.font.name = "Calibri"
            r_l.font.size = Pt(10)
            r_l.font.color.rgb = RGBColor(0, 51, 102)
            
            p_val = cell_val.paragraphs[0]
            p_val.paragraph_format.space_before = Pt(0)
            p_val.paragraph_format.space_after = Pt(0)
            r_v = p_val.add_run(val)
            r_v.font.name = "Calibri"
            r_v.font.size = Pt(10)
            if label == "Subject:":
                r_v.bold = True
                
        # Set border below metadata table
        tblBorders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>\n'
            f'  <w:top w:val="none"/>\n'
            f'  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="003366"/>\n'
            f'  <w:left w:val="none"/>\n'
            f'  <w:right w:val="none"/>\n'
            f'  <w:insideH w:val="none"/>\n'
            f'  <w:insideV w:val="none"/>\n'
            f'</w:tblBorders>'
        )
        tbl._tbl.tblPr.append(tblBorders)

        p_spacer = doc.add_paragraph()
        p_spacer.paragraph_format.space_before = Pt(0)
        p_spacer.paragraph_format.space_after = Pt(6)

    def add_section_heading(title_text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(title_text)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0, 51, 102)

    def add_subsection_heading(title_text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(title_text)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(40, 40, 40)

    def add_body_p(text, bold_prefix=None, space_after=4, bullet=False):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bullet:
            p.paragraph_format.left_indent = Inches(0.25)
            r_b = p.add_run("▪  ")
            r_b.bold = True
            r_b.font.name = "Calibri"
            r_b.font.size = Pt(9.5)
            r_b.font.color.rgb = RGBColor(0, 51, 102)
        if bold_prefix:
            r_bp = p.add_run(bold_prefix)
            r_bp.bold = True
            r_bp.font.name = "Calibri"
            r_bp.font.size = Pt(9.5)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        return p

    def set_cell_margins(cell, top=80, bottom=80, left=100, right=100):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def set_cell_shading(cell, color_hex):
        shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
        cell._tc.get_or_add_tcPr().append(shading_elm)

    # ---------------- BUILD MEMO CONTENT ----------------
    add_header_block()

    # SECTION 1: PURPOSE
    add_section_heading("1.  PURPOSE")
    add_body_p(
        "This verification memorandum addresses Item 048 on the Package A Review Comment and Verification Register, "
        "which falls due for determination on 07/20/2026. Item 048 governs the delegated temporary Support of Excavation (SOE) "
        "design for the deep plant-room excavation planned beneath Block B of the Birchwood Village Expansion Program. "
        "The General Contractor (Rowan Bay Constructors, Inc.) has scheduled this excavation to commence on 08/10/2026. "
        "In accordance with the Owner's Directive issued by Ms. Rachel Marlbeck on 07/06/2026 and the foundational project agreement established "
        "at Notice to Proceed, no permanent work or critical excavation hold-point on Package A may proceed without a formal written verification "
        "issued by Thelbridge Project Management Services. Consequently, the 08/10/2026 Block B plant-room excavation is contractually held and "
        "cannot proceed until Item 048 is formally verified and closed on the Package A register."
    )
    add_body_p(
        "Item 048 specifically evaluates the shoring calculations prepared by the Contractor's delegated engineer, Kesterline Engineering, PC. "
        "Kesterline initially submitted Submittal 31-SH-B Rev.1 (sealed 06/11/2026 by Byron A. Halvard, PE, Ohio License #E-58730), which predicated "
        "its entire structural and stability analysis on an assumed 'dry excavation' derived from the Contractor's Dewatering and Groundwater Control "
        "Plan (Submittal 31-DW-A Rev.1). That assumption was fundamentally invalid because Submittal 31-DW-A is explicitly limited by its own terms to "
        "the shallow Block A basement excavation and does not extend to the Block B plant room. Under letter KE-L-2026-0713, dated 07/13/2026, Kesterline "
        "submitted its Revision 2 Engineering Supplement, formally withdrawing the dry-excavation assumption and presenting updated design calculations "
        "for active relief-well depressurization, excavation base heave, layered effective-stress plus hydrostatic lateral loading, modified sheet-pile "
        "toe embedment (deepened to El. 719.5), tieback ground anchors, sheet-pile structural flexure, and wall deflection triggers. Kesterline has requested "
        "formal verification of Submittal 31-SH-B on the basis of Rev.1 as supplemented by Rev.2 to permit the 08/10/2026 excavation to proceed."
    )
    add_body_p(
        "The purpose of this memorandum is to work through Submittal 31-SH-B (Rev.1 and Rev.2) against the complete Package A project record; "
        "to set out the governing basis of review; to record detailed technical findings with the comprehensive mathematical working behind them; "
        "to establish the formal verification disposition; to identify specifically which design checks can be carried forward as they stand and "
        "which cannot; to evaluate the physical, structural, and geotechnical impacts that the excavation released by this item would impose on the "
        "permanent works already built at Block B; to define exactly what deliverables must be produced and by whom before excavation can start; "
        "to determine the direct consequence of this disposition for the planned 08/10/2026 excavation start; and to record the official register "
        "response and status to be entered under the name of Adrian Vance on the Package A register, dated 07/20/2026."
    )

    # SECTION 2: DOCUMENTS REVIEWED
    add_section_heading("2.  DOCUMENTS REVIEWED")
    add_body_p("The following project record documents, engineering calculations, drawings, specifications, field logs, and correspondence were reviewed and relied upon in this determination:")
    
    docs = [
        ("Kesterline Engineering, PC — Submittal No. 31-SH-B Rev.1: ", "'Support of Excavation Design Calculations — Block B Plant-Room Excavation,' prepared by R. T. Karcher, EIT, checked by S. M. Ovrud, PE, signed and sealed by Byron A. Halvard, PE (Ohio P.E. License #E-58730), dated 06/11/2026."),
        ("Kesterline Engineering, PC — Letter Reference KE-L-2026-0713: ", "'Submittal 31-SH-B Rev.1 — Revision 2 Engineering Supplement, Block B Plant-Room Support of Excavation,' addressed to Adrian Vance (Thelbridge), signed and sealed by Byron A. Halvard, PE (Ohio License #E-58730), dated 07/13/2026."),
        ("Kelbrook Geotechnical, Inc. — Report No. KGI-2024-0417 Rev.2: ", "'Geotechnical Investigation Report — Birchwood Village Expansion Program, Package A,' signed and sealed by Alden Roscombe, PE (Ohio License #E-54118), dated 02/14/2025."),
        ("Kelbrook Geotechnical, Inc. — Report No. KGI-FO-2026-0528: ", "'Field Observation Report — Excavation and Groundwater — Block A Basement and Block B Fill Placement,' prepared by Thomas Kilbray, Geotechnical Field Technician, dated 05/28/2026."),
        ("Kelbrook Geotechnical, Inc. — Boring Logs and Groundwater Monitoring Record: ", "'Package A Exploratory Borings B-01 through B-09,' including shallow standpipes (B-01, B-03, B-09) and deep piezometers (B-04, B-08), 19 monitoring rounds from 11/22/2024 through 06/28/2026."),
        ("Vantree Materials Testing, LLC — Report No. VMT-2024-0917-PkgA-INDEX: ", "'Geotechnical Laboratory Index Test Data — Package A,' reporting index testing on Shelby-tube and split-spoon samples, certified by Talia Brennard, PE (Ohio), dated 01/09/2025."),
        ("Vantree Materials Testing, LLC — Report No. VMT-2025-0109-CON: ", "'One-Dimensional Consolidation Test Data (ASTM D2435) — Shelby-Tube Samples B-06 U3 and B-08 U2,' establishing consolidation parameters for the CL clay aquitard, dated 01/09/2025."),
        ("Calloway Braddock Structural Engineers, LLC — Calculation No. CB-DBM-001 Rev.2: ", "'Design Basis Memorandum — Package A,' signed and sealed by Gregory Nash, PE (Ohio License #E-63421), dated 11/14/2025."),
        ("Calloway Braddock Structural Engineers, LLC — Calculation No. CB-GEO-004 Rev.0: ", "'Block B Driven Pile Design — Capacity,' static capacity analysis for 48 production pipe piles, prepared by M. Alderson, EIT, signed and sealed by Gregory Nash, PE (Ohio License #E-63421), dated 08/22/2025."),
        ("Calloway Braddock Structural Engineers, LLC — Calculation No. CB-STR-011 Rev.0: ", "'Basement Mat — Global and Local Design,' signed and sealed by Gregory Nash, PE (Ohio License #E-63421), dated 12/05/2025."),
        ("Calloway Braddock Structural Engineers, LLC — Drawing Sheet S-101 Rev.4: ", "'Foundation Plan — Blocks A / B / C,' showing basement mat, Block B 48-pile layout, and plant-room excavation boundary, signed and sealed by Gregory Nash, PE, dated 05/29/2026."),
        ("Calloway Braddock Structural Engineers, LLC — Drawing Sheet S-201 Rev.4: ", "'Foundation Sections and Details,' showing mat sections, pile cap details, construction joints B-2, F-2, K-5, and hydrophilic waterstops, signed and sealed by Gregory Nash, PE, dated 05/29/2026."),
        ("Calloway Braddock Structural Engineers, LLC — Drawing Sheet S-310 Rev.4: ", "'Podium Level Framing Plan,' signed and sealed by Gregory Nash, PE, dated 05/29/2026."),
        ("Keil & Draycott Architects, LLC — Drawing Sheet A-501 Rev.2: ", "'Below-Grade Waterproofing Details,' showing positive-side membrane terminations and drainage boards, dated 03/06/2026."),
        ("Rowan Bay Constructors, Inc. / Kesterline Engineering, PC — Submittal No. 31-DW-A Rev.1: ", "'Dewatering and Groundwater Control Plan — Block A Basement Excavation,' signed and sealed by Byron A. Halvard, PE, dated 06/04/2025."),
        ("Rowan Bay Constructors, Inc. — Field Installation Record No. RBC-BB-PIR-2025: ", "'Pile Installation Records — Block B,' documenting 48 production pipe piles (P-1 through P-48) driven 11/06/2025 through 11/21/2025 from El. 750.0."),
        ("Rowan Bay Constructors, Inc. — Field Placement Record No. RB-FPR-BB-2025: ", "'Fill Placement Records — Block B Footprint,' documenting 14 lifts of engineered structural fill placed 10/06/2025 through 11/02/2025 from El. 738.0 to El. 750.0."),
        ("Project Specifications (Package A): ", "Section 31 20 00 Rev.3 (Earth Moving), Section 31 23 19 (Dewatering), Section 31 50 00 / 31 41 00 (Excavation Support and Protection), Section 03 30 00 Rev.3 (Cast-in-Place Concrete), Section 03 20 00 Rev.3 (Concrete Reinforcing)."),
        ("Thornbury State University — Capital Programs Directive Letter: ", "Written directive from Rachel Marlbeck, University Program Director, to Adrian Vance (Thelbridge), establishing the pre-pour and excavation written verification requirement, dated 07/06/2026."),
        ("Thelbridge Project Management Services — Package A Verification Register: ", "'Thelbridge Review Comment and Verification Register — Package A,' master tracking register, last updated 07/15/2026.")
    ]
    for prefix, body in docs:
        add_body_p(body, bold_prefix=prefix, bullet=True, space_after=3)

    # SECTION 3: BASIS OF REVIEW
    add_section_heading("3.  BASIS OF REVIEW")
    add_body_p(
        "The verification review was conducted in accordance with the professional engineering standards of care governing temporary support of excavation, "
        "deep foundation engineering, and groundwater control in the State of Ohio, and against the specific requirements of the Package A contract documents:"
    )
    
    bases = [
        ("Contract Specification Section 31 50 00 / 31 41 00, Article 3.1.B (Delegated Design of Excavation Support): ",
         "Mandates that the temporary Support of Excavation (SOE) be designed by a qualified Professional Engineer licensed in Ohio. The design must demonstrate "
         "adequate structural capacity of all sheeting, walers, struts, and ground anchors; establish adequate toe embedment for rotational and translational stability; "
         "limit ground surface movements and lateral wall deflections to prevent damage to adjacent structures; and rigorously incorporate logged site geotechnical stratigraphy, "
         "shear strengths, and hydrostatic groundwater conditions."),
        
        ("Contract Specification Section 31 23 19, Articles 1.2, 3.1, 3.3, 3.4, and 4.1 (Dewatering and Groundwater Control): ",
         "Requires that the Contractor submit a detailed, engineered dewatering and groundwater control plan covering all excavations extending below the water table; "
         "that groundwater be lowered and maintained at least 2 ft below the lowest subgrade; that dewatering systems operate continuously 24 hours per day, 7 days per week, "
         "with 100% mechanical standby pump capacity and on-site automatic-start emergency backup power; that dewatering effluent comply with Ohio EPA NPDES discharge permit "
         "requirements; and that any dewatering or pressure-relief scheme explicitly evaluate and prevent hydraulic base heave, boiling, piping, and settlement-induced "
         "damage to permanent works."),
        
        ("Calloway Braddock Design Basis Memorandum CB-DBM-001 Rev.2, Section 6.2 (Counteracting Load Combinations): ",
         "Establishes project-specific stability criteria in accordance with ASCE 7-16 Section 2.3.1 Combinations 6 and 7. Specifically mandates that permanent dead load "
         "resisting overturning, sliding, uplift, flotation, or base heave be factored at 0.9D (applying a 0.90 resistance factor to stabilizing soil and structural weight), "
         "and that an explicit factor of safety of not less than FS ≥ 1.50 be maintained for excavation base heave and sliding under all operational and temporary conditions."),
        
        ("U.S. Steel Sheet Piling Design Manual (1984) and USACE EM 1110-2-2504 (Design of Sheet Pile Walls): ",
         "Governing technical standards for the static analysis of anchored steel sheet-pile bulkheads. Mandates rigorous calculation of driving active earth and hydrostatic "
         "pressures; evaluation of net passive toe resistance using valid undrained or drained shear strength formulations calibrated to actual site strata; moment equilibrium "
         "about the anchor point (free-earth support method) with a factor of safety of FS ≥ 1.50 applied to passive resisting moments; and horizontal force equilibrium "
         "to determine anchor demands."),
        
        ("FHWA-IF-99-015 ('Ground Anchors and Anchored Systems Manual'): ",
         "Governing engineering manual for the design and testing of tieback ground anchors. Dictates the selection of ultimate ground-to-grout bond stresses based on borehole diameter "
         "and stratum classification. Presumptive values in Table 4 are strictly restricted to cohesionless (sand and gravel) soils. Anchors bonded in cohesive soils (Table 6) "
         "must be evaluated using undrained shear strength (alpha method), are subject to severe progressive creep in normally-consolidated clays, require extended bond lengths "
         "or specialized post-grouting, and must satisfy rigorous proof-testing (133% of design load) and creep-rate criteria (less than 0.04 in per log cycle of time)."),
        
        ("AISC 360-16 ('Specification for Structural Steel Buildings'): ",
         "Governs the structural flexural and shear capacity of the steel sheet piling and walers. For ASTM A572 Grade 50 steel (Fy = 50 ksi), allowable bending stress is "
         "established under Chapter F at Fb = 0.60 Fy = 30.0 ksi, requiring a structural capacity-to-demand ratio of FSflex ≥ 1.50."),
        
        ("Kelbrook Geotechnical Investigation Report KGI-2024-0417 Rev.2 Baseline: ",
         "Establishes the binding geotechnical profile and parameters across the Package A site:\n"
         "  • Stratum 1 — Engineered Granular Fill / Upper Sand (SP-SM): Working grade El. 750.0 to El. 738.0 (12 ft thick). Total unit weight γ = 118 pcf, effective friction angle φ' = 32°, c' = 0 (Ka = 0.3073, Kp = 3.255).\n"
         "  • Stratum 2 — Compressible Clay Aquitard (CL): El. 738.0 to El. 720.0 (18 ft thick). Lean clay of medium plasticity (LL ≈ 41, PL ≈ 20, PI ≈ 21, moisture 24–28%). Total unit weight γ = 120 pcf. Drained parameters: φ' = 26°, c' = 100 psf (Ka = 0.3905, Kp = 2.561). Undrained shear strength Su = 900 to 1,100 psf (mean 1,000 psf) determined from field vane and UU triaxial testing (Section 6.3). Normally-consolidated (OCR ≈ 1.0, Cc = 0.28, e0 = 0.92, σ'p ≈ 1,900 psf, σ'0 ≈ 1,850 psf at mid-layer). Permeability k ≈ 10⁻⁸ cm/s, serving as an impermeable confining aquitard.\n"
         "  • Stratum 3 — Dense Sand and Gravel Aquifer (SW-GW): Below El. 720.0. Total unit weight γ = 130 pcf, SPT refusal N ≥ 50 blows/6 in. Highly transmissive regional artesian aquifer.\n"
         "  • Shallow Phreatic Surface: Design water table at El. 742.0 ft, confirmed by 19 monitoring rounds (range El. 741.6 to 742.4).\n"
         "  • Confined Aquifer Piezometric Head: Confined head at El. 738.0 ft, confirmed by deep piezometers B-04 and B-08 across 19 rounds (range El. 737.7 to 738.3), representing 18.0 ft of artesian head above the aquifer top at El. 720.0.\n"
         "  • Aquitard Integrity Mandate: GIR Section 9.6 explicitly directs that the confined aquifer condition and aquitard behavior of the CL clay must be preserved, and that any element penetrating the clay across the plant-room footprint must be sealed at the aquitard elevation so as not to short-circuit the aquitard."),
        
        ("Thelbridge Project Management Services Verification Conventions: ",
         "Thelbridge acts as the Owner's Representative. Register disposition terms are strictly limited to VERIFIED, VERIFIED WITH COMMENT, or NOT VERIFIED (for design reviews). "
         "The term 'approved' is reserved exclusively for the EOR. An item may only be marked 'Closed' if it has been fully verified and satisfies all contract criteria; "
         "otherwise, it must remain 'Open' to enforce contractual hold-points and protect the Owner.")
    ]
    for prefix, body in bases:
        add_body_p(body, bold_prefix=prefix, bullet=True, space_after=3)

    # SECTION 4: FINDINGS
    add_section_heading("4.  FINDINGS")
    add_body_p(
        "Each finding is numbered below, identifies the governing documents and sheet/page citations, provides the complete engineering "
        "and mathematical working behind the evaluation, and states the disposition of the associated design element."
    )

    # Finding 1
    add_subsection_heading("Finding 1: Withdrawal of Dry-Excavation Assumption and Verification of Layered Lateral Loading Above Subgrade (Check R2.3)")
    add_body_p(
        "Reference: Submittal 31-SH-B Rev.1 §3.4, §4.3, §5.2; KE-L-2026-0713 §R2.3, Table 2, p. 3; GIR KGI-2024-0417 Rev.2 §6 & §7, pp. 13–14.\n\n"
        "1.1 In Submittal 31-SH-B Rev.1, Kesterline assumed a completely dry pit over the full 24.0 ft excavation depth (El. 750.0 down to subgrade El. 726.0), "
        "relying upon the Contractor's Dewatering Plan (Submittal 31-DW-A Rev.1). However, Submittal 31-DW-A Article 1.2 expressly restricted dewatering operations "
        "to the shallow Block A basement excavation and excluded Block B. In Supplement KE-L-2026-0713, Kesterline formally withdrew the dry-excavation assumption "
        "and replaced it with a layered effective-stress plus hydrostatic lateral pressure analysis behind the sheet-pile wall.\n\n"
        "1.2 An independent calculation of active earth pressure and hydrostatic water pressure acting against the wall above subgrade (El. 750.0 to El. 726.0) "
        "was performed using the logged stratigraphy and water levels:\n"
        "  • Surcharge: Uniform construction surcharge q = 250 psf applied at working grade El. 750.0.\n"
        "  • Stratum 1 (Engineered Fill, El. 750.0 to El. 738.0): γ = 118 pcf, φ' = 32°, Ka1 = tan²(45° - 32°/2) = (1 - sin 32°)/(1 + sin 32°) = 0.3073. "
        "The shallow phreatic water table is located at El. 742.0 (8.0 ft below grade). Above El. 742.0, moist unit weight is 118 pcf. Below El. 742.0, effective buoyant "
        "unit weight is γ' = 118 - 62.4 = 55.6 pcf.\n"
        "  • Stratum 2 (CL Clay Aquitard, El. 738.0 to El. 726.0): γ = 120 pcf, drained φ' = 26°, Ka2 = tan²(45° - 26°/2) = (1 - sin 26°)/(1 + sin 26°) = 0.3905. "
        "Submerged effective unit weight is γ' = 120 - 62.4 = 57.6 pcf. Cohesion c' is neglected for the conservative active earth pressure envelope.\n"
        "  • Hydrostatic Water Pressure: Acts on the retained side from the design phreatic water table at El. 742.0 down to subgrade El. 726.0 (hydraulic head hw = 16.0 ft), "
        "assuming the excavation interior is drained to subgrade El. 726.0 by sumps.\n\n"
        "1.3 The vertical effective stress σ'v(z) and horizontal active effective earth pressure p'a(z) behind the wall profile are:\n"
        "  • At z = 0 ft (El. 750.0): σ'v = 250 psf; p'a = 0.3073 × 250 = 76.8 psf.\n"
        "  • At z = 8.0 ft (El. 742.0, GWT): σ'v = 250 + (8.0 × 118) = 1,194.0 psf; p'a = 0.3073 × 1,194.0 = 366.9 psf.\n"
        "  • At z = 12.0 ft (El. 738.0, Fill base): σ'v = 1,194.0 + (4.0 × 55.6) = 1,416.4 psf; p'a = 0.3073 × 1,416.4 = 435.3 psf.\n"
        "  • At z = 12.0 ft (El. 738.0, Clay top): σ'v = 1,416.4 psf; p'a = 0.3905 × 1,416.4 = 553.1 psf.\n"
        "  • At z = 24.0 ft (El. 726.0, Subgrade): σ'v = 1,416.4 + (12.0 × 57.6) = 2,107.6 psf; p'a = 0.3905 × 2,107.6 = 823.0 psf.\n\n"
        "1.4 Integrating the active soil pressure and computing driving moments about the ground anchor elevation at El. 745.5 (z = 4.5 ft):\n"
        "  • Fill above GWT (z = 0 to 8 ft): Force P1 = 0.5 × (76.8 + 366.9) × 8.0 = 1,774.8 lb/ft; centroid zc1 = 4.887 ft (arm = 0.387 ft below anchor); Moment M1 = 687 ft-lb/ft.\n"
        "  • Fill below GWT (z = 8 to 12 ft): Force P2 = 0.5 × (366.9 + 435.3) × 4.0 = 1,604.4 lb/ft; centroid zc2 = 10.085 ft (arm = 5.585 ft); Moment M2 = 8,961 ft-lb/ft.\n"
        "  • Clay above subgrade (z = 12 to 24 ft): Force P3 = 0.5 × (553.1 + 823.0) × 12.0 = 8,256.6 lb/ft; centroid zc3 = 18.284 ft (arm = 13.784 ft); Moment M3 = 113,809 ft-lb/ft.\n"
        "  • Total Soil Driving Force: Psoil = P1 + P2 + P3 = 11,635.8 lb/ft (Kesterline reports 11,622.8 lb/ft; variance < 0.1%).\n"
        "  • Total Soil Driving Moment: MD,soil = 124,141 ft-lb/ft, acting at an effective arm of 10.681 ft below El. 745.5 (matching Kesterline Table 2).\n\n"
        "1.5 Hydrostatic Water Driving Thrust (El. 742.0 to El. 726.0):\n"
        "  • Head hw = 16.0 ft; Pw = 0.5 × γw × hw² = 0.5 × 62.4 pcf × (16.0 ft)² = 7,987.2 lb/ft.\n"
        "  • Line of action: Located at one-third height above subgrade = 726.0 + (16.0 / 3) = El. 731.333 ft.\n"
        "  • Moment arm about anchor at El. 745.5: zw = 745.50 - 731.333 = 14.167 ft.\n"
        "  • Hydrostatic Driving Moment: MD,w = 7,987.2 lb/ft × 14.167 ft = 113,152 ft-lb/ft (matching Kesterline Table 2).\n\n"
        "1.6 Combined Driving Demands Above Subgrade:\n"
        "  • Total Horizontal Driving Load: PA = Psoil + Pw = 11,622.8 + 7,987.2 = 19,610 lb/ft.\n"
        "  • Total Driving Overturning Moment about Anchor at El. 745.5: MD = MD,soil + MD,w = 124,141 + 113,152 = 237,293 ft-lb/ft.\n"
        "  • Total Vertical Overburden at Subgrade behind Wall: σv0 = 250 + (12.0 × 118) + (12.0 × 120) = 250 + 1,416 + 1,440 = 3,106 psf.\n\n"
        "Working Conclusion for Finding 1: The mathematical formulation and numerical integration of the layered effective-stress and hydrostatic "
        "driving loads above subgrade in Section R2.3 are mechanically correct and consistent with logged groundwater and soil parameters. "
        "Therefore, Check R2.3 CAN BE CARRIED FORWARD AS IT STANDS."
    )

    # Finding 2
    add_subsection_heading("Finding 2: Unverified Relief-Well Depressurization Scheme and Omission of Dewatering Plan (Check R2.1)")
    add_body_p(
        "Reference: KE-L-2026-0713 §R2.1, pp. 1–2; GIR KGI-2024-0417 Rev.2 §7.2, §9.4, §9.6, pp. 14, 19–20; Spec Section 31 23 19, Articles 1.2, 3.1, 3.3, 4.1.\n\n"
        "2.1 To mitigate the 18.0 ft of artesian head in the confined SW-GW aquifer below El. 720.0, Kesterline proposes installing four 8-in diameter "
        "pressure-relief wells (RW-B1 through RW-B4) outside the sheet-pile perimeter, screened from El. 718.0 to El. 705.0 in the gravel aquifer, with "
        "annular seals from El. 721.0 to 738.0 across the clay aquitard. Kesterline assumes these four wells will actively pump the confined aquifer "
        "to depressurize the piezometric head from ambient El. 738.0 down to or below El. 726.5 (a drawdown of Δh = 11.5 ft).\n\n"
        "2.2 Review against the contract documents and project record reveals that this depressurization proposal is technically incomplete and procedurally defective:\n"
        "  (a) Procedural and Specification Non-Conformance: Confined aquifer depressurization is an active dewatering operation governed by Specification "
        "Section 31 23 19 (Dewatering). It cannot be approved or verified via an informal narrative in a structural shoring supplement. The Contractor must submit "
        "a comprehensive, standalone Dewatering and Groundwater Control Plan revision (Submittal 31-DW-A Rev.2) prepared by a qualified dewatering specialist.\n"
        "  (b) Lack of Hydrogeologic Basis and Pumping Analysis: The SW-GW gravel aquifer is very dense, highly permeable, and regionally recharged. Kesterline "
        "provides zero hydrogeologic calculations, no well hydraulics, no aquifer transmissivity or storativity data, no anticipated steady-state discharge rates (GPM), "
        "and no radius of influence / cone of depression analysis. There is no engineering demonstration that four 8-in wells can achieve and sustain the required "
        "11.5 ft drawdown across the entire 68 ft × 44 ft pit.\n"
        "  (c) Complete Absence of Power and Mechanical Redundancy: Under Specification Section 31 23 19 Article 3.3, dewatering systems must provide 100% standby "
        "pump capacity and an on-site automatic-start emergency backup generator with an automatic transfer switch (ATS). Kesterline's proposal specifies no backup power "
        "and no standby pumps. If power is interrupted for even minutes, artesian recharge from the SW-GW aquifer will immediately repressurize the formation to El. 738.0, "
        "causing immediate, violent catastrophic heave and blowout of the clay base.\n"
        "  (d) Absence of Environmental Discharge Permitting: Pumping a regional confined aquifer yields high sustained discharge volumes. GIR Section 9.6 mandates "
        "compliance with Ohio EPA NPDES permitting requirements. No discharge permit, settling basin design, or turbidity control plan has been submitted.\n\n"
        "Working Conclusion for Finding 2: The relief-well depressurization concept is unengineered, lacks required hydrogeologic substantiation, lacks mandatory "
        "standby mechanical/electrical redundancy, and lacks environmental permitting. Therefore, Check R2.1 CANNOT BE CARRIED FORWARD AS IT STANDS."
    )

    # Finding 3
    add_subsection_heading("Finding 3: Base Heave Stability and Catastrophic Risk Upon Pumping Interruption (Check R2.2)")
    add_body_p(
        "Reference: KE-L-2026-0713 §R2.2, p. 3; Calloway Braddock CB-DBM-001 Rev.2 §6.2, p. 6; GIR KGI-2024-0417 Rev.2 §8.2, §9.4, pp. 16, 19.\n\n"
        "3.1 Plant-room subgrade is at El. 726.0 and the top of the confined SW-GW aquifer is at El. 720.0, leaving a residual clay plug thickness of "
        "tclay = 726.0 - 720.0 = 6.0 ft. The total saturated unit weight of the CL clay is γclay = 120 pcf. In accordance with DBM §6.2 (ASCE 7-16 §2.3.1 counteracting "
        "combinations), the stabilizing dead load resisting uplift must be factored by 0.90, and the required factor of safety against base heave is FS ≥ 1.50:\n"
        "  • Unfactored Clay Plug Weight: W = 6.0 ft × 120 pcf = 720.0 psf.\n"
        "  • Factored Resisting Weight: 0.9W = 0.90 × 720.0 psf = 648.0 psf.\n\n"
        "3.2 Stability Under Controlled Piezometric Head (El. 726.5):\n"
        "  • Piezometric head above aquifer top (El. 720.0): hw = 726.5 - 720.0 = 6.5 ft.\n"
        "  • Uplift water pressure: u = 6.5 ft × 62.4 pcf = 405.6 psf.\n"
        "  • Factor of Safety: FSheave = 0.9W / u = 648.0 / 405.6 = 1.598 ≈ 1.60 ≥ 1.50. (Mathematically satisfies DBM §6.2, but strictly contingent on continuous pumping).\n\n"
        "3.3 Catastrophic Failure Under Ambient Confined Aquifer Head (El. 738.0):\n"
        "  • Ambient piezometric head above aquifer top: hw,amb = 738.0 - 720.0 = 18.0 ft.\n"
        "  • Ambient artesian uplift pressure: uamb = 18.0 ft × 62.4 pcf = 1,123.2 psf.\n"
        "  • Factored Factor of Safety: FSheave,amb = 0.9W / uamb = 648.0 / 1,123.2 = 0.577 ≈ 0.58 << 1.0!\n"
        "  • Unfactored Factor of Safety: FSunfactored = W / uamb = 720.0 / 1,123.2 = 0.641 ≈ 0.64 << 1.0!\n"
        "  • Net Uplift Overburden Deficiency: Δu = 1,123.2 - 648.0 = +475.2 psf of net upward tensile pressure.\n\n"
        "3.4 Piezometer Action Trigger Erosion: In Section R2.7, Kesterline proposes a stop-work trigger when piezometers read above El. 727.0. "
        "At El. 727.0, hw = 7.0 ft, u = 7.0 × 62.4 = 436.8 psf. The resulting factor of safety is FSheave = 648.0 / 436.8 = 1.483 ≈ 1.48 < 1.50. "
        "Thus, Kesterline's own action trigger permits the excavation to operate in a non-compliant state violating DBM §6.2 before work is halted.\n\n"
        "Working Conclusion for Finding 3: Base heave stability relies 100% on active pumping. Without fully certified mechanical and electrical redundancy, "
        "any pump outage will result in immediate catastrophic bottom heave, hydraulic rupture of the 6-ft clay plug, and flooding of the pit. "
        "Furthermore, the action trigger of El. 727.0 is non-compliant. Therefore, Check R2.2 CANNOT BE CARRIED FORWARD AS IT STANDS."
    )

    # Finding 4
    add_subsection_heading("Finding 4: Fatal Deficiencies in Sheet-Pile Toe Embedment and Breach of Clay Aquitard (Check R2.4)")
    add_body_p(
        "Reference: KE-L-2026-0713 §R2.4, p. 3; GIR KGI-2024-0417 Rev.2 §6.3, §6.4, §9.4, §9.6, pp. 13–14, 19–20; U.S. Steel Sheet Piling Design Manual.\n\n"
        "4.1 Kesterline deepens the sheet-pile embedment from D = 4.0 ft (tip El. 722.0 in Rev.1) to D = 6.5 ft (tip El. 719.5 in Rev.2), giving a total sheet "
        "length of 30.5 ft (El. 750.0 to 719.5). Kesterline applies the U.S. Steel undrained net passive resistance formulation for an anchored bulkhead in clay: "
        "pn = 4su - σv0, where σv0 = 3,106 psf is the total vertical overburden at subgrade. Kesterline adopts su = 1,400 psf from Rev.1 Section 3.2, computing:\n"
        "  • Uniform Net Passive Pressure: pn = 4(1,400) - 3,106 = 5,600 - 3,106 = 2,494.0 psf.\n"
        "  • Unfactored Passive Force: Pp = pn × D = 2,494.0 psf × 6.5 ft = 16,211 lb/ft, acting at mid-embedment El. 722.75.\n"
        "  • Moment Arm About Anchor (El. 745.5): zp = 745.50 - 722.75 = 22.75 ft.\n"
        "  • Ultimate Resisting Passive Moment: MR = 16,211 lb/ft × 22.75 ft = 368,800 ft-lb/ft.\n"
        "  • Factor of Safety Against Driving Moment (MD = 237,293 ft-lb/ft): FStoe = 368,800 / 237,293 = 1.554 ≈ 1.55 ≥ 1.50 (claims OK).\n\n"
        "4.2 Technical Audit Flaw 1 — Fabricated Undrained Shear Strength (su):\n"
        "Kesterline's calculation is completely invalidated by the actual site geotechnical record. Kelbrook Geotechnical Investigation Report KGI-2024-0417 Rev.2 "
        "Section 6.3 explicitly establishes the undrained shear strength of the CL clay aquitard from field vane and unconsolidated-undrained (UU) triaxial tests "
        "on companion undisturbed Shelby-tube samples as Su = 900 to 1,100 psf (mean Su = 1,000 psf). The value of 1,400 psf used by Kesterline has zero basis in "
        "the geotechnical report or laboratory index data. Recalculating the toe stability using the binding geotechnical parameters:\n"
        "  • At Lower Bound (Su = 900 psf): pn = 4(900) - 3,106 = 3,600 - 3,106 = 494.0 psf.\n"
        "    Pp = 494.0 × 6.5 = 3,211.0 lb/ft. MR = 3,211.0 × 22.75 = 73,050 ft-lb/ft.\n"
        "    FStoe = 73,050 / 237,293 = 0.308 ≈ 0.31 << 1.0! (79% capacity deficit below required FS = 1.50).\n"
        "  • At Mean / Representative Baseline (Su = 1,000 psf): pn = 4(1,000) - 3,106 = 4,000 - 3,106 = 894.0 psf.\n"
        "    Pp = 894.0 × 6.5 = 5,811.0 lb/ft. MR = 5,811.0 × 22.75 = 132,197 ft-lb/ft.\n"
        "    FStoe = 132,197 / 237,293 = 0.557 ≈ 0.56 << 1.0! (63% capacity deficit below required FS = 1.50).\n"
        "  • At Upper Bound (Su = 1,100 psf): pn = 4(1,100) - 3,106 = 4,400 - 3,106 = 1,294.0 psf.\n"
        "    Pp = 1,294.0 × 6.5 = 8,411.0 lb/ft. MR = 8,411.0 × 22.75 = 191,350 ft-lb/ft.\n"
        "    FStoe = 191,350 / 237,293 = 0.806 ≈ 0.81 << 1.0! (46% capacity deficit below required FS = 1.50).\n"
        "  • Required Shear Strength for Stability: To achieve the mandatory FS = 1.50 against MD = 237,293 ft-lb/ft, the required resisting moment is "
        "MR,req = 1.50 × 237,293 = 355,940 ft-lb/ft. Required Pp = 355,940 / 22.75 = 15,646 lb/ft, giving pn = 15,646 / 6.5 = 2,407 psf. "
        "Solving 4su - 3,106 = 2,407 yields su,required = 1,378 psf. Because the actual clay strength is 900 to 1,100 psf, the sheet-pile toe FAILS catastrophically "
        "by rotational kick-out under all realistic conditions.\n\n"
        "4.3 Technical Audit Flaw 2 — Perforation of the Clay Aquitard and Artesian Breach:\n"
        "The stratigraphy established in GIR Table 6-1 proves that the CL clay aquitard terminates at El. 720.0, below which lies Stratum 3 (SW-GW dense sand and gravel). "
        "Between subgrade (El. 726.0) and the aquifer top (El. 720.0), the clay is exactly 6.0 ft thick. Kesterline's revised tip elevation at El. 719.5 extends 0.5 ft "
        "BENEATH the clay aquitard, punching directly into the confined artesian gravel aquifer. This introduces two fatal defects:\n"
        "  (a) Applying an undrained cohesive passive formula (pn = 4su - σv0) over an embedment depth D = 6.5 ft is stratigraphically erroneous, as the bottom 0.5 ft "
        "bears in granular outwash.\n"
        "  (b) Driving a steel sheet-pile wall through the impervious aquitard boundary directly violates GIR Section 9.6, which mandates that the confined-aquifer condition "
        "and aquitard behavior of the CL clay must be preserved. Sheet-pile interlocks driven through gravel cannot form a watertight seal. This perforation breaches the "
        "confining barrier around the entire excavation perimeter, creating an open hydraulic pathway for artesian groundwater to pipe upward along the sheet webs, "
        "inducing boiling, loss of ground, and catastrophic basal failure.\n\n"
        "Working Conclusion for Finding 4: The sheet-pile toe embedment check is totally invalid: actual factors of safety range from 0.31 to 0.81 against the required 1.50, "
        "ensuring immediate toe kick-out, and the tip elevation at El. 719.5 breaches the regional artesian aquitard. Therefore, Check R2.4 CANNOT BE CARRIED FORWARD."
    )

    # Finding 5
    add_subsection_heading("Finding 5: Invalid Tieback Ground Anchor Design and Severe Creep / Pullout Risk in Normally-Consolidated Clay (Check R2.5)")
    add_body_p(
        "Reference: KE-L-2026-0713 §R2.5, pp. 3–4; FHWA-IF-99-015 §5.3, Table 4, Table 6; GIR KGI-2024-0417 Rev.2 §6.3, Table 5-1, pp. 12–14.\n\n"
        "5.1 Kesterline details a single row of tieback ground anchors at waler elevation El. 745.5, inclined at α = 20° below horizontal, spaced at s = 6.0 ft centers. "
        "Each anchor has a free length Lf = 25.0 ft and a bond length Lb = 24.0 ft (total length 49.0 ft) installed in a nominal 6.0-in diameter drill hole (dh = 6.0 in = 0.50 ft).\n\n"
        "5.2 Anchor Geometric Horizon Audit:\n"
        "  • Anchor Head: Elevation El. 745.5 ft at the sheet-pile wall (horizontal distance x = 0 ft).\n"
        "  • Free-Length Horizon: Tendon length 25.0 ft at 20° inclination drops vertically Δzfree = 25.0 × sin 20° = 8.55 ft, extending horizontally Δxfree = 25.0 × cos 20° = 23.49 ft. "
        "The top of the bond zone begins at elevation 745.5 - 8.55 = El. 736.95 ft.\n"
        "  • Bond-Length Horizon: Total tendon length 49.0 ft at 20° drops vertically Δztotal = 49.0 × sin 20° = 16.76 ft, extending horizontally Δxtotal = 49.0 × cos 20° = 46.04 ft. "
        "The bottom of the bond zone terminates at elevation 745.5 - 16.76 = El. 728.74 ft.\n"
        "  • Stratigraphic Location: Stratum 2 (Compressible Clay Aquitard) extends from El. 738.0 down to El. 720.0. Therefore, the ENTIRE 24.0 ft bond length (El. 736.95 to El. 728.74) "
        "is located squarely within the normally-consolidated, medium-plasticity CL clay aquitard!\n\n"
        "5.3 Technical Audit Flaw 1 — Gross Misapplication of Granular Soil Bond Stress to Cohesive Clay:\n"
        "In Section R2.5, Kesterline adopts a design unit bond stress of τbond = 20.0 psi (2,880 psf), explicitly citing FHWA-IF-99-015 Table 4. "
        "This is an egregious engineering error. Table 4 of FHWA-IF-99-015 is titled 'Presumptive Ultimate Unit Bond Stress for Ground/Grout Interface of Pressure-Grouted "
        "Anchors in COHESIONLESS Soils' (sand and gravel outwash). For cohesive soils, FHWA-IF-99-015 Table 6 and Section 5.3 govern. In cohesive soils, pressure grouting "
        "cannot fracture normally-consolidated clay to develop granular mechanical interlock. The shear transfer is physically bounded by the undrained shear strength of the clay:\n"
        "  • Soil Undrained Shear Strength: Su = 900 to 1,100 psf = 6.25 to 7.64 psi (mean 6.94 psi).\n"
        "  • Kesterline's Assumed Bond Stress: τbond = 20.0 psi = 2,880 psf.\n"
        "  • Ratio of Assumed Bond Stress to Soil Strength: τbond / Su = 2,880 / 1,000 = 2.88! Kesterline assumes an ultimate bond stress nearly THREE TIMES the actual "
        "shear failure strength of the host soil formation! The ground will shear cylindrically at the borehole boundary at a stress of ~6.9 psi long before 20 psi could ever be mobilized.\n\n"
        "5.4 Recalculation of Ultimate Anchor Bond Capacity (Qult):\n"
        "Under FHWA-IF-99-015 Section 5.3, straight-shafted or pressure-grouted anchors in cohesive soils develop ultimate capacity governed by Qult = π × dh × Lb × αsu, "
        "where α ≤ 0.50 for normally-consolidated clays, or presumptive bond stresses of 5.0 to 10.0 psi (and subject to severe progressive creep):\n"
        "  • Realistic Cohesive Bond Stress (τ = 5.0 psi per FHWA Table 6): Qult = π × (6.0 in) × (24 ft × 12 in/ft) × 5.0 psi = 27,143 lb = 27.1 kips.\n"
        "  • Upper Bound at 100% of Undrained Shear Strength (τ = 6.94 psi, Su = 1,000 psf): Qult = π × 6.0 × 288 × 6.944 psi = 37,700 lb = 37.7 kips.\n"
        "  • Comparison Against Kesterline Design Load (Tdesign = 56.2 kips): The actual ultimate capacity (27.1 to 37.7 kips) is far below the design working load! "
        "The true factor of safety is FS = 27.1 / 56.2 = 0.48 to 37.7 / 56.2 = 0.67 (both << 1.0!). Every anchor will pull out under service load.\n"
        "  • Proof Testing Failure: Kesterline specifies a proof test to 1.33 × 56.2 = 74.8 kips. Since anchor capacity cannot exceed 38 kips, 100% OF THE PRODUCTION "
        "ANCHORS WILL FAIL PROOF TESTING by pullout or excessive creep exceeding PTI DC35.1 tolerances (0.04 in/log cycle).\n\n"
        "5.5 Technical Audit Flaw 2 — Understated Anchor Design Reaction (Th):\n"
        "Kesterline derived the required horizontal anchor reaction as Th = PA - Pp,allow = 19,610 - 10,807 = 8,803 lb/ft, crediting an allowable passive toe resistance "
        "of 10,807 lb/ft (based on the invalid su = 1,400 psf). When actual passive resistance is credited (Pp,allow = 5,811 / 1.50 = 3,874 lb/ft at Su = 1,000 psf), "
        "the required anchor reaction jumps to Th = 19,610 - 3,874 = 15,736 lb/ft. For 6-ft spacing at 20°, the actual required design load is:\n"
        "  Tdesign,true = (15,736 lb/ft × 6.0 ft) / cos 20° = 94,416 / 0.93969 = 100,476 lb = 100.5 kips per anchor!\n"
        "Against the true required anchor load of 100.5 kips, the 24-ft anchor in clay (capacity 27.1 kips) has an actual factor of safety of FS = 27.1 / 100.5 = 0.27!\n\n"
        "Working Conclusion for Finding 5: The tieback ground anchor design is invalid and non-functional. It misapplies granular bond stresses to normally-consolidated clay, "
        "exceeds the soil's ultimate shear strength by 288%, and understates anchor demand by 44%. Anchors will fail proof testing and pull out. "
        "Therefore, Check R2.5 CANNOT BE CARRIED FORWARD."
    )

    # Finding 6
    add_subsection_heading("Finding 6: Structural Sensitivity and Invalidation of Sheet-Pile Flexural Check (Check R2.6)")
    add_body_p(
        "Reference: KE-L-2026-0713 §R2.6, p. 4; AISC 360-16 Chapter F; Submittal 31-SH-B Rev.1 §11.2, pp. 16–17.\n\n"
        "6.1 Section R2.6 specifies PZ-35 hot-rolled sheet piling (ASTM A572 Grade 50, Fy = 50 ksi), with elastic section modulus Sx = 48.5 in³/ft of wall. "
        "Allowable flexural stress per AISC 360-16 is Fb = 0.60 Fy = 30.0 ksi. The allowable flexural capacity is:\n"
        "  Mallow = (Fb × Sx) / 12 = (30.0 ksi × 48.5 in³/ft) / 12 = 121.25 kip-ft/ft.\n\n"
        "6.2 Kesterline computes a maximum span bending moment of Mmax = 62.4 kip-ft/ft at El. 733.1 (point of zero shear), reporting a factor of safety "
        "FSflex = 121.25 / 62.4 = 1.94 ≥ 1.50 (claims OK). Independent beam-statics analysis confirms that for an applied anchor reaction of Th = 8,803 lb/ft, "
        "accumulated active pressure reaches 8,803 lb/ft at depth z = 16.87 ft below top (El. 733.13), producing Mmax = 62.41 kip-ft/ft.\n\n"
        "6.3 The structural flaw in Check R2.6 is that its demand is entirely dependent on the unachievable anchor reaction of Th = 8,803 lb/ft and the invalid "
        "passive toe resistance of Finding 4. A sensitivity analysis demonstrating the effect of realistic load redistribution shows:\n"
        "  • If Th = 10,000 lb/ft: Zero shear occurs at El. 732.18; Mmax = 77.80 kip-ft/ft (FS = 1.56).\n"
        "  • If Th = 12,000 lb/ft: Zero shear occurs at El. 730.71; Mmax = 105.96 kip-ft/ft (FS = 1.14 < 1.50).\n"
        "  • If Th = 14,000 lb/ft: Zero shear occurs at El. 729.35; Mmax = 136.92 kip-ft/ft (FS = 0.88 < 1.0 — steel overstressed!).\n"
        "  • If Th = 15,354 lb/ft (Rev.1 anchor reaction required under true passive toe): Zero shear occurs at El. 728.49; Mmax = 159.38 kip-ft/ft (FS = 0.76 — structural failure!).\n"
        "Furthermore, as the deficient toe kicks out, the wall acts as a propped cantilever with a yielding base, shifting peak positive moments downward and magnifying "
        "stresses. The waler beam ((2) MC 12×50 channels spanning 6 ft) will likewise be subjected to more than double its design load.\n\n"
        "Working Conclusion for Finding 6: While the PZ-35 Grade 50 section properties and allowable limit (121 kip-ft/ft) are correct, the flexural demand is coupled "
        "to defective toe and anchor boundaries. Under actual site load redistribution, bending demand can exceed 150 kip-ft/ft, overstressing the section. "
        "Therefore, Check R2.6 CANNOT BE CARRIED FORWARD AS IT STANDS."
    )

    # Finding 7
    add_subsection_heading("Finding 7: Unrealistic Wall Deflection Estimates and Defective Piezometer Action Limits (Check R2.7)")
    add_body_p(
        "Reference: KE-L-2026-0713 §R2.7, p. 4; Submittal 31-SH-B Rev.1 §12, p. 18; CB-DBM-001 Rev.2 §6.2.\n\n"
        "7.1 Kesterline estimates maximum lateral wall deflection at δmax = 1.3 in at El. 738.0, comparing it to an allowable criterion of H/200 = 288 / 200 = 1.44 in "
        "(claims OK). This prediction is based on the Broms simplified beam-on-elastic-foundation analog, which presumes a rigid, unyielding anchor support and full "
        "passive toe fixity. In reality, because the tieback anchors are bonded in normally-consolidated clay subject to continuous shear creep, and because the toe "
        "passive resistance is deficient by 63%, anchor head yield and basal kick-out will cause lateral wall deflections far in excess of the 1.44 in allowable limit.\n\n"
        "7.2 Defective Construction Piezometer Action Limit: Section R2.7 establishes a mandatory stop-work trigger if piezometers VW-B1 through VW-B3 read above El. 727.0. "
        "As established in Finding 3, at El. 727.0, artesian uplift is u = 7.0 ft × 62.4 pcf = 436.8 psf, reducing the factor of safety against base heave to "
        "FSheave = 648.0 / 436.8 = 1.48, which directly violates the DBM §6.2 contractual minimum of FS ≥ 1.50. The stop-work action level must be set no higher than "
        "El. 726.5 to prevent the excavation from operating in a non-conforming, dangerous state.\n\n"
        "Working Conclusion for Finding 7: Deflection predictions are unrealistic and ignore anchor creep and toe displacement, while the piezometer trigger violates DBM §6.2. "
        "Therefore, Check R2.7 CANNOT BE CARRIED FORWARD AS IT STANDS."
    )

    # Finding 8
    add_subsection_heading("Finding 8: Comprehensive Assessment of Impact on Permanent Work Already Built at Block B")
    add_body_p(
        "Reference: Drawings S-101 Rev.4, S-201 Rev.4, A-501 Rev.2; Calculations CB-GEO-004 Rev.0, CB-STR-011 Rev.0; Field Records RBC-BB-PIR-2025, RB-FPR-BB-2025; "
        "GIR KGI-2024-0417 Rev.2 §8.1, §8.3, §9.3, §9.5, pp. 15–20.\n\n"
        "8.1 Permanent Work Already Constructed at Block B:\n"
        "The project record documents extensive permanent substructure work already completed within the Block B footprint:\n"
        "  (a) Engineered Structural Fill Pad: 12.0 ft of compacted structural fill (El. 738.0 to El. 750.0) placed in 14 controlled lifts between 10/06/2025 and 11/02/2025 (Record RB-FPR-BB-2025).\n"
        "  (b) Deep Foundation Piles: 48 production closed-end steel pipe piles (16-in OD, 0.500-in wall, ASTM A252 Gr. 3, 62 ft nominal length, P-1 to P-48) driven from working grade El. 750.0 "
        "between 11/06/2025 and 11/21/2025 to final set in the dense SW-GW aquifer (tip elevations El. 686.0 to 690.0) (Record RBC-BB-PIR-2025).\n"
        "  (c) Reinforced Concrete Basement Mat: 3.0-ft thick continuous raft mat (underside El. 731.5, top El. 734.5, Mix 03-CD-A, 5,000 psi) cast on 01/12/2026 across Blocks A and B (Sheet S-101 Rev.4).\n"
        "  (d) Substructure Walls and Superstructure Framing: Exterior basement walls, columns, and Level-2 elevated concrete deck completed during May–June 2026.\n\n"
        "8.2 Severe Physical, Geotechnical, and Structural Impacts of the Plant-Room Excavation and Depressurization:\n"
        "Releasing the Block B plant-room excavation under the proposed shoring and dewatering scheme would have severe, potentially catastrophic consequences for these completed permanent works:\n\n"
        "  1. Direct Loss of Foundation Pile Shaft Resistance: In the EOR's governing pile design calculation (CB-GEO-004 Rev.0 Sheet 3), the allowable pile capacity "
        "of Qall = 240 kips (against design service load Qservice = 180 kips) directly relies on Qs,upper = 85.0 kips of ultimate shaft resistance along the upper 30 ft of pile "
        "(El. 750.0 to El. 720.0), comprising 10 kips in the fill and 75 kips in the clay. Excavating the plant room to El. 726.0 physically removes 24.0 ft of soil and confining overburden. "
        "For any piles located within or immediately adjacent to the 68 ft × 44 ft plant room, this upper shaft resistance is completely destroyed. Without Qs,upper, ultimate pile capacity "
        "drops from 480 kips to Qult = Qb + Qs,lower = 260 + 135 = 395 kips. Applying the required factor of safety FS = 2.0, allowable capacity drops to Qall = 395 / 2.0 = 197.5 kips. "
        "This reduces the safety margin to a precarious 1.09, leaving zero margin for downdrag, group interaction, or construction loading.\n\n"
        "  2. Unbraced Pile Column Length and Buckling Vulnerability: Piles within the plant-room footprint will have their top 24.0 ft of lateral soil embedment removed. "
        "These piles will become tall, unbraced structural steel columns. They have not been designed for unbraced column buckling under the 180 kip service load, nor for lateral earth "
        "or construction equipment impact loads during excavation.\n\n"
        "  3. Massive Additional Downdrag (Negative Skin Friction) Induced by Aquifer Depressurization: The 18-ft thick CL clay aquitard is normally-consolidated (OCR ≈ 1.0) "
        "and currently consolidating under the 12-ft fill pad surcharge. Depressurizing the underlying confined SW-GW aquifer by 11.5 ft (lowering head from El. 738.0 to El. 726.5) "
        "induces downward hydraulic drainage out of the clay base, reducing pore water pressures and increasing vertical effective stress throughout the clay by up to "
        "Δσ' = γw × Δh = 62.4 × 11.5 = 717.6 psf. This dramatic stress increase will accelerate virgin consolidation settlement along the Cc = 0.28 slope. As the clay settles downward "
        "relative to the rigid end-bearing pipe piles, it will impose MASSIVE DOWNDRAG (negative skin friction) along the entire pile perimeter. In accordance with GIR Sections 8.1, 8.3, "
        "and 9.5, downdrag acts as an ADDED AXIAL LOAD on the pile. The combination of lost positive shaft resistance and huge added downdrag will severely overload the Block B piles "
        "beyond their structural and geotechnical capacity, threatening pile plunge failure and foundation settlement.\n\n"
        "  4. Regional Subsidence and Differential Settlement of the Existing Basement Mat: Confined aquifer pumping cannot be confined to the pit footprint; it establishes "
        "a wide regional cone of depression extending beneath the entire completed Blocks A and B basement mat (El. 731.5 to 734.5) and adjacent Block C footings. "
        "Consolidation of the clay beneath the mat will induce regional subsidence and differential settlement. The basement mat is a continuous 3.0-ft raft founded on upper sand "
        "at Block A and supported on piles at Block B. Differential movement between the pile-supported and unpiled zones will produce severe flexural stresses in the completed mat, "
        "exceeding its cracking moment, tearing the positive-side waterproofing membrane (Sheet A-501), rupturing hydrophilic waterstops at construction joints B-2, F-2, and K-5, "
        "and inducing uncontrolled basement flooding and structural cracking.\n\n"
        "  5. Risk of Catastrophic Piping and Basal Loss of Ground Beneath the Mat: By setting the sheet-pile toe at El. 719.5, Kesterline penetrates 0.5 ft into the artesian aquifer "
        "directly adjacent to the basement mat foundation. If artesian groundwater pipes upward along the perforated sheet line, or if relief-well pumping fails, the resulting hydraulic "
        "boiling will undermine the soil support beneath the edge of the basement mat, threatening catastrophic bearing failure and collapse of the adjacent building perimeter.\n\n"
        "Working Conclusion for Finding 8: The proposed excavation releases mechanism of severe damage to permanent works: stripping pile shaft resistance, creating 24-ft unbraced "
        "pile columns, inducing massive depressurization downdrag, and causing differential settlement and waterproofing failure of the completed basement mat and Block C footings."
    )

    # Finding 9: Summary Table
    add_subsection_heading("Finding 9: Summary Evaluation of Design Checks (Carried Forward vs. Not Carried Forward)")
    add_body_p(
        "A rigorous engineering evaluation of the seven principal design verifications presented in Submittal 31-SH-B Revision 2 Supplement (KE-L-2026-0713) "
        "is summarized in Table 1 below, identifying whether each check can be carried forward as it stands or cannot be carried forward:"
    )

    # Create Table 1
    table1 = doc.add_table(rows=8, cols=5)
    table1.alignment = WD_TABLE_ALIGNMENT.CENTER
    table1.autofit = False
    set_table_borders(table1)

    t1_headers = ["Section", "Design Verification Check", "Demand / Working Condition", "Capacity / Criterion", "Status / Disposition"]
    col_w1 = [Inches(0.7), Inches(1.8), Inches(1.6), Inches(1.5), Inches(1.15)]

    hdr_row = table1.rows[0]
    for c_idx, h_text in enumerate(t1_headers):
        cell = hdr_row.cells[c_idx]
        cell.width = col_w1[c_idx]
        set_cell_shading(cell, "003366")
        set_cell_margins(cell, top=100, bottom=100, left=80, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(255, 255, 255)

    t1_data = [
        ("R2.1", "Relief-Well Depressurization (4 × 8-in wells)", "Drawdown Δh = 11.5 ft (El. 738.0 to El. 726.5)", "Target head ≤ El. 726.5; 72-hr hold", "CANNOT BE CARRIED FORWARD\n(No dewatering plan, no backup power, no hydrogeology)"),
        ("R2.2", "Excavation Base Heave (6.0 ft clay plug)", "u = 405.6 psf (pumped); u = 1,123 psf (unpumped)", "0.9W = 648 psf; DBM §6.2 req. FS ≥ 1.50", "CANNOT BE CARRIED FORWARD\n(Ambient FS = 0.58; trigger El. 727.0 gives FS = 1.48)"),
        ("R2.3", "Layered Effective-Stress & Hydrostatic Loading", "PA = 19,610 lb/ft; MD = 237,293 ft-lb/ft", "Mechanically correct layered integration", "CARRIED FORWARD AS IT STANDS\n(Verified and compliant)"),
        ("R2.4", "Sheet-Pile Toe Embedment (D = 6.5 ft to El. 719.5)", "MD = 237,293 ft-lb/ft; σv0 = 3,106 psf", "pn = 4su - σv0; req. FS ≥ 1.50", "CANNOT BE CARRIED FORWARD\n(Actual FS = 0.31–0.81 at true su; breaches aquitard)"),
        ("R2.5", "Tieback Ground Anchors (El. 745.5, 20°, 24 ft bond)", "Tdesign = 56.2 kips (actual req. 100.5 kips)", "Presumptive τ = 20 psi; Qult = 108.6 kips", "CANNOT BE CARRIED FORWARD\n(Bond in clay; true Qult = 27–38 k; FS < 1.0; creep fail)"),
        ("R2.6", "Sheet-Pile Structural Bending (PZ-35, Gr. 50)", "Mmax = 62.4 kip-ft/ft at El. 733.1 (with Th=8.8k)", "Mallow = 121.2 kip-ft/ft; req. FS ≥ 1.50", "CANNOT BE CARRIED FORWARD\n(Demand coupled to invalid toe; true Mmax > 150 k-ft)"),
        ("R2.7", "Wall Deflection & Piezometer Trigger", "Predicted δ = 1.3 in; trigger > El. 727.0", "Allowable H/200 = 1.44 in; hold head ≤ 726.5", "CANNOT BE CARRIED FORWARD\n(Ignores creep/toe yield; trigger drops heave FS < 1.50)")
    ]

    for r_idx, row_data in enumerate(t1_data):
        row = table1.rows[r_idx + 1]
        bg_col = "F9FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = col_w1[c_idx]
            set_cell_shading(cell, bg_col)
            set_cell_margins(cell, top=70, bottom=70, left=70, right=70)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            if c_idx == 4:
                r.bold = True
                if "CARRIED FORWARD AS IT STANDS" in val:
                    r.font.color.rgb = RGBColor(0, 102, 0) # Green
                else:
                    r.font.color.rgb = RGBColor(153, 0, 0) # Red

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(4)
    p_sp.paragraph_format.space_after = Pt(4)

    # Finding 10: Deliverables
    add_subsection_heading("Finding 10: Requirements to be Produced Before Excavation Can Start and Responsible Parties")
    add_body_p(
        "Before the contractual hold-point on the Block B plant-room excavation can be released and before any excavation equipment touches the site, "
        "the following specific engineering and operational deliverables must be produced, formally reviewed, and verified by the designated parties:"
    )

    reqs = [
        ("1. Delegated Shoring Designer (Kesterline Engineering, PC): ",
         "Must prepare, seal, and submit a complete Support of Excavation Resubmittal Package (Submittal 31-SH-B Rev.3) providing:\n"
         "  (a) Revised Toe Embedment Analysis: Recalculate passive toe resistance using the binding undrained shear strength (Su = 900 to 1,100 psf per GIR §6.3) "
         "or drained parameters, demonstrating an authentic rotational and translational factor of safety FS ≥ 1.50 without aquitard perforation.\n"
         "  (b) Revised Toe Elevation and Aquitard Protection: Re-establish the sheet-pile tip elevation to terminate safely within the clay aquitard strictly ABOVE "
         "El. 720.0 (e.g. at or above El. 720.5), completely eliminating penetration into the SW-GW aquifer, or design a fully sealed, interlocking cutoff system "
         "conforming to GIR Section 9.6.\n"
         "  (c) Redesigned Lateral Support System: Replace the unviable clay tieback anchors with an engineered internal lateral bracing system (corner struts, cross-lot braces, "
         "or inclined rakers bearing on sacrificial footings/mats), or design an engineered multi-tier ground anchor system extending into competent bearing strata with "
         "realistic cohesive bond stresses (τ ≤ 5 psi), mandatory performance and extended creep testing per PTI DC35.1, and proof testing to 133% of design load.\n"
         "  (d) Re-check of PZ-35 Section and Walers: Re-verify sheet-pile flexural and shear stresses and waler sizing under the revised, balanced anchor and strut reactions.\n"
         "  (e) Revised Deflection and Trigger Criteria: Re-estimate lateral wall deflection incorporating actual support stiffness, and reset the piezometer stop-work trigger "
         "to strictly hold the confined aquifer head at or below El. 726.5 to guarantee FS ≥ 1.50 at all times."),
        
        ("2. General Contractor (Rowan Bay Constructors, Inc.) and Qualified Dewatering Subcontractor: ",
         "Must prepare, seal, and submit a standalone Block B Dewatering and Groundwater Control Plan (Submittal 31-DW-A Rev.2) providing:\n"
         "  (a) Hydrogeologic Pumping Model and Well Sizing: Detailed hydrogeologic calculations, well depth, screen slot sizing, filter pack gradation, and pumping capacity "
         "demonstrating that the relief-well system will achieve and maintain head ≤ El. 726.5 across the entire pit.\n"
         "  (b) Mandatory 100% Mechanical and Electrical Redundancy: Detailed specifications for 100% standby pump capacity piped in place and an on-site automatic-start "
         "emergency backup diesel generator with an Automatic Transfer Switch (ATS) capable of full load transfer within 10 seconds of line power interruption.\n"
         "  (c) Environmental Permitting: Formal Ohio EPA NPDES discharge permit authorization and City of Columbus storm sewer discharge approvals, including sediment tanks "
         "and filtration systems to control turbidity and total suspended solids.\n"
         "  (d) Comprehensive Instrumentation and Monitoring Array: Real-time automated data-logging array comprising vibrating-wire piezometers (VW-B1 to B3), optical survey targets "
         "on the sheet-pile wall and adjacent basement mat, deep inclinometer casings, and settlement monitoring points on the Block B pile caps and Block C footings, "
         "with established Action Levels (Threshold, Alarm, Stop-Work)."),
        
        ("3. Structural Engineer of Record (Calloway Braddock Structural Engineers, LLC / Gregory Nash, PE): ",
         "Must prepare, seal, and issue a formal Foundation Impact & Pile Re-Evaluation Engineering Assessment providing:\n"
         "  (a) Re-evaluation of the 48 Block B Pipe Piles: Structural and geotechnical re-analysis of the pipe piles accounting for the complete loss of upper shaft resistance "
         "(Qs,upper = 85 kips) over the 24-ft excavated depth, column buckling check over the 24-ft unbraced length, and evaluation of added downdrag loads induced by confined "
         "aquifer depressurization and fill consolidation, verifying that pile utilization remains ≤ 1.0 with FS ≥ 2.0.\n"
         "  (b) Differential Settlement Assessment for Basement Mat and Block C: Structural analysis of the completed 3.0-ft basement mat, pile caps, and adjacent Block C footings "
         "under the predicted regional drawdown cone, confirming that differential settlement remains within the 0.5 in contract tolerance and will not compromise structural "
         "integrity or rupture waterproofing membrane/waterstops.\n"
         "  (c) Submittal Review and Written Concurrence: Formal EOR review and concurrence on Submittal 31-SH-B Rev.3 and Submittal 31-DW-A Rev.2."),
        
        ("4. Geotechnical Engineer of Record (Kelbrook Geotechnical, Inc.): ",
         "Must issue a formal Geotechnical Review and Concurrence Memorandum confirming that the revised shoring embedment, relief-well design, drawdown cone, "
         "settlement predictions, and aquitard protection measures fully conform to Report KGI-2024-0417 Rev.2.")
    ]
    for prefix, body in reqs:
        add_body_p(body, bold_prefix=prefix, bullet=True, space_after=3)

    # Finding 11: Schedule Impact
    add_subsection_heading("Finding 11: Direct Schedule Impact on the Planned 08/10/2026 Excavation Start")
    add_body_p(
        "11.1 The General Contractor's master schedule sets the start of the Block B plant-room excavation for 08/10/2026. "
        "As established in this memorandum, Item 048 cannot be verified on the basis of Submittal 31-SH-B Rev.1 and Rev.2 Supplement KE-L-2026-0713. "
        "Under the contractual hold-point procedure and the Owner's Directive of 07/06/2026, the excavation CANNOT START on 08/10/2026 and MUST BE RESCHEDULED.\n\n"
        "11.2 The extensive technical, engineering, permitting, and operational prerequisites identified in Finding 10—including redesign of the shoring toe and lateral support (Rev.3), "
        "preparation of a full dewatering plan with pumping tests and hydrogeologic modeling (31-DW-A Rev.2), procurement of an Ohio EPA NPDES discharge permit, installation and "
        "testing of emergency generators, EOR re-evaluation of the 48 foundation piles and mat differential settlement, and multidisciplinary review cycles—will require an estimated "
        "four (4) to six (6) weeks to complete. The planned 08/10/2026 start date is entirely unachievable without compromising project safety and structural integrity. "
        "The Contractor must immediately revise its Package A construction schedule, push back the plant-room excavation milestone, and focus resources on resolving the engineering "
        "deficiencies identified herein."
    )

    # SECTION 5: CONCLUSION AND RECOMMENDATION
    add_section_heading("5.  CONCLUSION AND RECOMMENDATION")
    add_body_p(
        "5.1 Verification Determination: Submittal 31-SH-B Rev.1 as supplemented by Revision 2 Supplement KE-L-2026-0713 is NOT VERIFIED. "
        "While Check R2.3 (layered lateral earth and hydrostatic loading above subgrade) is mechanically correct and verified, the submittal is fundamentally defective "
        "in its toe embedment analysis (FS = 0.31 to 0.81 at true site shear strength), violates the contract geotechnical baseline by breaching the artesian clay aquitard at El. 719.5, "
        "grossly miscalculates tieback ground anchor bond capacity in normally-consolidated clay (exceeding soil shear strength by 288% and risking immediate pullout/creep failure), "
        "proposes an unengineered relief-well scheme lacking standby power redundancy and NPDES permitting, and completely fails to evaluate the severe loss of pile capacity, "
        "unbraced column length, added downdrag, and basement mat differential settlement imposed on permanent works already built at Block B."
    )
    add_body_p(
        "5.2 Register Status: Item 048 on the Package A Review Comment and Verification Register CANNOT BE CLOSED and SHALL REMAIN OPEN. "
        "In accordance with Thelbridge verification conventions, items are closed only when verified. Item 048 shall retain the status 'Open' until all required deliverables "
        "set forth in Finding 10 are submitted, reviewed, and fully verified."
    )
    add_body_p(
        "5.3 Register Response: The following exact text shall be entered in the Package A Review Comment and Verification Register under the name of Adrian Vance, dated 07/20/2026:"
    )

    # Callout Box for Register Response
    register_text = [
        "REGISTER ITEM 048 — VERIFICATION DISPOSITION AND RESPONSE",
        "Discipline: Geotechnical / Structural  |  Category: Design  |  Thread: Item 048",
        "Response Date: 07/20/2026  |  Response By: Adrian Vance, PE (Thelbridge)",
        "Disposition: NOT VERIFIED  |  Status: Open  |  Verification Date: —",
        "",
        "Response / Disposition Text:",
        "NOT VERIFIED. Submittal 31-SH-B Rev.1 as supplemented by Rev.2 Engineering Supplement (KE-L-2026-0713, dated 07/13/2026) has been audited against the project record, boring logs B-01 through B-09, GIR KGI-2024-0417 Rev.2, DBM CB-DBM-001 Rev.2, and permanent works records. Check R2.3 (layered lateral thrust PA = 19,610 lb/ft, MD = 237,293 ft-lb/ft) is mechanically verified and carried forward. However, the balance of the shoring design fails contract compliance and cannot be verified: (1) Toe embedment check R2.4 is rejected: adopts an unsubstantiated su = 1,400 psf whereas logged site baseline is su = 900–1,100 psf (mean 1,000 psf per GIR §6.3); actual rotational factor of safety is FStoe = 0.31 to 0.81 (against FS ≥ 1.50 required), indicating immediate toe kick-out. Furthermore, tip elevation El. 719.5 breaches the base of the clay aquitard (El. 720.0), violating GIR §9.6 and risking artesian piping. (2) Tieback anchor design R2.5 is rejected: bond length (El. 736.95 to 728.74) lies entirely within normally-consolidated CL clay; adopting presumptive bond stress τ = 20 psi from FHWA Table 4 (cohesionless soils) exceeds the soil's undrained shear strength (6.9 psi) by 288%; actual bond capacity is only 27.1–37.7 kips against 56.2 kip design load (and actual required load of 100.5 kips), resulting in FS < 1.0 and certain creep/pullout failure. (3) Active relief-well depressurization R2.1 and heave check R2.2 are rejected as an incomplete means: lacks hydrogeologic modeling, lacks mandatory 100% standby pump and automatic-start generator redundancy (Spec 31 23 19), lacks Ohio EPA NPDES permits, and stop-work trigger at El. 727.0 drops heave FS to 1.48 (< 1.50). (4) Physical impacts on permanent work already built at Block B are unaddressed: excavation removes 24 ft of embedment, destroying 85 kips of upper shaft resistance per pile (CB-GEO-004), leaving piles unbraced, while 11.5 ft aquifer drawdown accelerates clay consolidation, inducing massive additional downdrag on piles and threatening differential settlement, cracking, and waterproofing failure of the completed 3.0-ft basement mat and Block C footings. Mandatory prerequisites before excavation release: (a) Kesterline must submit Submittal 31-SH-B Rev.3 correcting toe embedment (su = 1,000 psf, tips above El. 720.0) and replacing clay tiebacks with internal bracing/rakers; (b) Contractor must submit dedicated Dewatering Submittal 31-DW-A Rev.2 with pumping analysis, standby generators, and NPDES permit; (c) SEOR (Calloway Braddock) must issue formal pile capacity and mat differential settlement re-evaluation; (d) Geotechnical EOR concurrence. The planned 08/10/2026 excavation start cannot proceed and must be rescheduled. Status remains Open. Reference: Verification Memorandum Thelbridge_Verification_Memo_Item048_BlockB.docx dated 07/20/2026."
    ]
    make_callout_box(doc, register_text[1:], title=register_text[0], border_color="990000", bg_color="FDF7F7")

    add_body_p(
        "5.4 Recommendation and Action Required: It is recommended that the University Program Director formally transmit this memorandum to the General Contractor "
        "(Rowan Bay Constructors, Inc.), the Delegated Designer (Kesterline Engineering, PC), and the Structural Engineer of Record (Calloway Braddock Structural Engineers, LLC). "
        "The Contractor should be formally notified that the 08/10/2026 excavation hold-point remains in full effect; that no excavation equipment may mobilize for below-grade "
        "work at Block B; that Submittal 31-SH-B Rev.3 and Submittal 31-DW-A Rev.2 must be prepared in accordance with Finding 10; that the SEOR must complete the deep pile "
        "and basement mat re-evaluation; and that the Package A master schedule must be updated to reflect the necessary postponement of the Block B plant-room excavation."
    )

    # Spacing before signature block
    p_sig_space = doc.add_paragraph()
    p_sig_space.paragraph_format.space_before = Pt(12)
    p_sig_space.paragraph_format.space_after = Pt(2)

    # Signature Block
    sig_p1 = doc.add_paragraph()
    sig_p1.paragraph_format.space_before = Pt(0)
    sig_p1.paragraph_format.space_after = Pt(1)
    sig_p1.paragraph_format.keep_with_next = True
    r_s1 = sig_p1.add_run("Adrian Vance, PE")
    r_s1.bold = True
    r_s1.font.name = "Calibri"
    r_s1.font.size = Pt(10)

    sig_p2 = doc.add_paragraph()
    sig_p2.paragraph_format.space_before = Pt(0)
    sig_p2.paragraph_format.space_after = Pt(1)
    sig_p2.paragraph_format.keep_with_next = True
    r_s2 = sig_p2.add_run("Project Engineer (Structural/Geotechnical)")
    r_s2.font.name = "Calibri"
    r_s2.font.size = Pt(10)

    sig_p3 = doc.add_paragraph()
    sig_p3.paragraph_format.space_before = Pt(0)
    sig_p3.paragraph_format.space_after = Pt(1)
    sig_p3.paragraph_format.keep_with_next = True
    r_s3 = sig_p3.add_run("Thelbridge Project Management Services - Owner's Representative")
    r_s3.font.name = "Calibri"
    r_s3.font.size = Pt(10)

    sig_p4 = doc.add_paragraph()
    sig_p4.paragraph_format.space_before = Pt(0)
    sig_p4.paragraph_format.space_after = Pt(0)
    r_s4 = sig_p4.add_run("07/20/2026")
    r_s4.font.name = "Calibri"
    r_s4.font.size = Pt(10)

    # Save to file
    out_path = "/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx"
    doc.save(out_path)
    print(f"Document successfully created and saved at: {out_path}")

if __name__ == "__main__":
    create_memo_document()
