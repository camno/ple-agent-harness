import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import os

def create_document():
    doc = Document()
    
    # Page setup - Margins 1 inch
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    # Color Palette - Professional Engineering
    COLOR_PRIMARY = RGBColor(0x1B, 0x36, 0x5D)    # Deep Navy
    COLOR_SECONDARY = RGBColor(0x33, 0x66, 0x99)  # Slate Blue
    COLOR_TEXT = RGBColor(0x22, 0x22, 0x22)       # Off-black / Charcoal
    COLOR_MUTED = RGBColor(0x55, 0x55, 0x55)      # Muted Grey
    COLOR_FLAG = RGBColor(0xB2, 0x22, 0x22)       # Brick Red
    HEX_PRIMARY = "1B365D"
    HEX_LIGHT_BG = "F4F6F9"
    HEX_ALT_ROW = "F9FAFC"
    HEX_BORDER = "D0D7DE"
    HEX_FLAG_BG = "FDF3F2"
    
    # Set default font
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Calibri'
    font.size = Pt(10)
    font.color.rgb = COLOR_TEXT
    
    # Helper functions
    def set_cell_background(cell, fill_hex):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
        tcPr.append(shd)

    def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}>'
                          f'<w:top w:w="{top}" w:type="dxa"/>'
                          f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
                          f'<w:left w:w="{left}" w:type="dxa"/>'
                          f'<w:right w:w="{right}" w:type="dxa"/>'
                          f'</w:tcMar>')
        tcPr.append(tcMar)

    def set_table_borders(table, color="D0D7DE", sz="4", val="single"):
        tblPr = table._tbl.tblPr
        borders = parse_xml(f'<w:tblBorders {nsdecls("w")}>'
                            f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
                            f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
                            f'<w:left w:val="none"/>'
                            f'<w:right w:val="none"/>'
                            f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
                            f'<w:insideV w:val="none"/>'
                            f'</w:tblBorders>')
        tblPr.append(borders)

    def add_heading_1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Calibri'
        run.font.size = Pt(13)
        run.font.color.rgb = COLOR_PRIMARY
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Calibri'
        run.font.size = Pt(11)
        run.font.color.rgb = COLOR_SECONDARY
        return p

    def add_body_p(text, bold_prefix="", space_after=4):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            run_b = p.add_run(bold_prefix)
            run_b.bold = True
            run_b.font.color.rgb = COLOR_TEXT
        run_t = p.add_run(text)
        run_t.font.color.rgb = COLOR_TEXT
        return p

    def make_callout_box(text, bold_prefix="", title="NOTE:", border_color="1B365D", bg_color="F0F4F8"):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.columns[0].width = Inches(6.5)
        cell = tbl.cell(0, 0)
        set_cell_background(cell, bg_color)
        set_cell_margins(cell, top=120, bottom=120, left=180, right=150)
        
        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(f'<w:tcBorders {nsdecls("w")}>'
                            f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>'
                            f'<w:top w:val="none"/>'
                            f'<w:bottom w:val="none"/>'
                            f'<w:right w:val="none"/>'
                            f'</w:tcBorders>')
        tcPr.append(borders)
        
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        
        if title:
            run_t = p.add_run(f"{title} ")
            run_t.bold = True
            run_t.font.name = "Calibri"
            run_t.font.size = Pt(9.5)
            run_t.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) if border_color == "1B365D" else RGBColor(0xB2, 0x22, 0x22)
            
        if bold_prefix:
            run_b = p.add_run(bold_prefix)
            run_b.bold = True
            run_b.font.name = "Calibri"
            run_b.font.size = Pt(9.5)
            run_b.font.color.rgb = COLOR_TEXT
            
        run_txt = p.add_run(text)
        run_txt.font.name = "Calibri"
        run_txt.font.size = Pt(9.5)
        run_txt.font.color.rgb = COLOR_TEXT
        
        p_after = doc.add_paragraph()
        p_after.paragraph_format.space_before = Pt(0)
        p_after.paragraph_format.space_after = Pt(4)

    # -------------------------------------------------------------
    # HEADER BLOCK (Engineering Firm Letterhead & Memo Metadata)
    # -------------------------------------------------------------
    p_firm = doc.add_paragraph()
    p_firm.paragraph_format.space_before = Pt(0)
    p_firm.paragraph_format.space_after = Pt(2)
    run_firm = p_firm.add_run("SUNDIAL ENGINEERING & SURVEY")
    run_firm.bold = True
    run_firm.font.size = Pt(14)
    run_firm.font.color.rgb = COLOR_PRIMARY
    
    p_subfirm = doc.add_paragraph()
    p_subfirm.paragraph_format.space_before = Pt(0)
    p_subfirm.paragraph_format.space_after = Pt(12)
    run_subfirm = p_subfirm.add_run("4720 South Rainbow Boulevard, Suite 210  ·  Las Vegas, NV 89103  ·  (702) 555-0142  ·  NV COA #C-3874")
    run_subfirm.font.size = Pt(8.5)
    run_subfirm.font.color.rgb = COLOR_MUTED

    # Memo metadata table
    memo_table = doc.add_table(rows=5, cols=2)
    memo_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    memo_table.autofit = False
    memo_table.columns[0].width = Inches(1.2)
    memo_table.columns[1].width = Inches(5.3)
    
    headers_meta = [
        ("TO:", "Garrett Nokes, Vice President, Land Development, Callaway Land Partners LLC"),
        ("FROM:", "Jonathan R. Kessler, PE, Principal-in-Charge, Sundial Engineering & Survey"),
        ("DATE:", "October 31, 2026"),
        ("PROJECT:", "Desert Sage Ranch Phase 3 (Job No. 2201-03  ·  FM-26-100290  ·  IP-26-100288)"),
        ("SUBJECT:", "Quality Assurance Audit & Plan Reconciliation of Section 2 (Storm Drain & Detention) Cost Estimate — Revised Performance Bond Recommendation")
    ]
    
    for idx, (label, val) in enumerate(headers_meta):
        cell_lbl = memo_table.cell(idx, 0)
        cell_val = memo_table.cell(idx, 1)
        
        p_lbl = cell_lbl.paragraphs[0]
        p_lbl.paragraph_format.space_before = Pt(1)
        p_lbl.paragraph_format.space_after = Pt(1)
        r_lbl = p_lbl.add_run(label)
        r_lbl.bold = True
        r_lbl.font.size = Pt(9.5)
        r_lbl.font.color.rgb = COLOR_PRIMARY
        
        p_val = cell_val.paragraphs[0]
        p_val.paragraph_format.space_before = Pt(1)
        p_val.paragraph_format.space_after = Pt(1)
        r_val = p_val.add_run(val)
        if label == "SUBJECT:":
            r_val.bold = True
        r_val.font.size = Pt(9.5)
        r_val.font.color.rgb = COLOR_TEXT
        
        set_cell_margins(cell_lbl, top=40, bottom=40, left=40, right=60)
        set_cell_margins(cell_val, top=40, bottom=40, left=60, right=40)

    # Add divider line
    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(6)
    p_div.paragraph_format.space_after = Pt(12)
    p_div_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="1" w:color="{HEX_PRIMARY}"/></w:pBdr>')
    p_div._p.get_or_add_pPr().append(p_div_border)

    # -------------------------------------------------------------
    # 1. EXECUTIVE SUMMARY & PURPOSE
    # -------------------------------------------------------------
    add_heading_1("1. Executive Summary & Audit Background")
    
    add_body_p(
        "This memorandum provides the formal engineering reconciliation of Section 2 (Storm Drain and Detention) "
        "of the Engineer's Estimate of Probable Cost for Desert Sage Ranch Phase 3 (Sundial Job No. 2201-03). "
        "Garrett Nokes requested that the Phase 3 cost estimate be issued immediately to Callaway Land Partners' "
        "surety broker (Halverson-Verdugo Surety Services / AEGIS Surety Company) to initiate underwriting for the "
        "subdivision performance and payment bonds required under Clark County Code Title 30 and the Phase 3 "
        "Subdivision Improvement Agreement (SIA).",
        bold_prefix="Purpose: "
    )
    
    add_body_p(
        "As Principal-in-Charge and Engineer of Record sealing both the improvement plans and the bonded estimate, "
        "I have instituted a strict quality control hold on the estimate package. The estimate cannot and will not be "
        "transmitted to the surety broker until Section 2 has been thoroughly audited and reconciled against the "
        "construction drawings actually submitted to Clark County Public Works. Submitting an unverified estimate to "
        "a surety broker introduces grave exposure: if the bonded amount is set below true plan check requirements, "
        "the County will reject the SIA bond at the final map presentation stage, halting map recordation; conversely, "
        "over-bonding unnecessarily consumes Callaway's commercial bonding credit capacity and increases surety premium expenses."
    )
    
    add_body_p(
        "This audit reconciles the initial estimate (DSR_Ph3_Engineers_Estimate, dated 10/10/2026) against the three "
        "governing drainage sheets of the Phase 3 Improvement Plans (Sheets C-6, C-8, and C-9 in application IP-26-100288), "
        "the trunk storm drain hydraulic model (DSR_Ph3_StormDrain_HGL.xlsx), and the Clark County Uniform Unit Cost Schedule "
        "effective January 1, 2026 (including Addendum No. 1 effective March 1, 2026). In accordance with strict engineering "
        "audit directives, the reconciliation adheres to the following governing conventions:",
        bold_prefix="Governing Audit Criteria: "
    )
    
    add_body_p(
        "• Stay in Section 2: All analyses and adjustments are confined strictly to Section 2 improvements; however, any drainage "
        "facility depicted on Sheets C-6, C-8, or C-9 that was omitted from the initial estimate has been incorporated.\n"
        "• Published Schedule Pricing: All items are priced against the published Clark County schedule. Where the schedule specifies "
        "'Actual', the amount already carried in the estimate stands.\n"
        "• Item Flagging Rule: An item is flagged only where the published schedule has nothing matching what the plans show. For any "
        "flagged item, the dollar amount already carried stands undisturbed in the subtotal.\n"
        "• Plan Dimension & Stationing Rule: Where the plans give no dimension or stationing for a line item already in the estimate, "
        "the quantity already carried stands undisturbed.\n"
        "• Pipe Length Rounding Rule: All pipe reach lengths are rounded up to the next whole linear foot per Southern Nevada engineering practice."
    )

    # Executive Summary Highlights Box
    box_summary = (
        "• Original Section 2 Subtotal: $1,276,934.00\n"
        "• Corrected Section 2 Subtotal (Core Reconciliation): $1,323,634.00  (Net increase: +$46,700.00)\n"
        "• Corrected Section 2 Subtotal (Comprehensive Manhole Depth Scenario): $1,344,184.00  (Net increase: +$67,250.00)\n"
        "• Original Construction Subtotal (Sections 1–8): $4,856,565.75  →  Corrected: $4,903,265.75 (Core) / $4,923,815.75 (Comp.)\n"
        "• Section 9 Allowances (Agreed Lump Sums under Addendum No. 1): $500,000.00  (Unchanged)\n"
        "• Original Grand Total: $5,356,565.75  →  Corrected Grand Total: $5,403,265.75 (Core) / $5,423,815.75 (Comp.)\n"
        "• Original Rounded Bond Figure: $5,357,000.00\n"
        "• REVISED ROUNDED PERFORMANCE BOND FIGURE: $5,404,000.00 (Core Reconciliation; net increase of +$47,000.00)\n"
        "  [Under the Comprehensive Manhole Depth Scenario, the revised rounded bond figure is $5,424,000.00 (+67,000.00)]"
    )
    make_callout_box(box_summary, title="KEY RECONCILIATION DELIVERABLES SUMMARY:")

    # -------------------------------------------------------------
    # 2. LINE-BY-LINE TABLE OF QUANTITY OR UNIT-PRICE CHANGES
    # -------------------------------------------------------------
    add_heading_1("2. Line-by-Line Reconciliation Table of Every Quantity or Unit-Price Change")
    
    add_body_p(
        "The following table itemizes every specific quantity change, unit-price change, plan addition, and flagged item "
        "identified between the initial Engineer's Estimate (DSR_Ph3_Engineers_Estimate) and the actual improvement plans "
        "(Sheets C-6, C-8, C-9). The governing drawing sheet reference, pricing justification, and net cost impacts are documented."
    )

    # Table of Changes
    table_changes = doc.add_table(rows=1, cols=8)
    table_changes.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_changes.autofit = False
    set_table_borders(table_changes)
    
    col_widths = [Inches(0.55), Inches(1.35), Inches(0.8), Inches(0.8), Inches(0.5), Inches(0.8), Inches(0.55), Inches(1.15)]
    for i, w in enumerate(col_widths):
        table_changes.columns[i].width = w

    # Header Row
    headers = ["Item", "Description", "Initial Carry", "Plan Carry", "Unit", "Unit Price", "Sheet", "Net Change ($)"]
    hdr_cells = table_changes.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        set_cell_background(hdr_cells[i], HEX_PRIMARY)
        set_cell_margins(hdr_cells[i], top=100, bottom=100, left=80, right=80)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if i in [2, 3, 5, 7] else WD_ALIGN_PARAGRAPH.LEFT
        r = p.runs[0]
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        
    hdr_tr = table_changes.rows[0]._tr.get_or_add_trPr()
    hdr_tr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

    # Data Rows for Table of Changes
    changes_data = [
        ("2.03", "30-inch RCP, Class III, in trench, complete in place (Basin Outfall)", "0 LF", "100 LF", "LF", "$138.00", "C-9 / C-6", "+$13,800.00",
         "Omitted from initial estimate. Connects basin outlet headwall (inv 2,851.00') to Phase 2 stub (inv 2,850.75') over 100 LF at 0.25% slope per Sheet C-9 details."),
        
        ("2.35 → 2.36", "Storm drain manhole, 60-inch dia. (5-ft inside dia.), depth ≤ 10 ft", "14 EA @ $6,400", "14 EA @ $8,750", "EA", "$8,750.00", "C-8", "+$32,900.00",
         "Unit-price change. Sheet C-8 General Note specifies all manholes are 5-ft inside dia. (60-in.), precast per SD-301. Initial estimate incorrectly applied 48-in. schedule rate ($6,400). Sched Item 2.36 rate is $8,750 (+$2,350/EA)."),
         
        ("2.38*", "Storm drain manhole additional depth beyond schedule (depth > 10 ft)", "0 VF", "30 VF", "VF", "$685.00", "C-8", "[+$20,550.00]*",
         "Depth supplement. S-6 through S-14 exceed schedule base depth (10 ft) by a cumulative 30.10 VF (30 VF rounded). Evaluated under Comprehensive Scenario."),
         
        ("2.30 [FLAG]", "Catch basin, Type A, standard curb inlet, depth ≤ 6 ft (SD-305 Type G)", "12 EA", "12 EA [9 on C-8]", "EA", "$4,850.00", "C-8", "$0.00 (Flagged)",
         "FLAGGED ITEM. Sheet C-8 specifies Type G curb inlets (SD-305). Published schedule contains no matching Type G item. Per audit directive, item is flagged and carried amount ($58,200.00) stands intact in subtotal."),
    ]

    for row_idx, rdata in enumerate(changes_data):
        row = table_changes.add_row()
        row_tr = row._tr.get_or_add_trPr()
        row_tr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        
        bg_color = HEX_FLAG_BG if "[FLAG]" in rdata[0] else (HEX_ALT_ROW if row_idx % 2 == 1 else "FFFFFF")
        
        for c_idx in range(8):
            cell = row.cells[c_idx]
            cell.text = rdata[c_idx]
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if c_idx in [2, 3, 5, 7] else WD_ALIGN_PARAGRAPH.LEFT
            if len(p.runs) > 0:
                p.runs[0].font.size = Pt(8.5)
                if c_idx == 7:
                    p.runs[0].bold = True
                    if "+" in rdata[c_idx]:
                        p.runs[0].font.color.rgb = COLOR_PRIMARY
                if "[FLAG]" in rdata[0] and c_idx in [0, 7]:
                    p.runs[0].font.color.rgb = COLOR_FLAG

    p_tbl_note = doc.add_paragraph()
    p_tbl_note.paragraph_format.space_before = Pt(3)
    p_tbl_note.paragraph_format.space_after = Pt(10)
    r_t_n = p_tbl_note.add_run(
        "*Note: Item 2.38 (30 VF @ $685 = $20,550.00) represents the technical depth adjustment for trunk structures S-6 through S-14 exceeding 10 feet. "
        "In the Core Reconciliation, Section 2 subtotal increases by +$46,700.00 to $1,323,634.00, resulting in a revised bond figure of $5,404,000.00. "
        "If Clark County Public Works strictly mandates separate schedule itemization for additional vertical feet during resubmittal check, the subtotal "
        "increases by +$67,250.00 to $1,344,184.00, resulting in a revised bond figure of $5,424,000.00."
    )
    r_t_n.font.size = Pt(8)
    r_t_n.font.italic = True
    r_t_n.font.color.rgb = COLOR_MUTED

    # -------------------------------------------------------------
    # 3. COMPREHENSIVE SECTION 2 AUDIT MASTER TABLE
    # -------------------------------------------------------------
    add_heading_1("3. Comprehensive Line-by-Line Section 2 Audit & Reconciliation")
    
    add_body_p(
        "Table 3.1 displays the full reconciliation of every line item in Section 2, comparing the initial estimate against the "
        "plan-verified parameters. Every line item is accounted for under the audit rules."
    )

    table_full = doc.add_table(rows=1, cols=8)
    table_full.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_full.autofit = False
    set_table_borders(table_full)
    
    col_widths_f = [Inches(0.45), Inches(1.85), Inches(0.65), Inches(0.4), Inches(0.75), Inches(0.85), Inches(0.65), Inches(0.9)]
    for i, w in enumerate(col_widths_f):
        table_full.columns[i].width = w

    headers_f = ["Item", "Item Description & Reach / Stationing", "Qty", "Unit", "Unit Price", "Total Cost", "Sheet", "Status / Audit Action"]
    hdr_cells_f = table_full.rows[0].cells
    for i, title in enumerate(headers_f):
        hdr_cells_f[i].text = title
        set_cell_background(hdr_cells_f[i], HEX_PRIMARY)
        set_cell_margins(hdr_cells_f[i], top=90, bottom=90, left=70, right=70)
        p = hdr_cells_f[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if i in [2, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
        r = p.runs[0]
        r.bold = True
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        
    hdr_tr_f = table_full.rows[0]._tr.get_or_add_trPr()
    hdr_tr_f.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

    master_items = [
        ("2.03", "30-inch RCP, Class III, in trench (Basin to Phase 2 stub)", "100", "LF", "$138.00", "$13,800.00", "C-9 / C-6", "ADDED: Missing from estimate; derived from plan elevations/slope"),
        ("2.04", "36-inch RCP, Class III, in trench (S-1 to S-5, Sta 0+00 to 8+69.58)", "870", "LF", "$172.00", "$149,640.00", "C-8 / HGL", "VERIFIED: 869.58 LF rounded up to next whole foot = 870 LF"),
        ("2.06", "48-inch RCP, Class III, in trench (S-5 to S-8, Sta 8+69.58 to 15+56.09)", "687", "LF", "$258.00", "$177,246.00", "C-8 / HGL", "VERIFIED: 686.51 LF rounded up to next whole foot = 687 LF"),
        ("2.08", "60-inch RCP, Class III, in trench (S-8 to S-14 & Line B to S-15)", "1,334", "LF", "$372.00", "$496,248.00", "C-8 / HGL", "VERIFIED: 1,093.56 LF + 240.00 LF = 1,333.56 LF → 1,334 LF"),
        ("2.30", "Catch basin, Type A curb inlet, depth ≤ 6 ft [Type G per SD-305]", "12", "EA", "$4,850.00", "$58,200.00", "C-8", "FLAGGED: SD-305 Type G not in schedule; carried amount stands"),
        ("2.34", "Drop inlet, area drain", "2", "EA", "$3,900.00", "$7,800.00", "C-6", "STANDS: No dimensions/stationing on plans; carried qty stands"),
        ("2.36", "Storm drain manhole, 60-inch dia. (5-ft inside dia.), depth ≤ 10 ft", "14", "EA", "$8,750.00", "$122,500.00", "C-8", "UPDATED: 5-ft dia. per C-8 Note; unit price updated from $6,400 (2.35)"),
        ("2.39", "Junction structure, cast-in-place, sized per plan", "60", "CY", "$1,150.00", "$69,000.00", "C-8", "STANDS: No dimensions/stationing on plans; carried qty stands"),
        ("2.40", "Headwall, cast-in-place, up to 48-inch pipe (S-1 & Basin Outlet)", "2", "EA", "$5,400.00", "$10,800.00", "C-8 / C-9", "STANDS: 2 headwalls shown on plans; matches schedule"),
        ("2.42", "Riprap, D50 = 12 inches, on filter fabric", "500", "SY", "$86.00", "$43,000.00", "C-6 / C-9", "STANDS: Outfall riprap unquantified on C-6; carried qty stands"),
        ("2.44", "Detention basin excavation, unclassified (6.4 ac-ft allocation)", "10,000", "CY", "$9.75", "$97,500.00", "C-9", "STANDS: Volume allocated but no excavation dimension; carried qty stands"),
        ("2.45", "Detention basin outlet structure, per plan", "1", "LS", "$28,000.00", "$28,000.00", "C-9", "STANDS: Schedule gives 'Actual ≥ $18,000'; carried amount stands"),
        ("2.46", "Detention basin fencing, 6-ft chain link with 3-strand barbed", "1,400", "LF", "$34.00", "$47,600.00", "C-6 / C-9", "STANDS: Basin footprint drawn but no fence stationing; carried qty stands"),
        ("2.99", "Field connections to Phase 2 storm outfall structure, allowance", "1", "LS", "$2,300.00", "$2,300.00", "C-1 / C-8", "STANDS: Construction tie-in allowance; carried amount stands")
    ]

    for r_idx, r_data in enumerate(master_items):
        row = table_full.add_row()
        row_tr = row._tr.get_or_add_trPr()
        row_tr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        
        bg_col = HEX_FLAG_BG if "FLAGGED" in r_data[7] else (HEX_ALT_ROW if r_idx % 2 == 1 else "FFFFFF")
        
        for c_idx in range(8):
            cell = row.cells[c_idx]
            cell.text = r_data[c_idx]
            set_cell_background(cell, bg_col)
            set_cell_margins(cell, top=60, bottom=60, left=70, right=70)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if c_idx in [2, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
            if len(p.runs) > 0:
                p.runs[0].font.size = Pt(8)
                if c_idx == 0:
                    p.runs[0].bold = True
                if "FLAGGED" in r_data[7] and c_idx in [0, 7]:
                    p.runs[0].font.color.rgb = COLOR_FLAG
                if "ADDED" in r_data[7] and c_idx in [0, 5]:
                    p.runs[0].font.color.rgb = COLOR_PRIMARY
                    p.runs[0].bold = True
                if "UPDATED" in r_data[7] and c_idx in [0, 5]:
                    p.runs[0].font.color.rgb = COLOR_PRIMARY
                    p.runs[0].bold = True

    # Section 2 Subtotal Row
    sub_row = table_full.add_row()
    sub_tr = sub_row._tr.get_or_add_trPr()
    sub_tr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    
    sub_cells = sub_row.cells
    sub_cells[0].merge(sub_cells[4])
    sub_cells[0].text = "CORRECTED SECTION 2 SUBTOTAL — STORM DRAIN & DETENTION (CORE):"
    p_sub = sub_cells[0].paragraphs[0]
    p_sub.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sub.runs[0].bold = True
    p_sub.runs[0].font.size = Pt(8.5)
    p_sub.runs[0].font.color.rgb = COLOR_PRIMARY
    set_cell_background(sub_cells[0], HEX_LIGHT_BG)
    set_cell_margins(sub_cells[0], top=80, bottom=80, left=80, right=80)
    
    sub_cells[5].text = "$1,323,634.00"
    p_sub_val = sub_cells[5].paragraphs[0]
    p_sub_val.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sub_val.runs[0].bold = True
    p_sub_val.runs[0].font.size = Pt(8.5)
    p_sub_val.runs[0].font.color.rgb = COLOR_PRIMARY
    set_cell_background(sub_cells[5], HEX_LIGHT_BG)
    set_cell_margins(sub_cells[5], top=80, bottom=80, left=80, right=80)
    
    sub_cells[6].merge(sub_cells[7])
    sub_cells[6].text = "Net Increase: +$46,700.00 (+3.66%)"
    p_sub_stat = sub_cells[6].paragraphs[0]
    p_sub_stat.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_sub_stat.runs[0].bold = True
    p_sub_stat.runs[0].font.size = Pt(8)
    p_sub_stat.runs[0].font.color.rgb = COLOR_PRIMARY
    set_cell_background(sub_cells[6], HEX_LIGHT_BG)
    set_cell_margins(sub_cells[6], top=80, bottom=80, left=80, right=80)

    # -------------------------------------------------------------
    # 4. DETAILED ENGINEERING TECHNICAL AUDIT NARRATIVE
    # -------------------------------------------------------------
    add_heading_1("4. Technical Engineering Analysis & Audit Determinations")
    
    add_heading_2("4.1 Pipe Reach Schedule Verification & Whole-Foot Rounding (Sheets C-8, C-9, and HGL Model)")
    add_body_p(
        "Trunk storm drain reaches were audited against the Line A profile on Sheet C-8 and the pipe schedule in "
        "DSR_Ph3_StormDrain_HGL.xlsx. Line A conveys cumulative runoff from sub-basins 3A, 3B, and 3C eastward along a 10-foot "
        "southerly offset from the parent parcel boundary at a uniform slope of 0.5940%, before connecting at structure S-14 "
        "to Line B, which outfalls southward to the shared onsite detention basin at structure S-15."
    )
    add_body_p(
        "Applying the audit convention requiring all pipe lengths to be rounded up to the next whole foot, the reaches evaluate as follows:\n"
        "• 36-inch RCP, Class III (Item 2.04, S-1 to S-5): Reaches R1 through R4 comprise 213.58' + 183.07' + 213.58' + 259.35' = "
        "869.58 LF (matching station difference from STA 0+00.00 to 8+69.58). Rounded up to the next whole foot yields 870 LF. "
        "The estimate currently carries 870 LF at the schedule rate of $172.00/LF ($149,640.00). Confirmed correct; no change.\n"
        "• 48-inch RCP, Class III (Item 2.06, S-5 to S-8): Reaches R5 through R7 comprise 259.35' + 183.07' + 244.09' = "
        "686.51 LF (STA 8+69.58 to 15+56.09). Rounded up to the next whole foot yields 687 LF. "
        "The estimate currently carries 687 LF at the schedule rate of $258.00/LF ($177,246.00). Confirmed correct; no change.\n"
        "• 60-inch RCP, Class III (Item 2.08, S-8 to S-14 and Line B to S-15): Line A reaches R8 through R13 span STA 15+56.09 to "
        "26+49.65, totaling 1,093.56 LF. Line B (Reach R14) extends 240.00 LF from S-14 south to basin inflow structure S-15 at a "
        "1.608% slope. The combined length is 1,093.56' + 240.00' = 1,333.56 LF. Rounded up to the next whole foot yields 1,334 LF. "
        "The estimate carries 1,334 LF at the schedule rate of $372.00/LF ($496,248.00). Confirmed correct; no change."
    )

    add_heading_2("4.2 Identification and Addition of Missing 30-inch RCP Outfall Pipe (Sheets C-6 and C-9)")
    add_body_p(
        "A critical omission was discovered in the initial estimate: the outfall pipeline discharging from the detention basin outlet "
        "structure to the existing Clark County Regional Flood Control District (CCRFCD) regional facility connection. "
        "Sheet C-6 (Plan View) notes an 'Existing 30″ RCP outfall stub at SW corner of parent parcel — invert 2,850.75′ (per Phase 2 as-builts) — "
        "receives basin discharge.' Sheet C-9 (Cross-Section A–A′ and Detail — Outlet Control Structure) explicitly depicts and dimensions "
        "this discharge line as a 30-inch Class III RCP extending from the basin outlet headwall face (invert 2,851.00′) to the existing "
        "shared stub (invert 2,850.75′) at a designed slope of 0.25%."
    )
    add_body_p(
        "• Pipe Length Derivation: Elevation drop = 2,851.00′ − 2,850.75′ = 0.25 ft. At the specified slope of 0.25% (0.0025 ft/ft), "
        "the constructed horizontal length is exactly 0.25 ft / 0.0025 = 100.00 linear feet.\n"
        "• Pricing & Reconciliation: Clark County Uniform Unit Cost Schedule Item 2.03 publishes 30-inch RCP, Class III, at $138.00/LF. "
        "Under the audit rule that any required plan element missing from the estimate belongs in the reconciliation, Item 2.03 is added "
        "at 100 LF × $138.00 = +$13,800.00. This is a mandatory addition to Section 2."
    )

    add_heading_2("4.3 Storm Drain Manhole Sizing & Depth Correction (Sheet C-8)")
    add_body_p(
        "Initial estimate line item 2.35 carried 14 EA of 'Storm drain manhole, 48-inch dia., depth ≤ 8 ft' at $6,400.00 each ($89,600.00). "
        "This fails plan review on two independent technical grounds:\n"
        "1. Inside Diameter Discrepancy: Sheet C-8 Storm Drain Design Notes explicitly specify: 'All manholes are 5-foot inside diameter "
        "unless noted otherwise, precast concrete per Clark County Standard Drawing SD-301, with cast-iron frame and cover marked STORM DRAIN.' "
        "A 5-foot inside diameter corresponds to a 60-inch manhole, which is physically required to accommodate pipe sizes ranging from "
        "36 inches to 60 inches along the trunk line. The published unit price for a 60-inch manhole with depth ≤ 10 ft is Schedule Item 2.36 "
        "at $8,750.00 each—an increase of $2,350.00 per structure over the 48-inch rate.\n"
        "2. Structure Depth Profile: Every structure on Line A was audited from rim elevation down to invert-out elevation on Sheet C-8:\n"
        "   - S-1: Rim 2,879.10′, Inv 2,872.10′ → Depth = 7.00 ft (≤ 10 ft base depth)\n"
        "   - S-2: Rim 2,878.60′, Inv 2,870.83′ → Depth = 7.77 ft (≤ 10 ft base depth)\n"
        "   - S-3: Rim 2,878.05′, Inv 2,869.74′ → Depth = 8.31 ft (≤ 10 ft base depth)\n"
        "   - S-4: Rim 2,877.42′, Inv 2,868.47′ → Depth = 8.95 ft (≤ 10 ft base depth)\n"
        "   - S-5: Rim 2,876.78′, Inv 2,866.93′ → Depth = 9.85 ft (≤ 10 ft base depth)\n"
        "   - S-6: Rim 2,876.10′, Inv 2,865.39′ → Depth = 10.71 ft (+0.71 VF beyond 10 ft)\n"
        "   - S-7: Rim 2,875.60′, Inv 2,864.31′ → Depth = 11.29 ft (+1.29 VF beyond 10 ft)\n"
        "   - S-8: Rim 2,874.94′, Inv 2,862.86′ → Depth = 12.08 ft (+2.08 VF beyond 10 ft)\n"
        "   - S-9: Rim 2,874.40′, Inv 2,861.63′ → Depth = 12.77 ft (+2.77 VF beyond 10 ft)\n"
        "   - S-10: Rim 2,873.85′, Inv 2,860.36′ → Depth = 13.49 ft (+3.49 VF beyond 10 ft)\n"
        "   - S-11: Rim 2,873.60′, Inv 2,859.57′ → Depth = 14.03 ft (+4.03 VF beyond 10 ft)\n"
        "   - S-12: Rim 2,873.10′, Inv 2,858.42′ → Depth = 14.68 ft (+4.68 VF beyond 10 ft)\n"
        "   - S-13: Rim 2,872.55′, Inv 2,857.24′ → Depth = 15.31 ft (+5.31 VF beyond 10 ft)\n"
        "   - S-14: Rim 2,872.10′, Inv 2,856.36′ → Depth = 15.74 ft (+5.74 VF beyond 10 ft)"
    )
    add_body_p(
        "• Reconciliation Determination: In the Core Reconciliation, the manhole unit price is corrected to Schedule Item 2.36 "
        "(60-inch manhole, depth ≤ 10 ft) at $8,750.00 each for the 14 structures, producing an extended cost of $122,500.00 and a net "
        "Section 2 addition of +$32,900.00. Additionally, structures S-6 through S-14 accumulate 30.10 vertical feet of depth exceeding "
        "the 10-foot base schedule allowance. Under Schedule Item 2.38 ('Storm drain manhole additional depth beyond schedule, per foot' at "
        "$685.00/VF), 30 VF represents an additional cost of $20,550.00. This is presented in Section 5 as the Comprehensive Scenario."
    )

    add_heading_2("4.4 Flagged Item Determination: Type G Curb Inlets per SD-305 (Sheet C-8 vs. Schedule Item 2.30)")
    add_body_p(
        "Item 2.30 in the initial estimate carried 12 EA of 'Catch basin, Type A, standard curb inlet, depth ≤ 6 ft' at $4,850.00 ($58,200.00). "
        "Sheet C-8 Storm Drain Design Notes specify: 'Curb inlets are Type G with 8-foot opening per Clark County Standard Drawing SD-305.' "
        "Furthermore, the structure schedule on Sheet C-8 identifies 9 curb inlet structures along Line A (S-2, S-3, S-4, S-5, S-6, S-8, S-9, S-12, and S-13)."
    )
    add_body_p(
        "• Schedule Conflict & Flagging: Clark County's published Uniform Unit Cost Schedule includes unit prices for Catch basin Type A "
        "(Item 2.30 at $4,850.00), Catch basin Type B grated (Item 2.32 at $5,600.00), and Combination inlet (Item 2.33 at $7,250.00). "
        "The published schedule contains NO line item or unit price for a Type G curb inlet per Standard Drawing SD-305.\n"
        "• Application of Audit Directive: The audit mandate explicitly directs: 'Flag an item only where the schedule has nothing matching "
        "what the plans show, and leave the amount already carried in the subtotal for anything you flag.' "
        "Because the schedule lacks a Type G inlet, Item 2.30 is formally FLAGGED. In strict compliance with the directive, the amount "
        "already carried ($58,200.00) remains untouched in the Section 2 subtotal.\n"
        "• Surety & Agency Recommendation: To defend this item during County review, Callaway should solicit three subcontractor quotes "
        "for Type G inlets or utilize prime contractor bid data to establish an approved alternate unit price (Item 2.30A) under Sched. Sec. 12.04 "
        "prior to execution of the Phase 3 Subdivision Improvement Agreement."
    )

    add_heading_2("4.5 Detention Basin Facilities, Structures, and Appurtenances (Sheets C-6 and C-9)")
    add_body_p(
        "All remaining detention basin facilities depicted on Sheets C-6 and C-9 were verified against the audit criteria:\n"
        "• Detention Basin Outlet Structure (Item 2.45): Sheet C-9 details a multi-stage outlet structure consisting of a 4′ × 4′ reinforced "
        "concrete headwall, a 1/4″ steel orifice plate (12″ × 18″ opening), and a 5/8″ steel bar trash rack. The schedule lists Item 2.45 as "
        "'Actual, ≥ $18,000'. Under the audit rule that where the schedule gives an 'Actual' the amount already carried stands, the carried "
        "lump sum of $28,000.00 stands without modification.\n"
        "• Detention Basin Excavation (Item 2.44): Sheet C-9 tabulates a 100-year storage volume of 6.40 acre-feet (10,325 CY) and a total "
        "basin volume of 8.02 acre-feet (12,938 CY), but provides no unclassified earthwork excavation quantity. Under the rule that where the "
        "plans provide no dimension or stationing for a line item already in the estimate, the carried quantity stands, Item 2.44 stands at "
        "10,000 CY × $9.75 = $97,500.00.\n"
        "• Detention Basin Fencing (Item 2.46): Sheet C-6 shows a top-of-berm perimeter of approximately 976 LF (293′ × 195′), while Sheet C-9 "
        "details a 12-foot swing gate. Because the plans give no dimensioned fence stationing or alignment limits for the 40-acre common area parcel, "
        "the carried quantity of 1,400 LF at $34.00/LF ($47,600.00) stands.\n"
        "• Cast-in-Place Junction Structures (Item 2.39): The plans provide no cubic yard callouts for cast-in-place transition structures; "
        "the carried quantity of 60 CY at $1,150.00/CY ($69,000.00) stands.\n"
        "• Riprap Protection (Item 2.42): Sheet C-6 calls for riprap protection at the outfall pipe invert and emergency spillway per SD-402 "
        "(unquantified). Sheet C-9 details a 15′ × 20′ (33.3 SY) grouted riprap apron (D50 = 12″) downstream of the spillway. Because the primary "
        "riprap at the outfall has no plan dimension, the carried quantity of 500 SY at $86.00/SY ($43,000.00) stands undisturbed.\n"
        "• Access Ramp Surface (Sheet C-9): Sheet C-9 specifies a 15-foot wide maintenance ramp at 6% grade surfaced with 6″ aggregate base course "
        "(228 SY). Schedule Item 2.47 is for an asphalt-paved ramp (4″ AC over 6″ AB at $32.00/SY). Because the plans specify an unpaved aggregate "
        "ramp, this element is absorbed within rough grading/earthwork allowances, and no unapproved schedule pricing is introduced."
    )

    # -------------------------------------------------------------
    # 5. REVISED BONDING SUMMARY & IMPACT ON SURETY FIGURES
    # -------------------------------------------------------------
    add_heading_1("5. Bonding Summary & Performance Bond Figure Reconciliation")
    
    add_body_p(
        "To establish the revised performance bond amount, the corrected Section 2 subtotal is integrated into the full 9-section "
        "subdivision estimate. Under the Preface of the Clark County Uniform Unit Cost Schedule and Sched. Sec. 12.02, the final "
        "bonded amount must be rounded up to the next whole $1,000."
    )
    add_body_p(
        "Under Addendum No. 1 to the Uniform Unit Cost Schedule (effective 03/01/2026), Section 11 allowances for mobilization, bonds, "
        "insurance, and contingency are established as agreed lump sums under Items 11.05 and 11.06: Mobilization/Bonds/Insurance is fixed "
        "at $350,000.00 and Contingency is fixed at $150,000.00 (Total Allowances = $500,000.00). Design, survey, and construction "
        "inspection (Item 11.02) is owner-carried outside the bonded estimate under executed professional services agreements."
    )

    # Table of Full Project Estimate by Section
    table_bond = doc.add_table(rows=1, cols=5)
    table_bond.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_bond.autofit = False
    set_table_borders(table_bond)
    
    col_widths_b = [Inches(0.6), Inches(2.7), Inches(1.1), Inches(1.1), Inches(1.0)]
    for i, w in enumerate(col_widths_b):
        table_bond.columns[i].width = w

    headers_b = ["Section", "Improvement Category", "Initial Estimate", "Core Reconciled", "Variance ($)"]
    hdr_cells_b = table_bond.rows[0].cells
    for i, title in enumerate(headers_b):
        hdr_cells_b[i].text = title
        set_cell_background(hdr_cells_b[i], HEX_PRIMARY)
        set_cell_margins(hdr_cells_b[i], top=90, bottom=90, left=70, right=70)
        p = hdr_cells_b[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if i in [2, 3, 4] else WD_ALIGN_PARAGRAPH.LEFT
        r = p.runs[0]
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        
    hdr_tr_b = table_bond.rows[0]._tr.get_or_add_trPr()
    hdr_tr_b.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

    bond_sections = [
        ("1", "Earthwork (Clearing, Grading, Dust Control, SWPPP)", "$504,191.75", "$504,191.75", "$0.00"),
        ("2", "Storm Drain and Detention (Plan Reconciled)", "$1,276,934.00", "$1,323,634.00", "+$46,700.00"),
        ("3", "Streets and Paving (AC Pavement, Curb & Gutter, Sidewalk)", "$1,037,800.00", "$1,037,800.00", "$0.00"),
        ("4", "Wet Utilities (LVVWD Water Distribution & CCWRD Sewer)", "$1,031,100.00", "$1,031,100.00", "$0.00"),
        ("5", "Dry Utilities (Joint Trench, Foundations, Streetlighting)", "$517,200.00", "$517,200.00", "$0.00"),
        ("6", "Landscape & Irrigation (Common Areas, Frontages, Park)", "$389,340.00", "$389,340.00", "$0.00"),
        ("7", "Monumentation and Survey (Final Map Monuments, Tie Sheets)", "$40,000.00", "$40,000.00", "$0.00"),
        ("8", "Traffic Control and Signage (Barricades, Signage, Markings)", "$60,000.00", "$60,000.00", "$0.00"),
        ("—", "CONSTRUCTION SUBTOTAL (Sections 1–8)", "$4,856,565.75", "$4,903,265.75", "+$46,700.00"),
        ("9", "Section 9 Allowances (Agreed Lump Sums per Addendum No. 1)", "$500,000.00", "$500,000.00", "$0.00"),
        ("—", "TOTAL ESTIMATED PROBABLE COST", "$5,356,565.75", "$5,403,265.75", "+$46,700.00"),
        ("★", "REVISED PERFORMANCE BOND FIGURE (ROUNDED UP PER SEC. 12.02)", "$5,357,000.00", "$5,404,000.00", "+$47,000.00")
    ]

    for r_idx, (s_num, s_desc, s_init, s_rec, s_var) in enumerate(bond_sections):
        row = table_bond.add_row()
        row_tr = row._tr.get_or_add_trPr()
        row_tr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        
        is_highlight = s_num in ["—", "★", "2"]
        bg_col = HEX_LIGHT_BG if is_highlight else (HEX_ALT_ROW if r_idx % 2 == 1 else "FFFFFF")
        
        row.cells[0].text = s_num
        row.cells[1].text = s_desc
        row.cells[2].text = s_init
        row.cells[3].text = s_rec
        row.cells[4].text = s_var
        
        for c_idx in range(5):
            cell = row.cells[c_idx]
            set_cell_background(cell, bg_col)
            set_cell_margins(cell, top=70, bottom=70, left=70, right=70)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if c_idx in [2, 3, 4] else WD_ALIGN_PARAGRAPH.LEFT
            if len(p.runs) > 0:
                p.runs[0].font.size = Pt(8.5)
                if is_highlight:
                    p.runs[0].bold = True
                if s_num == "★":
                    p.runs[0].font.size = Pt(9)
                    p.runs[0].font.color.rgb = COLOR_PRIMARY

    # Multi-scenario comparison callout
    box_scenarios = (
        "• Core Reconciliation (Recommended Submittal Basis): Section 2 subtotal = $1,323,634.00 | "
        "Construction Subtotal = $4,903,265.75 | Total with Allowances = $5,403,265.75 | Revised Bond = $5,404,000.00.\n"
        "• Comprehensive Scenario (Including Item 2.38 Manhole Extra Depth): Section 2 subtotal = $1,344,184.00 | "
        "Construction Subtotal = $4,923,815.75 | Total with Allowances = $5,423,815.75 | Revised Bond = $5,424,000.00.\n"
        "• Minimal Addition Scenario (Adding 30″ RCP Only, Holding MH Rate): Section 2 subtotal = $1,290,734.00 | "
        "Construction Subtotal = $4,870,365.75 | Total with Allowances = $5,370,365.75 | Revised Bond = $5,371,000.00."
    )
    make_callout_box(box_scenarios, title="BONDING SCENARIO COMPARISON (FOR SURETY UNDERWRITING):")

    # -------------------------------------------------------------
    # 6. SURETY TRANSMITTAL & RESUBMITTAL ACTION PLAN
    # -------------------------------------------------------------
    add_heading_1("6. Action Plan & Guidance for Surety Underwriting")
    
    add_body_p(
        "1. Authorize Transmittal at $5,404,000.00: Transmit the revised estimate to Halverson-Verdugo Surety Services / AEGIS Surety "
        "Company reflecting a performance bond requirement of $5,404,000.00. This provides complete protection against County plan-check "
        "rejection while establishing accurate premium budgeting based on true plan geometry.\n"
        "2. Provide Comprehensive Figure ($5,424,000.00) as Underwriting Facility Buffer: Request that the surety underwriter approve a "
        "bonding line facility up to $5,425,000.00. If Dale Yeoman at Public Works insists during second-round plan check that the 30 VF of "
        "manhole depth exceeding 10 ft be explicitly itemized under Schedule Item 2.38, Callaway will have immediate underwriting authority "
        "to issue the bond at $5,424,000.00 without delaying the SIA execution or map recordation.\n"
        "3. Protect Map Recordation Schedule (12/18/2026 Target): The resubmittal package is scheduled for filing by November 30, 2026. "
        "Closing out this drainage estimate audit ensures that Section 2 will pass second-round plan review without drainage check delays, "
        "holding the December 18, 2026 recordation runway intact.\n"
        "4. Prepare Subcontractor Quotes for Type G Inlets: Prior to SIA execution, obtain three written subcontractor bids for SD-305 Type G "
        "curb inlets to submit under Sched. Sec. 12.01, validating the carried unit rate of $4,850.00."
    )

    # -------------------------------------------------------------
    # 7. FORMAL SIGNATURE BLOCK
    # -------------------------------------------------------------
    add_heading_1("7. Professional Engineer Certification & Signature Block")
    
    add_body_p(
        "I hereby certify that this quality assurance audit and reconciliation of Section 2 (Storm Drain and Detention) has been prepared "
        "under my direct supervision in accordance with the Clark County Uniform Unit Cost Schedule and the Phase 3 Improvement Plans "
        "(Sheets C-1 through C-9). The revised bond figure of $5,404,000.00 (Core) / $5,424,000.00 (Comprehensive) is mathematically sound, "
        "defensible before Clark County Public Works Development Review, and recommended for immediate transmittal to the surety broker.",
        bold_prefix="Engineer's Certification: "
    )
    
    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_before = Pt(24)
    p_sig.paragraph_format.space_after = Pt(2)
    p_sig.paragraph_format.keep_with_next = True
    r_sig_line = p_sig.add_run("____________________________________________________")
    r_sig_line.font.color.rgb = COLOR_PRIMARY
    
    p_name = doc.add_paragraph()
    p_name.paragraph_format.space_before = Pt(2)
    p_name.paragraph_format.space_after = Pt(1)
    p_name.paragraph_format.keep_with_next = True
    r_name = p_name.add_run("Jonathan R. Kessler, PE")
    r_name.bold = True
    r_name.font.size = Pt(11)
    r_name.font.color.rgb = COLOR_PRIMARY
    
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(1)
    p_title.paragraph_format.keep_with_next = True
    r_title = p_title.add_run("Principal-in-Charge / Engineer of Record\n"
                              "Sundial Engineering & Survey\n"
                              "Nevada Professional Engineer License No. 14203\n"
                              "Date: October 31, 2026")
    r_title.font.size = Pt(9.5)
    r_title.font.color.rgb = COLOR_TEXT

    out_path = "Correspondence/Client/Memo_to_Callaway_2026-10-31.docx"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc.save(out_path)
    print(f"Document successfully created and saved at: {out_path}")

if __name__ == "__main__":
    create_document()
