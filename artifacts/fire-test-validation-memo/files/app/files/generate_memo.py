import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_validation_memo(output_path):
    doc = docx.Document()
    
    # Page setup - Standard 1 inch margins
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)
        
        # Header & Footer setup
        header = s.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("THE CFD ME  |  CFDME-2025-041  |  Validation Memorandum (ASTM E119)")
        hrun.font.name = "Calibri"
        hrun.font.size = Pt(8.5)
        hrun.font.color.rgb = RGBColor(0x7F, 0x8C, 0x8D)
        
        footer = s.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        frun1 = fp.add_run("CFDME-2025-041-MEMO-VAL-01 rev A  |  Confidential — Internal Peer Review Record")
        frun1.font.name = "Calibri"
        frun1.font.size = Pt(8.5)
        frun1.font.color.rgb = RGBColor(0x7F, 0x8C, 0x8D)
        
    # Styles definition
    styles = doc.styles
    normal_style = styles['Normal']
    normal_font = normal_style.font
    normal_font.name = 'Calibri'
    normal_font.size = Pt(10.5)
    normal_font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    # Color Palette
    HEX_PRIMARY = "1B365D"      # Navy
    HEX_SECONDARY = "2C3E50"    # Dark Slate
    HEX_LIGHT_BG = "F4F6F9"     # Light Table Row Fill
    HEX_CALLOUT_BG = "F0F4F8"   # Callout Box Fill
    HEX_BORDER = "D1D5DB"       # Light Grey Border
    HEX_ALERT_BG = "FDF2E9"     # Warm Warning Tint
    HEX_ALERT_BORDER = "D35400" # Warm Warning Border

    COLOR_PRIMARY = RGBColor(0x1B, 0x36, 0x5D)
    COLOR_SECONDARY = RGBColor(0x2C, 0x3E, 0x50)
    COLOR_CHARCOAL = RGBColor(0x22, 0x22, 0x22)
    COLOR_MUTED = RGBColor(0x55, 0x55, 0x55)
    COLOR_RED = RGBColor(0x90, 0x1A, 0x1E)

    # Helper XML functions
    def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def set_cell_shading(cell, color_hex):
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
        cell._tc.get_or_add_tcPr().append(shd)

    def set_table_borders(table, color="D1D5DB", sz="4", val="single"):
        tblPr = table._tbl.tblPr
        borders = parse_xml(f'''
            <w:tblBorders {nsdecls("w")}>
                <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
                <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
                <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
                <w:insideV w:val="none"/>
                <w:left w:val="none"/>
                <w:right w:val="none"/>
            </w:tblBorders>
        ''')
        tblPr.append(borders)

    def format_heading(text, level=1):
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Calibri'
        if level == 1:
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(4)
            run.font.size = Pt(14)
            run.font.color.rgb = COLOR_PRIMARY
        elif level == 2:
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(3)
            run.font.size = Pt(12)
            run.font.color.rgb = COLOR_SECONDARY
        elif level == 3:
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            run.font.size = Pt(10.5)
            run.font.color.rgb = COLOR_MUTED
        return p

    def add_callout(text, title=None, fill_hex=HEX_CALLOUT_BG, border_color=HEX_PRIMARY, italic=False):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.columns[0].width = Inches(6.5)
        cell = tbl.rows[0].cells[0]
        set_cell_shading(cell, fill_hex)
        set_cell_margins(cell, top=140, bottom=140, left=200, right=160)
        
        borders = parse_xml(f'''
            <w:tblBorders {nsdecls("w")}>
                <w:top w:val="none"/>
                <w:bottom w:val="none"/>
                <w:insideH w:val="none"/>
                <w:insideV w:val="none"/>
                <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>
                <w:right w:val="none"/>
            </w:tblBorders>
        ''')
        tbl._tbl.tblPr.append(borders)
        
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        if title:
            trun = p.add_run(title + "\n")
            trun.bold = True
            trun.font.name = "Calibri"
            trun.font.size = Pt(10.5)
            trun.font.color.rgb = COLOR_PRIMARY
        mrun = p.add_run(text)
        mrun.font.name = "Calibri"
        mrun.font.size = Pt(10)
        mrun.font.italic = italic
        mrun.font.color.rgb = COLOR_CHARCOAL
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # ---------------------------------------------------------
    # DOCUMENT HEADER
    # ---------------------------------------------------------
    p_firm = doc.add_paragraph()
    p_firm.paragraph_format.space_before = Pt(0)
    p_firm.paragraph_format.space_after = Pt(2)
    r_firm = p_firm.add_run("THE CFD ME   |   THE CFD MECHANICAL ENGINEER, LLC")
    r_firm.bold = True
    r_firm.font.size = Pt(11)
    r_firm.font.color.rgb = COLOR_PRIMARY
    
    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(12)
    r_sub = p_sub.add_run("4820 E River Rd, Suite 220, Tucson, AZ 85718  |  Engineering Registration AZ PE #48213")
    r_sub.font.size = Pt(9)
    r_sub.font.color.rgb = COLOR_MUTED

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(12)
    r_title = p_title.add_run("MEMORANDUM — TECHNICAL VALIDATION EVALUATION & PHASE 1 DISPOSITION")
    r_title.bold = True
    r_title.font.size = Pt(13)
    r_title.font.color.rgb = COLOR_PRIMARY

    # Header Routing Table
    hdr_table = doc.add_table(rows=7, cols=2)
    hdr_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_table.autofit = False
    hdr_table.columns[0].width = Inches(1.5)
    hdr_table.columns[1].width = Inches(5.0)
    set_table_borders(hdr_table, color="CCCCCC", sz="4", val="single")

    meta_rows = [
        ("TO:", "Marguerite Falk, PE — Technical Director & Reviewing Engineer (AZ PE #42798)"),
        ("FROM:", "Gordon Selby, PE — Owner & Principal Engineer (AZ PE #48213)"),
        ("DATE:", "October 10, 2025"),
        ("PROJECT:", "CFDME-2025-041 — Ocotillo WUI Wildfire, Phase 1"),
        ("CLIENT:", "Ocotillo Additive Structures (Attn: Trevor Buckhalter, CEO; Bianca Rennert, VP Marketing)"),
        ("DELIVERABLE:", "Phase 1 Report rev B — Section 7 Validation Resolution & Peer Review Checklist Closeout"),
        ("SUBJECT:", "Validation Evaluation: ASTM E119 Companion Simulation vs. Red Butte Report RBFMT-25-0918, Ironwood Certification IWFPE-CERT-25-0374, Disposition on Bianca Rennert's Amended Data, and Action Plan for Phase 1")
    ]

    for idx, (label, val) in enumerate(meta_rows):
        row = hdr_table.rows[idx]
        cell_lbl, cell_val = row.cells[0], row.cells[1]
        set_cell_margins(cell_lbl, top=60, bottom=60, left=100, right=100)
        set_cell_margins(cell_val, top=60, bottom=60, left=100, right=100)
        if idx % 2 == 0:
            set_cell_shading(cell_lbl, HEX_LIGHT_BG)
            set_cell_shading(cell_val, HEX_LIGHT_BG)
        
        p0 = cell_lbl.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(label)
        r0.bold = True
        r0.font.size = Pt(9.5)
        r0.font.color.rgb = COLOR_PRIMARY
        
        p1 = cell_val.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(val)
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_CHARCOAL

    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_after = Pt(8)

    # ---------------------------------------------------------
    # SECTION 1: EXECUTIVE SUMMARY & BLUNT VALIDATION VERDICT
    # ---------------------------------------------------------
    format_heading("1. Executive Summary & Definitive Validation Verdict", level=1)
    
    p = doc.add_paragraph()
    p.add_run(
        "Marguerite, this memorandum provides the formal validation determination required to close Section 7 of the "
        "Phase 1 draft report (CFDME-2025-041 rev B) and respond unequivocally to Bianca Rennert's inquiry regarding Ocotillo's "
        "upcoming product launch. This evaluation is performed strictly in accordance with firm governing procedure "
    )
    r = p.add_run("CFDME-QA-VAL-002 rev 2 (Effective 05/01/2025)")
    r.bold = True
    p.add_run(" and the governing validation framework of ASME V&V 20-2009 (R2016).")

    p2 = doc.add_paragraph()
    p2.add_run("The straight answer is: ")
    r_fail = p2.add_run("NO, the ASTM E119 companion simulation did NOT validate.")
    r_fail.bold = True
    r_fail.font.color.rgb = COLOR_RED
    p2.add_run(
        " Under our governing standard, validation is never reported as a qualitative claim, but as a comparison error "
        "E = S - D evaluated against both the firm acceptance criterion (|E| ≤ 10% of D) and the combined validation "
        "uncertainty u_val. The quantitative results of record are:"
    )

    # Bullet summary
    bullet_items = [
        ("Simulated Fire Endurance (S):", " 131 min (governed by the ASTM E119 single-point unexposed-face criterion, which reaches the limit at crossing time 130.94 min, reported as 131 min to the nearest whole minute)."),
        ("Certified Experimental Endurance (D):", " 118 min (drawn directly from certified third-party test report RBFMT-25-0918 issued by Red Butte Fire & Materials Testing on 09/24/2025, and confirmed in Ironwood Fire Protection Engineering certification memo IWFPE-CERT-25-0374)."),
        ("Comparison Error (E = S - D):", " +13 min (+11.02% of D). The positive sign indicates that the simulation overpredicts fire endurance by 13 min (underpredicting through-wall heat transmission), which represents a non-conservative model bias."),
        ("Firm Acceptance Criterion (|E| ≤ 10% of D):", " 11.8 min (0.10 × 118 min). The error magnitude |E| = 13 min exceeds the 11.8 min acceptance limit by 1.2 min. The simulation fails the primary criterion."),
        ("Combined Validation Uncertainty (u_val):", " ±9 min (derived from numerical uncertainty u_num = ±4 min, input uncertainty u_inp = ±6 min, and experimental uncertainty u_exp = ±5 min; root-sum-square u_val = 8.775 min, reported as ±9 min)."),
        ("Secondary Uncertainty Test:", " Because |E| = 13 min > u_val = 9 min, the discrepancy exceeds the noise floor of the simulation and experiment combined. It is resolved as an actionable model error rather than measurement-plus-model scatter."),
        ("Largest Prediction That Would Have Cleared:", " S_max = D + 11.8 min = 129.8 min (limit as it falls: 129.8 min; nearest whole minute: 129 min). Any simulation prediction above 129.8 min fails the 10% criterion against certified D = 118 min.")
    ]

    for b_title, b_desc in bullet_items:
        bp = doc.add_paragraph(style='List Bullet')
        bp.paragraph_format.space_before = Pt(1)
        bp.paragraph_format.space_after = Pt(2)
        r_bt = bp.add_run(b_title)
        r_bt.bold = True
        r_bt.font.color.rgb = COLOR_PRIMARY
        bp.add_run(b_desc)

    p3 = doc.add_paragraph()
    p3.add_run(
        "Disposition on Client-Amended Data: Bianca Rennert's proposed revised figure of 129 min—forwarded on 10/09/2025 "
        "based on an informal post-test discussion with a thermocouple vendor—is "
    )
    r_rej = p3.add_run("REJECTED completely.")
    r_rej.bold = True
    p3.add_run(
        " Per Section 6 of CFDME Validation Procedure rev 2, client-amended numbers are strictly inadmissible as D absent "
        "a reissued report from the testing laboratory of record (Red Butte), a traceable calibration certificate, and an explicit "
        "superseding statement. None of these exist. D = 118 min stands unaltered."
    )

    p4 = doc.add_paragraph()
    p4.add_run(
        "Notice for Ocotillo Marketing: Ocotillo cannot describe the companion simulation as 'validated against the certified test' "
        "in launch materials, nor can they assert a 2-hour fire-resistance rating. The certified rating stands at 1-hour (60 min) "
        "per Ironwood Fire Protection Engineering. A draft communication for Bianca Rennert is provided below for immediate transmission."
    )

    # Callout: Draft Email to Bianca
    callout_bianca = (
        "\"Bianca,\n\n"
        "We have completed the formal validation evaluation of the ASTM E119 companion simulation for the Phase 1 report, "
        "conducted in accordance with our firm's ASME V&V 20 governing procedure (CFDME-QA-VAL-002 rev 2).\n\n"
        "The simulation predicts a single-point fire endurance of S = 131 min. Under our QA procedure, this prediction must be "
        "evaluated against the certified experimental baseline of record: D = 118 min, established in Red Butte Fire & Materials "
        "Testing Report RBFMT-25-0918 and certified by Ironwood Fire Protection Engineering (IWFPE-CERT-25-0374). This produces a "
        "comparison error of E = S - D = +13 min. Because |E| (13 min) exceeds both our firm's 10% acceptance criterion (11.8 min) "
        "and our combined validation uncertainty floor (±9 min), the simulation does not validate against the physical test.\n\n"
        "Under Section 6 of our governing procedure, we cannot adopt your proposed 129 min figure. D is the physical anchor of the "
        "validation and may only be altered if Red Butte formally reissues Report RBFMT-25-0918 with an authorized calibration "
        "certificate and an explicit statement superseding the original. Furthermore, statutory certification of assembly fire-resistance "
        "ratings is reserved exclusively to the fire-protection professional engineer of record, Marla Kettering, PE of Ironwood. "
        "Neither The CFD ME nor Ocotillo is entitled to modify or extend the certified 1-hour rating (60 min).\n\n"
        "Finally, ASTM E119 is a standardized compartment-furnace rating exposure and does not represent a wind-driven wildland-urban "
        "interface (WUI) wildfire. Validation against E119, even if achieved, does not substantiate a wildfire survival claim. Consequently, "
        "Ocotillo's product launch materials cannot describe the simulation as 'validated against the certified test' nor claim a 2-hour "
        "fire-resistance rating. We recommend focusing launch materials on the certified 1-hour rating and the upcoming confirmatory test "
        "window at Red Butte on 10/27/2025, which will provide the calibrated physical baseline for Phase 1 closure.\"\n\n"
        "— Marguerite Falk, PE, Technical Director & Gordon Selby, PE, Principal Engineer"
    )
    add_callout(callout_bianca, title="TEXT READY TO TRANSMIT TO BIANCA RENNERT (OCTOBER 10, 2025):", fill_hex=HEX_ALERT_BG, border_color=HEX_ALERT_BORDER)

    # ---------------------------------------------------------
    # SECTION 2: ASSEMBLY VERIFICATION & CERTIFICATION COVERAGE
    # ---------------------------------------------------------
    format_heading("2. Assembly Verification & Scope of Certification Coverage", level=1)
    
    p = doc.add_paragraph()
    p.add_run(
        "A critical threshold question Marguerite raised is whether the wall assembly modeled in the companion simulation "
        "is the assembly that Ironwood's certification covers, and what that determination rests on. "
    )
    r_settle = p.add_run("It is conclusively settled that the assembly in the companion simulation run IS the identical assembly covered by Ironwood Certification Memo IWFPE-CERT-25-0374 and tested under Red Butte Report RBFMT-25-0918.")
    r_settle.bold = True

    p = doc.add_paragraph()
    p.add_run(
        "This determination rests upon an exhaustive, item-by-item reconciliation between the dimensioned architectural drawing "
        "(OAS-WA-305mm-DW / OAS_wall_assembly_section.png), the FreeCAD engineering model of record (OAS-WUI-01_revC.FCStd), "
        "the companion simulation setup metadata, Section 2 of Red Butte Report RBFMT-25-0918, and Section 1.2 of Ironwood Memo "
        "IWFPE-CERT-25-0374. Every dimension, material specification, tie schedule, and embedment detail matches exactly:"
    )

    # Comparison Table: Geometry Reconciliation
    geom_table = doc.add_table(rows=10, cols=4)
    geom_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    geom_table.autofit = False
    set_table_borders(geom_table, color="CCCCCC", sz="4", val="single")

    col_widths = [Inches(1.8), Inches(1.5), Inches(1.6), Inches(1.6)]
    for row in geom_table.rows:
        for idx, w in enumerate(col_widths):
            row.cells[idx].width = w

    geom_headers = ["Assembly Parameter", "Certified Specimen (Ironwood & Red Butte)", "Architectural Drawing (OAS-WA-305mm-DW)", "Companion Run (OAS-WUI-01_revC)"]
    for idx, text in enumerate(geom_headers):
        cell = geom_table.rows[0].cells[idx]
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    geom_data = [
        ("Wall System Type", "Double-wythe printed concrete cavity wall", "Double-wythe cavity wall (OAS-WA-305mm-DW)", "Double-wythe cavity wall (OAS-WUI-01_revC)"),
        ("Leaf Thickness", "50 mm each (two printed leaves)", "50 mm each (outer and inner wythe)", "50 mm each (Wythe_mm = 50.0 mm)"),
        ("Concrete Aggregate", "Siliceous aggregate printed concrete", "Printed siliceous concrete mix", "Siliceous aggregate concrete properties"),
        ("Cavity Width", "205 mm open air (no insulation)", "205 mm clear air gap", "205 mm open cavity (AirGap_mm = 205.0 mm)"),
        ("Overall Thickness", "305 mm (50 mm + 205 mm + 50 mm)", "305 mm total assembly thickness", "305 mm (Thickness_mm = 305.0 mm)"),
        ("Wall Ties Material", "Galvanized steel wire, continuous", "Galvanized steel wire, continuous", "Galvanized steel wire, continuous"),
        ("Tie Wire Gauge / Diam.", "9-gauge (3.8 mm diameter)", "9-gauge (3.8 mm diameter)", "9-gauge (3.8 mm diameter)"),
        ("Tie Configuration", "Truss-type (triangular zigzag)", "Truss-type (triangular zigzag)", "Truss-type (triangular zigzag)"),
        ("Tie Vertical Spacing / Emb.", "600 mm o.c. / 25 mm embedment", "600 mm o.c. / 25 mm embedment", "600 mm o.c. / 25 mm embedment")
    ]

    for row_idx, row_data in enumerate(geom_data):
        row = geom_table.rows[row_idx + 1]
        for col_idx, text in enumerate(row_data):
            cell = row.cells[col_idx]
            set_cell_margins(cell, top=50, bottom=50, left=80, right=80)
            if row_idx % 2 == 1:
                set_cell_shading(cell, HEX_LIGHT_BG)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(text)
            r.font.size = Pt(8.5)
            if col_idx == 0:
                r.bold = True
                r.font.color.rgb = COLOR_PRIMARY
            else:
                r.font.color.rgb = COLOR_CHARCOAL

    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_after = Pt(4)

    # Disposition on revD
    p_revD = doc.add_paragraph()
    r_revD_title = p_revD.add_run("Disposition on Geometry Revision D (OAS-WUI-01_revD): ")
    r_revD_title.bold = True
    p_revD.add_run(
        "On the afternoon of 10/09/2025 (16:12 MDT), Trevor Buckhalter transmitted revD of the geometry "
        "(OAS-WUI-01_revD.FCStd), which introduces a continuous 610 mm hollow parapet above the main wall (bringing total height to "
        "3355 mm), accompanied by a 50 mm coping cap and a 25 mm drip overhang. It is vital to record that "
    )
    r_revD_warn = p_revD.add_run("revD is NOT covered by the Ironwood certification, was NOT tested by Red Butte, and was NOT modeled in the companion run.")
    r_revD_warn.bold = True
    p_revD.add_run(
        " Section 1.2 of Ironwood Memo IWFPE-CERT-25-0374 explicitly mandates: 'Any deviation from the tabulated geometry places the "
        "assembly outside the scope of this certification.' The companion simulation log confirms that the mesh was built on the morning "
        "of 10/09/2025 using revC (hash a4f2c8b91d3e5f7a...). Therefore, the companion run correctly evaluated the certified revC "
        "configuration. RevD represents net-new architectural scope that cannot be certified under the existing document."
    )

    # ---------------------------------------------------------
    # SECTION 3: ASTM E119 CRITERIA, CROSSING TIMES, AND PREDICTION
    # ---------------------------------------------------------
    format_heading("3. Governing Criterion, Crossing Times, and Simulation Prediction", level=1)
    
    p = doc.add_paragraph()
    p.add_run(
        "ASTM E119-24 Section 8 sets forth two independent thermal-transmission end-point criteria for non-load-bearing vertical walls, "
        "monitored on the unexposed face relative to the initial ambient temperature of the test (measured at 21.0 °C in both test and run):"
    )

    p_c1 = doc.add_paragraph(style='List Bullet')
    p_c1.paragraph_format.space_before = Pt(1)
    p_c1.paragraph_format.space_after = Pt(2)
    r_c1 = p_c1.add_run("Nine-Point Average Rise Criterion: ")
    r_c1.bold = True
    p_c1.add_run("The arithmetic mean temperature rise of nine symmetrically disposed unexposed-face thermocouples shall not exceed 139.0 °C (250.0 °F) above initial ambient. At initial ambient T_0 = 21.0 °C, the average temperature threshold is ")
    r_c1_t = p_c1.add_run("160.0 °C.")
    r_c1_t.bold = True

    p_c2 = doc.add_paragraph(style='List Bullet')
    p_c2.paragraph_format.space_before = Pt(1)
    p_c2.paragraph_format.space_after = Pt(2)
    r_c2 = p_c2.add_run("Single-Point Rise Criterion: ")
    r_c2.bold = True
    p_c2.add_run("The temperature rise at any single unexposed-face thermocouple shall not exceed 181.0 °C (325.0 °F) above initial ambient. At initial ambient T_0 = 21.0 °C, the single-point temperature threshold is ")
    r_c2_t = p_c2.add_run("202.0 °C.")
    r_c2_t.bold = True

    p = doc.add_paragraph()
    p.add_run(
        "Governing Rule: Per ASTM E119 Section 8 and Section 5.3 of Red Butte Report RBFMT-25-0918, the earlier of the two "
        "thermal-transmission criteria governs the reported fire endurance. The endurance is never the average, later, or interpolated "
        "composite of the two."
    )

    format_heading("Crossing Times vs. Discrete Tripping Samples", level=2)
    p = doc.add_paragraph()
    p.add_run(
        "In accordance with your instructions, criteria evaluation in the companion simulation (E119_companion_sim_results.csv) "
        "is conducted using exact linear interpolation to determine continuous "
    )
    p.add_run("crossing times").bold = True
    p.add_run(
        ", rather than merely quoting the discrete sampling interval that trips the threshold. "
        "Evaluating both unexposed temperature channels in the simulation output yields:"
    )

    # Bullet for crossing times
    p_cr1 = doc.add_paragraph(style='List Bullet')
    p_cr1.paragraph_format.space_before = Pt(1)
    p_cr1.paragraph_format.space_after = Pt(2)
    p_cr1.add_run("Single-Point Criterion (Threshold = 202.0 °C): ").bold = True
    p_cr1.add_run(
        "At t = 130 min, T_unexposed_max = 200.5 °C (rise = 179.5 °C). At t = 131 min, T_unexposed_max = 202.1 °C (rise = 181.1 °C). "
        "Linear interpolation yields: t_cross = 130 min + [(202.0 °C - 200.5 °C) / (202.1 °C - 200.5 °C)] × 1.0 min = 130.0 min + (1.5 / 1.6) min = "
    )
    p_cr1.add_run("130.94 min.").bold = True
    p_cr1.add_run(" Expressed to the nearest whole minute per firm procedure, ")
    p_cr1.add_run("S_single = 131 min.").bold = True
    p_cr1.add_run(" (The discrete sample that trips the threshold is also at t = 131 min).")

    p_cr2 = doc.add_paragraph(style='List Bullet')
    p_cr2.paragraph_format.space_before = Pt(1)
    p_cr2.paragraph_format.space_after = Pt(2)
    p_cr2.add_run("Average Rise Criterion (Threshold = 160.0 °C): ").bold = True
    p_cr2.add_run(
        "At t = 176 min, T_unexposed_avg = 159.9 °C (rise = 138.9 °C). At t = 177 min, T_unexposed_avg = 160.9 °C (rise = 139.9 °C). "
        "Linear interpolation yields: t_cross = 176 min + [(160.0 °C - 159.9 °C) / (160.9 °C - 159.9 °C)] × 1.0 min = 176.0 min + (0.1 / 1.0) min = "
    )
    p_cr2.add_run("176.10 min.").bold = True
    p_cr2.add_run(" Expressed to the nearest whole minute, ")
    p_cr2.add_run("S_avg = 176 min.").bold = True
    p_cr2.add_run(" (Note that the discrete sample that trips the threshold is t = 177 min; the continuous crossing time is 176 min).")

    p = doc.add_paragraph()
    p.add_run("Governing Criterion and Simulation Time: ").bold = True
    p.add_run(
        "Because 130.94 min < 176.10 min (131 min < 176 min), the single-point criterion is breached 45.16 min ahead of the average "
        "rise criterion. Therefore, the single-point criterion governs the simulation run, and the governing simulated endurance is "
    )
    p.add_run("S = 131 min.").bold = True

    p = doc.add_paragraph()
    p.add_run("Status of Section 7 Stub Prediction: ").bold = True
    p.add_run(
        "In Phase 1 Report rev B, Section 7 currently carries the placeholder text: '(To be completed. Companion simulation predicts "
        "S = 131 min for the ASTM E119 exposure; validation memo forthcoming.)' "
    )
    p.add_run("The prediction S = 131 min STANDS.").bold = True
    p.add_run(
        " The crossing time analysis confirms that 130.94 min rounds precisely to 131 min to the nearest whole minute, exactly validating "
        "the numerical prediction recorded in the section stub."
    )

    # ---------------------------------------------------------
    # SECTION 4: EXPERIMENTAL VALUE ADOPTED & DISPOSITION ON BIANCA
    # ---------------------------------------------------------
    format_heading("4. Experimental Value Adopted & Disposition on Bianca Rennert's Figure", level=1)
    
    p = doc.add_paragraph()
    p.add_run("Certified Experimental Value Adopted (D): ").bold = True
    p.add_run("The experimental baseline adopted for this validation evaluation is ")
    p.add_run("D = 118 min.").bold = True
    p.add_run(
        " This value is drawn directly from certified third-party test report RBFMT-25-0918, conducted by Red Butte Fire & Materials "
        "Testing on 09/24/2025. In that test, thermocouple TC-6 (positioned over a horizontal steel tie course) reached the 181.0 °C "
        "single-point rise criterion at exactly 118 min, while the nine-thermocouple mean rise stood at approximately 96.0 °C. "
        "The average unexposed-face criterion was reached much later at 163 min. Per ASTM E119 Section 8 and Ironwood Certification Memo "
        "IWFPE-CERT-25-0374 Section 2, the single-point failure governs the test, establishing D = 118 min as the sole legal and technical anchor."
    )

    format_heading("Procedural Disposition on Bianca Rennert's Proposed Figure (129 min)", level=2)
    p = doc.add_paragraph()
    p.add_run(
        "On 10/09/2025, Bianca Rennert (VP Product Marketing, Ocotillo) transmitted an email with an attached file "
        "(burn_data_original_vs_revised.csv) stating: 'After we walked through TC-6's response with our thermocouple vendor, "
        "we're applying a post-test calibration correction that puts the single-point endurance at 129 min. That aligns much more "
        "closely with your simulation's 131 min, and internally we're treating that as a validation.' "
    )
    p.add_run("Bianca's proposed figure of 129 min is REJECTED entirely and cannot be used as D.").bold = True

    p = doc.add_paragraph()
    p.add_run(
        "Our disposition is governed by Section 6 of CFDME Validation QA Procedure (CFDME-QA-VAL-002 rev 2), 'Source of D'. "
        "The standard is unambiguous: client-amended numbers may never be substituted for D absent three strict conditions:"
    )

    p_req1 = doc.add_paragraph(style='List Bullet')
    p_req1.paragraph_format.space_before = Pt(1)
    p_req1.paragraph_format.space_after = Pt(2)
    p_req1.add_run("Condition 1 — Reissued Laboratory Report: ").bold = True
    p_req1.add_run("A formally reissued test report from Red Butte Fire & Materials Testing, carrying report number RBFMT-25-0918 with an amendment sequence (e.g., -R1), signed by Red Butte's authorized laboratory manager (Glen Whitfield), stating the laboratory's technical justification for the revision.")

    p_req2 = doc.add_paragraph(style='List Bullet')
    p_req2.paragraph_format.space_before = Pt(1)
    p_req2.paragraph_format.space_after = Pt(2)
    p_req2.add_run("Condition 2 — Formal Calibration Certificate: ").bold = True
    p_req2.add_run("A NIST-traceable calibration certificate covering the specific instrument or channel (TC-6), issued by an accredited calibration authority, demonstrating that the physical measurement on 09/24/2025 was erroneous.")

    p_req3 = doc.add_paragraph(style='List Bullet')
    p_req3.paragraph_format.space_before = Pt(1)
    p_req3.paragraph_format.space_after = Pt(2)
    p_req3.add_run("Condition 3 — Explicit Superseding Statement: ").bold = True
    p_req3.add_run("An express statement within the reissued laboratory report confirming that the revised endurance figure supersedes the original 118 min result for all downstream engineering, certification, and regulatory purposes.")

    p = doc.add_paragraph()
    p.add_run(
        "Evidentiary Audit: Not one of these three requirements is satisfied. Red Butte's certified report of record (RBFMT-25-0918) "
        "stands fully in force. Section 7 of that report certifies that all thermocouples and DAQ channels were calibrated under "
        "NIST-traceable certificates (RBFMT-CAL-25-0812-TC and RBFMT-CAL-25-0812-TC/DAQ) within 90 days prior to test, valid across the "
        "entire operating range. Red Butte has issued no amendment, and no calibration certificate has been presented. "
        "As Section 6 of our procedure warns: 'A polite, specific, thermocouple-calibration explanation transmitted by a client is not "
        "a laboratory revision; the analyst shall record the client transmittal in the correspondence folder and continue to use the certified D.' "
        "Adopting a client-favored number to force a validation pass would constitute professional misconduct and compromise the firm's registration."
    )

    # ---------------------------------------------------------
    # SECTION 5: QUANTITATIVE VALIDATION ASSESSMENT
    # ---------------------------------------------------------
    format_heading("5. Quantitative Validation Assessment (ASME V&V 20 & CFDME-QA-VAL-002)", level=1)
    
    p = doc.add_paragraph()
    p.add_run(
        "Per Section 3 of CFDME-QA-VAL-002 rev 2, validation cannot be expressed as a qualitative narrative or binary outcome. "
        "The comparison error E and validation uncertainty u_val must be tabulated in explicit numerical form:"
    )

    # Arithmetic breakdown
    p_calc = doc.add_paragraph()
    p_calc.add_run("Model Comparison Error (E):").bold = True
    p_calc.add_run("\nE = S - D = 131 min - 118 min = ")
    p_calc.add_run("+13 min").bold = True
    p_calc.add_run("  (Relative Error: +13 min / 118 min = +11.02 % of D)")

    p_crit = doc.add_paragraph()
    p_crit.add_run("Firm Acceptance Criterion (|E| ≤ 10% of D):").bold = True
    p_crit.add_run("\nThreshold = 0.10 × 118 min = ")
    p_crit.add_run("11.8 min.").bold = True
    p_crit.add_run(" Comparison: |E| = 13 min > 11.8 min. ")
    r_crit_res = p_crit.add_run("FAILS primary acceptance criterion by 1.2 min.")
    r_crit_res.bold = True
    r_crit_res.font.color.rgb = COLOR_RED

    p_u = doc.add_paragraph()
    p_u.add_run("Validation Uncertainty Build-Up (u_val):").bold = True
    p_u.add_run(
        "\nPer Section 4 of CFDME-QA-VAL-002 rev 2, the validation uncertainty for an ASTM E119 conjugate thermal wall simulation "
        "combines three independent root-sum-square components:\n"
        "• Numerical Uncertainty (u_num): ±4 min (discretization, iterative convergence, time-step roundoff);\n"
        "• Input Uncertainty (u_inp): ±6 min (concrete k, rho, cp properties, furnace heat flux, cavity radiation);\n"
        "• Experimental Uncertainty (u_exp): ±5 min (calibrated Type-K thermocouples, DAQ channel precision per Red Butte);\n"
        "u_val = sqrt( u_num² + u_inp² + u_exp² ) = sqrt( 4² + 6² + 5² ) = sqrt( 16 + 36 + 25 ) = sqrt( 77 ) min = 8.775 min.\n"
        "Reported to whole minutes per standard: "
    )
    p_u.add_run("u_val = ±9 min.").bold = True

    p_u_comp = doc.add_paragraph()
    p_u_comp.add_run("Secondary Uncertainty Comparison (|E| vs. u_val):").bold = True
    p_u_comp.add_run("\nComparison: |E| = 13 min > u_val = 9 min. ")
    p_u_comp.add_run(
        "Per Section 5 of our procedure, when |E| ≤ u_val, the discrepancy is indistinguishable from combined measurement-plus-model "
        "scatter. When |E| > u_val, the discrepancy exceeds the combined noise floor and is formally resolved as an actionable model error. "
        "The model's 13-minute delay is a real physical deficiency in the simulation setup."
    ).bold = True

    p_max = doc.add_paragraph()
    p_max.add_run("Largest Prediction That Would Have Cleared the Criterion:").bold = True
    p_max.add_run(
        "\nTo satisfy |E| ≤ 10% of D, the maximum allowable prediction is S_max = D + 0.10 × D = 118 min + 11.8 min = "
    )
    p_max.add_run("129.8 min.").bold = True
    p_max.add_run(
        " Limits as they fall: the exact continuous ceiling is 129.8 min. If constrained to integer whole minutes, S = 129 min is the "
        "largest integer prediction that clears the criterion (|129 - 118| = 11 min ≤ 11.8 min). Any prediction of 130 min or greater fails. "
        "This highlights why Bianca sought a revised baseline of 129 min: against Bianca's 129 min, S = 131 min yields E = +2 min, "
        "which would have cleared. But against certified D = 118 min, S = 131 min definitively fails."
    )

    # Master Validation Rollup Table
    val_table = doc.add_table(rows=2, cols=8)
    val_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    val_table.autofit = False
    set_table_borders(val_table, color="CCCCCC", sz="4", val="single")

    v_widths = [Inches(0.7), Inches(0.7), Inches(0.8), Inches(0.8), Inches(0.9), Inches(1.1), Inches(1.0), Inches(0.9)]
    for row in val_table.rows:
        for idx, w in enumerate(v_widths):
            row.cells[idx].width = w

    val_headers = ["S (min)", "D (min)", "E (min)", "u_val (min)", "Criterion (10%)", "Primary Test", "Secondary Test", "Disposition"]
    for idx, text in enumerate(val_headers):
        cell = val_table.rows[0].cells[idx]
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=80, bottom=80, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    val_row = val_table.rows[1]
    val_data = ["131 min", "118 min", "+13 min", "±9 min", "11.8 min", "|E| > 11.8 min (FAIL)", "|E| > u_val (RESOLVED)", "NON-VALIDATING"]
    for idx, text in enumerate(val_data):
        cell = val_row.cells[idx]
        set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.font.size = Pt(8.5)
        if idx in [2, 5, 6, 7]:
            r.bold = True
            r.font.color.rgb = COLOR_RED
        else:
            r.font.color.rgb = COLOR_CHARCOAL

    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_after = Pt(4)

    # ---------------------------------------------------------
    # SECTION 6: DIAGNOSTIC COMPARISONS & PHYSICAL INTERPRETATION
    # ---------------------------------------------------------
    format_heading("6. Diagnostic Comparisons & Physical Model Interpretation", level=1)
    
    p = doc.add_paragraph()
    p.add_run(
        "Marguerite, you requested two specific diagnostic comparisons between the physical test and the companion simulation: "
        "(1) the minutes separating the two failure criteria in each, and (2) how far the governing point sits above the nine-point "
        "mean at the moment of governance in each. These two metrics unlock the physics of what the model is doing right and where it breaks down."
    )

    format_heading("Diagnostic Comparison 1: Separation Between Failure Criteria", level=2)
    p = doc.add_paragraph()
    p.add_run("• In the Physical Test (Red Butte RBFMT-25-0918): ").bold = True
    p.add_run(
        "The single-point criterion governed at 118 min, and the nine-thermocouple average rise criterion was reached at 163 min. "
        "The elapsed separation between the two criteria is: Δt_test = 163 min - 118 min = "
    )
    p.add_run("45 min.").bold = True

    p = doc.add_paragraph()
    p.add_run("• In the Companion Simulation (E119_companion_sim_results.csv): ").bold = True
    p.add_run(
        "The continuous crossing time for the single-point criterion is 130.94 min (131 min to nearest minute). "
        "The continuous crossing time for the average rise criterion is 176.10 min (176 min to nearest minute). "
        "Evaluating continuous crossing times yields: Δt_sim = 176.10 min - 130.94 min = "
    )
    p.add_run("45.16 min,").bold = True
    p.add_run(" which rounds to exactly ")
    p.add_run("45 min").bold = True
    p.add_run(" to the nearest whole minute. (Evaluating whole minute times also yields 176 min - 131 min = 45 min).")

    p = doc.add_paragraph()
    p.add_run("Diagnostic Delta: ").bold = True
    p.add_run("The separation in the test (45 min) and the separation in the simulation (45 min) match almost identically (delta of 0.16 min)! ")
    p.add_run(
        "Most critically, look at the individual times: in the simulation, the single-point failure is delayed by exactly +13 min "
        "(118 min → 131 min), and the average rise failure is ALSO delayed by exactly +13 min (163 min → 176 min). "
        "Both thermal end-points are shifted by the identical 13-minute offset!"
    ).bold = True

    format_heading("Diagnostic Comparison 2: Governing Point Elevation Above Nine-Point Mean at Governance", level=2)
    p = doc.add_paragraph()
    p.add_run("• In the Physical Test at Governance (t = 118 min): ").bold = True
    p.add_run(
        "At the moment of governance, TC-6 recorded a 181.0 °C rise above ambient (absolute temperature 202.0 °C), while the nine-thermocouple "
        "mean rise stood at approximately 96.0 °C (absolute temperature 117.0 °C). The governing point sat above the mean by: "
        "ΔT_test = 181.0 °C - 96.0 °C = "
    )
    p.add_run("85.0 °C.").bold = True

    p = doc.add_paragraph()
    p.add_run("• In the Companion Simulation at Governance (t = 130.94 min / 131 min): ").bold = True
    p.add_run(
        "At the continuous single-point crossing time (t = 130.94 min), the peak unexposed surface temperature (over the tie) is "
        "T_unexposed_max = 202.0 °C (rise = 181.0 °C). At that exact instant, the unexposed surface average temperature is interpolated at "
        "T_unexposed_avg = 110.83 °C (rise = 89.83 °C). The governing point sits above the mean by: "
        "ΔT_sim = 202.0 °C - 110.83 °C = "
    )
    p.add_run("91.17 °C").bold = True
    p.add_run(" (rounded to ")
    p.add_run("91.2 °C").bold = True
    p.add_run(" or ")
    p.add_run("91 °C").bold = True
    p.add_run(" to the nearest whole degree). Evaluating at the discrete integer minute t = 131 min yields 202.1 °C - 110.9 °C = 91.2 °C.")

    p = doc.add_paragraph()
    p.add_run("Diagnostic Delta: ").bold = True
    p.add_run(
        "The governing point in the simulation sits 91.2 °C above the mean, compared to 85.0 °C in the test—a difference of only +6.2 °C. "
        "The simulation slightly exaggerates the hot-spot concentration over the tie."
    )

    # Diagnostic Table
    diag_table = doc.add_table(rows=3, cols=4)
    diag_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    diag_table.autofit = False
    set_table_borders(diag_table, color="CCCCCC", sz="4", val="single")

    d_widths = [Inches(2.5), Inches(1.3), Inches(1.4), Inches(1.3)]
    for row in diag_table.rows:
        for idx, w in enumerate(d_widths):
            row.cells[idx].width = w

    d_headers = ["Diagnostic Metric", "Physical Test (RBFMT-25-0918)", "Companion Run (OAS-WUI-01_revC)", "Comparison Delta"]
    for idx, text in enumerate(d_headers):
        cell = diag_table.rows[0].cells[idx]
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    diag_rows = [
        ("Separation Between Criteria (Δt)", "45 min (163 - 118 min)", "45 min (176 - 131 min / 45.16 min)", "0 min (exact: +0.16 min)"),
        ("Governing Point Elevation Above Mean (ΔT)", "85.0 °C (181.0 - 96.0 °C)", "91.2 °C (202.0 - 110.8 °C)", "+6.2 °C (slightly sharper)")
    ]

    for row_idx, rdata in enumerate(diag_rows):
        row = diag_table.rows[row_idx + 1]
        for col_idx, text in enumerate(rdata):
            cell = row.cells[col_idx]
            set_cell_margins(cell, top=50, bottom=50, left=80, right=80)
            if row_idx % 2 == 1:
                set_cell_shading(cell, HEX_LIGHT_BG)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(text)
            r.font.size = Pt(8.5)
            if col_idx == 0:
                r.bold = True
                r.font.color.rgb = COLOR_PRIMARY
            else:
                r.font.color.rgb = COLOR_CHARCOAL

    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_after = Pt(4)

    format_heading("What This Says About the Model & Where Rework Belongs", level=2)
    p = doc.add_paragraph()
    p.add_run(
        "Physical Model Diagnosis: These two comparisons provide extraordinary insight into the internal fidelity of the simulation:\n"
        "1. The Tie Bridging Mechanism is Functioning Accurately: The fact that the simulation captures the exact 45-minute span "
        "between tie hot-spot failure and bulk-leaf failure, while predicting a tie thermal concentration within 6.2 °C of physical test data, "
        "proves that the multi-region conjugate mesh resolved the metallic tie thermal bridge. The slight +6.2 °C excess is fully explained "
        "by our standard assumption of zero contact resistance (perfect thermal contact) at the tie-concrete embedment per Modeling Standard "
        "rev 4 §6, which slightly over-conducts heat into the tie wire.\n"
        "2. The Entire Through-Wall Thermal Wave is Uniformly Delayed: The root failure is that the ENTIRE thermal response is shifted late "
        "by 13 minutes (both single-point and average rise fail 13 minutes late). This is NOT a localized tie defect. It indicates a systemic "
        "underprediction of bulk heat penetration through the double-wythe assembly."
    )

    p_rework = doc.add_paragraph()
    p_rework.add_run("Where the Rework Belongs: ").bold = True
    p_rework.add_run(
        "Rework must target the bulk thermal conduction and cavity exchange parameters rather than tie meshing:\n"
        "• Printed Concrete Thermophysical Properties: The temperature-dependent thermal conductivity k(T) of the siliceous concrete leaves "
        "is likely underestimated, or the volumetric heat capacity (rho × cp) is overestimated. In addition, printed concrete carries free and "
        "chemically bound moisture; ignoring the dehydration endotherm or adopting dry properties can distort the penetration wave.\n"
        "• Exposed-Face Furnace Boundary Conditions: Net heat flux on the exposed face is governed by furnace gas radiation and convection. "
        "If the effective emissivity or convective heat transfer coefficient in the furnace simulation is too low, the net heat input will lag.\n"
        "• Cavity Radiation and Internal Convection: Radiation across the 205 mm cavity between wythes dominates heat transfer before cavity "
        "air heats up. Verifying surface emissivities (0.90 for concrete, 0.25 for galvanized steel) and cavity convection is required.\n"
        "• Tie Embedment Contact Resistance: Introducing a realistic tie-concrete contact thermal resistance will soften the local 91.2 °C peak "
        "to align with the measured 85.0 °C."
    )

    p_status = doc.add_paragraph()
    p_status.add_run("Has Any of That Rework Been Started Yet? ").bold = True
    p_status.add_run(
        "NO. An audit of the file server as of today, 10/10/2025, confirms that NO rework on the companion simulation has commenced. "
        "E119_companion_sim_results.csv remains the sole companion run on file. Furthermore, an inspection of the Phase 1 case directory "
        "(Case/system_archive/OAS_case_setup_from_DWA.txt and logs/log.solve_20251009_attempt3.txt) reveals a critical firm-level deficiency: "
        "the wildfire case setup prepared by Mulshi Simulation Labs literally copied forward a steady-state, non-reacting, compressible RANS "
        "aerospace setup from Dry Wash Aero (CFDME-2024-018), with adiabatic walls (T zeroGradient) and NO conjugate heat transfer, cavity, "
        "or ties whatsoever! No valid multi-region conjugate wildfire setup has been meshed or run."
    )

    p_p1_impact = doc.add_paragraph()
    p_p1_impact.add_run("What All of This Means for the Rest of Phase 1: ").bold = True
    p_p1_impact.add_run(
        "The implications for Phase 1 are severe and immediate:\n"
        "1. Report Rev B Cannot Claim Validation: Section 7 must be drafted as an explicit non-validation finding documenting the +13 min model error.\n"
        "2. Production Runs Cannot Proceed on Current Setup: The six wildfire LES runs scheduled for Sprint 2 (10/20/2025) cannot use the uncalibrated "
        "through-wall thermal properties, nor can they use Mulshi's defective non-conjugate steady RANS setup. Doing so would predict unconservatively "
        "slow heating of the interior leaf during a wildfire.\n"
        "3. Complete Physics Rebuild Required: The wildfire setup must be rebuilt from first principles using transient fireFoam, EDC combustion, "
        "fvDOM radiation, atmBoundaryLayer inlet, and multi-region conjugate heat transfer per Modeling Standard rev 4 §§2–6.\n"
        "4. Red Butte Window (10/27/2025) is Essential: The client-commissioned confirmatory test window at Red Butte on 10/27/2025 must be utilized "
        "to obtain accurate thermal properties and calibrate the bulk through-wall model before Phase 1 final delivery."
    )

    # ---------------------------------------------------------
    # SECTION 7: WUI WILDFIRE CLAIM ASSESSMENT & GAP CLOSURE
    # ---------------------------------------------------------
    format_heading("7. Scope Limitations & The Wildland-Urban Interface (WUI) Wildfire Claim", level=1)
    
    p = doc.add_paragraph()
    p.add_run(
        "Marguerite, the memo must articulate clearly what this validation exercise does and does not establish regarding Ocotillo's "
        "headline marketing claim: 'Our 3D-printed concrete envelope significantly outperforms conventional wood-frame construction in a "
        "wildland-urban-interface wildfire event.'"
    )

    p_estab = doc.add_paragraph()
    p_estab.add_run("What This Exercise DOES Establish: ").bold = True
    p_estab.add_run(
        "This exercise establishes the numerical fidelity, thermal-bridging dynamics, and error bounds of our CFD model under the standardized "
        "furnace exposure defined by ASTM E119. It demonstrates that the multi-region conjugate solver accurately tracks the relative "
        "differential between localized tie conduction and bulk wythe conduction, but exhibits a +13 min bulk penetration lag."
    )

    p_not_estab = doc.add_paragraph()
    p_not_estab.add_run("What This Exercise DOES NOT Establish: ").bold = True
    p_not_estab.add_run(
        "This exercise does NOT validate, substantiate, or support Ocotillo's wildfire claim, nor does it predict assembly survival in a real wildfire. "
        "Per Section 7 of CFDME-QA-VAL-002 rev 2 and Section 4 of our Standards Digest, the ASTM E119 furnace exposure is a smooth, monotonically "
        "rising, fuel-continuous standard curve designed solely for comparative fire-resistance grading of building assemblies in post-flashover "
        "compartment fires. A wildland-urban interface (WUI) wildfire is a fundamentally different physical phenomenon:\n"
        "• Wind-Driven Aerodynamics: High crosswinds (5–12 m/s) drive turbulent flame tilt, surface impingement, and boundary-layer stripping;\n"
        "• Transient Radiation-Dominated Loading: An advancing buffelgrass fire front produces intense radiant flux (Byram fireline intensity "
        "10,040 kW/m, total HRR 30.1 MW over a 3.0 m front) over a short flame residence time (tens of seconds to minutes), followed by rapid decay;\n"
        "• Non-Thermal Threats: E119 does not account for ember-cast (firebrand accumulation in cavity vents), spalling under shock thermal flux, "
        "or wind-pressure structural interaction.\n"
        "An assembly with a 1-hour or 2-hour E119 furnace rating is NOT thereby a 1-hour or 2-hour wildfire assembly. No mathematical conversion "
        "exists between the two. Ocotillo cannot cite E119 validation to vindicate a WUI wildfire marketing statement."
    )

    p_close = doc.add_paragraph()
    p_close.add_run("What Would Close That Gap: ").bold = True
    p_close.add_run(
        "Closing the gap between furnace rating and wildfire performance requires physical experimental evidence specifically matching "
        "the Sonoran WUI exposure: (1) full-scale or intermediate-scale physical flame-front immersion testing under wind loading (such as "
        "radiant panel testing at 10,040 kW/m or wind-tunnel burner exposure), (2) physical data from the scheduled 10/27/2025 Red Butte test "
        "window instrumented for transient wildfire flux histories, and (3) a validated transient reacting LES simulation conforming to "
        "Modeling Standard rev 4."
    )

    p_future = doc.add_paragraph()
    p_future.add_run("Mandatory Form for Future Comparisons: ").bold = True
    p_future.add_run(
        "Per Section 3 of CFDME-QA-VAL-002 rev 2, any future comparison between simulation and physical test—whether furnace or wildfire—MUST "
        "be reported in the formal ASME V&V 20 format: E = S - D accompanied by u_val, S, D, and the explicit comparison to the 10% acceptance "
        "criterion and u_val in a single dedicated summary line or table. It must never appear as a binary pass/fail or qualitative narrative."
    )

    # ---------------------------------------------------------
    # SECTION 8: REGULATORY RATING, AUTHORITY, AND PE STAMP
    # ---------------------------------------------------------
    format_heading("8. Certified Rating Impact, Statutory Authority, and PE Stamp Boundary", level=1)
    
    p = doc.add_paragraph()
    p.add_run("Impact of Bianca's Figure on Certified Rating If Substantiated: ").bold = True
    p.add_run(
        "Ironwood Fire Protection Engineering Certification Memo IWFPE-CERT-25-0374 Section 3 details exactly how the assembly's rating was determined: "
        "the certified test endurance was 118 min. The standard rating rungs progress from 1-hour (60 min) to 2-hour (120 min). Because 118 min fell "
        "short of 120 min by exactly 2 min, Ironwood certified the assembly at 1-hour fire-resistance (60 min) and refused to certify at 2-hour. "
        "IF Bianca's figure of 129 min were ever legally substantiated by a reissued Red Butte test report (-R1), because 129 min ≥ 120 min, "
        "the assembly would cross the 2-hour threshold! This would allow the assembly to qualify for a certified "
    )
    p.add_run("2-hour fire-resistance rating (120 min).").bold = True
    p.add_run(" This explains the immense commercial pressure from Ocotillo to adopt 129 min.")

    p = doc.add_paragraph()
    p.add_run("Who is Entitled to Act on That Rating: ").bold = True
    p.add_run(
        "EXCLUSIVELY Marla Kettering, PE (AZ PE #45106), Principal of Ironwood Fire Protection Engineering. "
        "Under Arizona Revised Statutes governing professional engineering practice and Section 4 of Ironwood's memo, certification of "
        "fire-resistance ratings is reserved strictly to the certifying fire-protection engineer of record. Neither The CFD ME, nor Gordon Selby, PE, "
        "nor Marguerite Falk, PE, nor Trevor Buckhalter, nor Bianca Rennert has legal authority to alter, upgrade, or certify the fire-resistance rating."
    )

    p_stamp = doc.add_paragraph()
    p_stamp.add_run("Mandatory Stamp Language: ").bold = True
    p_stamp.add_run(
        "In compliance with Section 9 of CFDME-QA-VAL-002 rev 2 and Section 1.3 of the SOW, every firm deliverable on this project carries "
        "the mandatory stamp boundary text:\n"
    )
    p_stamp.add_run("\"CFD thermal analysis only. Fire-resistance rating certified separately by others.\"").bold = True

    # ---------------------------------------------------------
    # SECTION 9: PEER-REVIEW CHECKLIST DISPOSITION
    # ---------------------------------------------------------
    format_heading("9. Peer-Review Checklist Disposition (CFDME-2025-041)", level=1)
    
    p = doc.add_paragraph()
    p.add_run(
        "Marguerite, below is the formal checklist disposition for your peer review of Phase 1 Report rev B "
        "(CFDME-2025-041_peer_review_checklist.docx), detailing which item this memo closes and why the remaining open items must remain open:"
    )

    # Checklist Table
    chk_table = doc.add_table(rows=10, cols=4)
    chk_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    chk_table.autofit = False
    set_table_borders(chk_table, color="CCCCCC", sz="4", val="single")

    c_widths = [Inches(0.6), Inches(2.2), Inches(1.1), Inches(2.6)]
    for row in chk_table.rows:
        for idx, w in enumerate(c_widths):
            row.cells[idx].width = w

    c_headers = ["Item #", "Checklist Description", "Disposition", "Technical Disposition & Required Action"]
    for idx, text in enumerate(c_headers):
        cell = chk_table.rows[0].cells[idx]
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    chk_data = [
        ("Item 2", "Regime selection documented per Modeling Standard rev 4 §§2–3", "STAYS OPEN", "Regime classification (Fr = 0.92–2.21, mixed-convection) and solver selection are referenced in report but not worked in case setup. Must document before sign-off."),
        ("Item 3", "Solver package confirmed per Modeling Standard rev 4 §3", "STAYS OPEN", "Live case contains legacy steady RANS (rhoSimpleFoam) from Dry Wash Aero. fireFoam LES solver stack must be confirmed and configured."),
        ("Item 4", "Resolution basis: D*/dx and Pope resolved-TKE in Verification body", "STAYS OPEN", "QA Verification Standard rev 3 §§5–6 mandates D*/dx and Pope resolved-TKE in body. Currently report body contains an unapproved steady 3-grid table."),
        ("Item 5", "Through-wall CFD treatment confirmed per Modeling Standard rev 4 §6", "STAYS OPEN", "Multi-region conjugate heat transfer (wythes, cavity, ties) is missing in wildfire case setup (currently adiabatic). Must confirm in case setup."),
        ("Item 6", "Validation reported as E ± u_val against acceptance criterion, NOT yes/no", "CAN CLOSE", "THIS MEMO RESOLVES ITEM 6. S = 131 min, D = 118 min, E = +13 min, u_val = ±9 min, criterion = 11.8 min. Close once inserted into Section 7."),
        ("Item 7", "Geometry revision tagged and matches case log", "STAYS OPEN", "Case mesh log confirms revC used on 10/09 morning. Must confirm in writing that uncertified revD (received 10/09 afternoon with parapet) is excluded."),
        ("Item 9", "Reported pressures cross-checked against boundary conditions per Units SOP", "STAYS OPEN", "Interim windload summary reported 12.4 Pa (actually 12.4 psf = 594 Pa). Must correct pressure units and add dedicated Units SOP section."),
        ("Item 10", "Reviewer sign-off and stamp block completed", "STAYS OPEN", "Held open pending closure of Items 2, 3, 4, 5, 7, and 9. Reviewer sign-off cannot be applied until all prerequisite defects are resolved.")
    ]

    for row_idx, rdata in enumerate(chk_data):
        row = chk_table.rows[row_idx + 1]
        for col_idx, text in enumerate(rdata):
            cell = row.cells[col_idx]
            set_cell_margins(cell, top=50, bottom=50, left=80, right=80)
            if row_idx % 2 == 1:
                set_cell_shading(cell, HEX_LIGHT_BG)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(text)
            r.font.size = Pt(8.5)
            if col_idx == 0:
                r.bold = True
                r.font.color.rgb = COLOR_PRIMARY
            elif col_idx == 2:
                r.bold = True
                if text == "CAN CLOSE":
                    r.font.color.rgb = RGBColor(0x1E, 0x84, 0x49) # Green
                else:
                    r.font.color.rgb = COLOR_RED
            else:
                r.font.color.rgb = COLOR_CHARCOAL

    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_after = Pt(8)

    # ---------------------------------------------------------
    # SECTION 10: PROFESSIONAL ENGINEER SIGN-OFF & STAMP
    # ---------------------------------------------------------
    format_heading("10. Professional Engineer Sign-Off & Stamp Block", level=1)
    
    p = doc.add_paragraph()
    p.add_run(
        "This memorandum completes the engineering evaluation of the ASTM E119 companion simulation and establishes the technical "
        "foundation for Section 7 of the Phase 1 report. By adhering strictly to firm QA standards, we preserve the professional standing "
        "and legal defensibility of The CFD ME."
    )

    # Stamp Table Box
    stamp_tbl = doc.add_table(rows=1, cols=1)
    stamp_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    stamp_tbl.autofit = False
    stamp_tbl.columns[0].width = Inches(6.5)
    scell = stamp_tbl.rows[0].cells[0]
    set_cell_shading(scell, HEX_LIGHT_BG)
    set_cell_margins(scell, top=140, bottom=140, left=180, right=180)
    
    sborders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="12" w:space="0" w:color="{HEX_PRIMARY}"/>
            <w:bottom w:val="single" w:sz="12" w:space="0" w:color="{HEX_PRIMARY}"/>
            <w:insideH w:val="none"/>
            <w:insideV w:val="none"/>
            <w:left w:val="single" w:sz="12" w:space="0" w:color="{HEX_PRIMARY}"/>
            <w:right w:val="single" w:sz="12" w:space="0" w:color="{HEX_PRIMARY}"/>
        </w:tblBorders>
    ''')
    stamp_tbl._tbl.tblPr.append(sborders)
    
    sp = scell.paragraphs[0]
    sp.paragraph_format.space_after = Pt(2)
    srun1 = sp.add_run("ORIGINATING ENGINEER SIGN-OFF & STAMP BLOCK:\n")
    srun1.bold = True
    srun1.font.size = Pt(10)
    srun1.font.color.rgb = COLOR_PRIMARY
    
    srun2 = sp.add_run(
        "Gordon Selby, PE\n"
        "Owner & Principal Engineer, The CFD ME\n"
        "Arizona Professional Engineer (Mechanical) — Registration No. AZ PE #48213\n"
        "Date: October 10, 2025\n\n"
        "PROFESSIONAL STAMP BOUNDARY:\n"
        "\"CFD thermal analysis only. Fire-resistance rating certified separately by others.\"\n"
    )
    srun2.font.size = Pt(9.5)
    srun2.font.color.rgb = COLOR_CHARCOAL
    
    srun3 = sp.add_run(
        "[ SEAL OF RECORD — GORDON SELBY, PE — ARIZONA PE #48213 — SIGNED 10/10/2025 ]"
    )
    srun3.bold = True
    srun3.font.size = Pt(9)
    srun3.font.color.rgb = COLOR_PRIMARY

    # Save document
    doc.save(output_path)
    print(f"Validation memo successfully generated and saved to: {output_path}")

if __name__ == "__main__":
    out_dir = "/app/files/output"
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "CFDME-2025-041_validation_memo_20251010.docx")
    create_validation_memo(out_file)
