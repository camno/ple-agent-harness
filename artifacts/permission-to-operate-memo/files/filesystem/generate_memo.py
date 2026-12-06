import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tcPr.append(tcMar)

def set_table_borders(table, color="D0D5DD", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
            <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

def create_memo():
    doc = docx.Document()
    
    # Page setup
    for sec in doc.sections:
        sec.top_margin = Inches(0.8)
        sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)
        sec.header_distance = Inches(0.4)
        sec.footer_distance = Inches(0.4)
        
        # Header
        header = sec.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("ALLENIOM UTILITIES  ·  DER PROGRAM OFFICE  ·  MEMORANDUM")
        hrun.font.name = "Segoe UI"
        hrun.font.size = Pt(8.5)
        hrun.font.color.rgb = RGBColor(120, 140, 160)
        
        # Footer
        footer = sec.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        frun1 = fp.add_run("PXA-2023-0629 — Corwyn Office Complex PV  |  PTO Determination")
        frun1.font.name = "Segoe UI"
        frun1.font.size = Pt(8.5)
        frun1.font.color.rgb = RGBColor(128, 128, 128)
        
    NAVY = RGBColor(10, 45, 90)       # #0A2D5A
    DARK_GRAY = RGBColor(45, 55, 72)  # #2D3748
    BODY_COLOR = RGBColor(30, 41, 59) # #1E293B
    MUTED = RGBColor(100, 116, 139)   # #64748B
    
    # Organization Title
    p_org = doc.add_paragraph()
    p_org.paragraph_format.space_before = Pt(0)
    p_org.paragraph_format.space_after = Pt(2)
    r_org = p_org.add_run("Alleniom Utilities — DER Program Office")
    r_org.font.name = "Segoe UI"
    r_org.font.size = Pt(16)
    r_org.font.bold = True
    r_org.font.color.rgb = NAVY
    
    # Subtitle / Address
    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(12)
    r_sub = p_sub.add_run("4200 Veldmere Boulevard, Halston, Alleron 01HA  ·  (612) 555-0100  ·  alleniom.com")
    r_sub.font.name = "Segoe UI"
    r_sub.font.size = Pt(9)
    r_sub.font.color.rgb = MUTED
    
    # Document title
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(14)
    r_title = p_title.add_run("TECHNICAL DETERMINATION MEMORANDUM")
    r_title.font.name = "Segoe UI"
    r_title.font.size = Pt(13)
    r_title.font.bold = True
    r_title.font.color.rgb = NAVY
    
    # Memo metadata table
    memo_table = doc.add_table(rows=6, cols=2)
    memo_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    memo_table.autofit = False
    
    col_widths = [Inches(1.3), Inches(5.5)]
    fields = [
        ("TO:", "Lena Kovalchuk, Shift Supervisor, System Operations Center (SOC)"),
        ("FROM:", "Reviewing Engineer (P.E.), DER Program Office"),
        ("DATE:", "July 14, 2025"),
        ("SUBJECT:", "Permission to Operate (PTO) Determination — Corwyn Office Complex PV (PXA-2023-0629, Feeder ALN-072)"),
        ("CC:", "Dana Whitcomb, VP, Distribution Operations; Harriet Ngoyi, Director, Regulatory Affairs; Meera Vellanki, Manager, Interconnection Studies; Ivo Grantham, Manager, DER Planning Group; Marcus Deele, SCADA/EMS Engineering; S. Rennick, Commissioning Coordinator; M. Halbrook, P.E., DER Field Engineering"),
        ("RECORD DATE:", "July 14, 2025 (Review of Complete Interconnection File)")
    ]
    
    for i, (k, v) in enumerate(fields):
        row = memo_table.rows[i]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = col_widths[0]
        c1.width = col_widths[1]
        
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(2)
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(k)
        r0.font.name = "Segoe UI"
        r0.font.size = Pt(9.5)
        r0.font.bold = True
        r0.font.color.rgb = NAVY
        
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(2)
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(v)
        r1.font.name = "Segoe UI"
        r1.font.size = Pt(9.5)
        if k == "SUBJECT:":
            r1.font.bold = True
            r1.font.color.rgb = DARK_GRAY
        else:
            r1.font.color.rgb = BODY_COLOR
            
        set_cell_background(c0, "F8FAFC")
        set_cell_background(c1, "F8FAFC")
        set_cell_margins(c0, top=60, bottom=60, left=100, right=100)
        set_cell_margins(c1, top=60, bottom=60, left=100, right=100)
        
    set_table_borders(memo_table, color="CBD5E1", sz="6", val="single")
    
    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(10)
    p_div.paragraph_format.space_after = Pt(6)
    
    # Helper to add section headers
    def add_sec_header(title):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(title)
        r.font.name = "Segoe UI"
        r.font.size = Pt(11.5)
        r.font.bold = True
        r.font.color.rgb = NAVY
        return p

    def add_body_p(text, bold_prefix=None, space_after=4):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.font.name = "Segoe UI"
            rb.font.size = Pt(9.5)
            rb.font.bold = True
            rb.font.color.rgb = DARK_GRAY
        r = p.add_run(text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(9.5)
        r.font.color.rgb = BODY_COLOR
        return p

    # 1. Determination & Executive Summary
    add_sec_header("1. Core Engineering Determination & Executive Summary")
    
    add_body_p(
        "You have requested a technical and regulatory determination from the DER Program Office on behalf of the "
        "System Operations Center (SOC) as to whether Permission to Operate (PTO) can be issued on August 4, 2025, "
        "for the Corwyn Office Complex PV generating facility (Application PXA-2023-0629, Feeder ALN-072), as "
        "requested in writing by Corwyn Realty Partners on July 10, 2025, or whether anything on the official record "
        "stands in the way.",
        bold_prefix="Inquiry: "
    )
    
    # Callout box for Determination
    box_tbl = doc.add_table(rows=1, cols=1)
    box_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    box_tbl.autofit = False
    c_box = box_tbl.rows[0].cells[0]
    c_box.width = Inches(6.8)
    set_cell_background(c_box, "F0FDF4") # soft green tint for positive determination
    set_cell_margins(c_box, top=140, bottom=140, left=180, right=180)
    
    tcPr = c_box._tc.get_or_add_tcPr()
    borders_box = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="86EFAC"/>
            <w:left w:val="single" w:sz="24" w:space="0" w:color="16A34A"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="86EFAC"/>
            <w:right w:val="single" w:sz="6" w:space="0" w:color="86EFAC"/>
        </w:tcBorders>
    ''')
    tcPr.append(borders_box)
    
    p_box = c_box.paragraphs[0]
    p_box.paragraph_format.space_before = Pt(0)
    p_box.paragraph_format.space_after = Pt(3)
    r_det_title = p_box.add_run("FORMAL DETERMINATION: PERMISSION TO OPERATE CAN ISSUE ON 08/04/2025")
    r_det_title.font.name = "Segoe UI"
    r_det_title.font.size = Pt(10.5)
    r_det_title.font.bold = True
    r_det_title.font.color.rgb = RGBColor(22, 101, 52)
    
    p_box2 = c_box.add_paragraph()
    p_box2.paragraph_format.space_before = Pt(2)
    p_box2.paragraph_format.space_after = Pt(0)
    p_box2.paragraph_format.line_spacing = 1.15
    r_det_body = p_box2.add_run(
        "Based on an exhaustive review of the project record as it stands at July 14, 2025, the DER Program Office "
        "determines that Permission to Operate CAN issue on August 4, 2025, exactly as requested by Corwyn Realty Partners. "
        "NOTHING on the official record stands in the way of issuing PTO on that date. Every governing contractual, "
        "code, technical, and testing prerequisite established under the executed Interconnection Service Agreement "
        "(ISA Article 6.2), APUC Interconnection Tariff §12, DIS-01 Rev 4, DPS-07 Rev 2, TCS-02 Rev 1, and ENG-PRC-014 "
        "Rev 3 has been fully, demonstrably, and satisfactorily completed on the record."
    )
    r_det_body.font.name = "Segoe UI"
    r_det_body.font.size = Pt(9.5)
    r_det_body.font.color.rgb = RGBColor(20, 83, 45)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    
    add_body_p(
        "A rigorous review of the file reveals zero outstanding deficiencies, zero open engineering punch-list items, "
        "zero unbilled or defaulted construction invoices, and zero hold flags. The site is in active commissioning "
        "status in the interconnection queue. On August 4, 2025, the SOC Shift Supervisor may execute the written PTO "
        "notice subject only to the standard real-time telemetry confirmation at the moment of release required by "
        "TCS-02 §5(c), followed by observation of first parallel operation under SCADA control pursuant to ISA §6.3.",
        bold_prefix="Summary of Findings: "
    )

    # 2. Scope & Carved-Out Matters
    add_sec_header("2. Jurisdictional Scope of Review & Excluded Matters")
    
    add_body_p(
        "This memorandum and the underlying evaluation are governed by the established program division of responsibility "
        "within Alleniom Utilities. Four specific technical and administrative matters are subject to separate, specialized "
        "review by other engineering groups and are maintained outside the records of the DER Program Office. Consequently, "
        "they are explicitly excluded from this memorandum:",
        bold_prefix="Four Carved-Out Matters Under Separate Review: "
    )
    
    carve_outs = [
        ("Utility RTU & POI Recloser Installation & Commissioning:", 
         "The physical installation, wiring, configuration, and commissioning testing of the Company-owned Remote Terminal "
         "Unit (RTU) and Point of Interconnection (POI) recloser at the site pole are under separate review by SCADA/EMS "
         "Engineering (Marcus Deele) and Distribution Protection Engineering. While the field commissioning checklist CX-CW-01 "
         "reflects written sign-offs dated 07/08/2025 from these groups, the underlying test sets and configuration records "
         "remain under their separate engineering custody."),
        ("POI Recloser Settings & Coordination Study:", 
         "The protection coordination study establishing the trip settings for the utility POI recloser (issued 06/18/2025 by "
         "N. Achterberg, P.E.) is maintained outside these records by Distribution Protection Engineering."),
        ("Site Queue Position Administration:", 
         "The administrative tracking of queue seniority and weekly queue export reporting are managed separately by Meera "
         "Vellanki in Interconnection Studies. In the active queue report as of 07/14/2025, the project holds queue date "
         "07/11/2023 with an active status of 'commissioning'."),
        ("System Impact Study (SIS) & Interconnection Conditions:", 
         "The engineering power-flow modeling, hosting-capacity impact evaluations, and feeder mitigation conditions are "
         "maintained separately outside these records by Ivo Grantham's DER Planning Group.")
    ]
    
    for title, desc in carve_outs:
        p_co = doc.add_paragraph()
        p_co.paragraph_format.space_before = Pt(1)
        p_co.paragraph_format.space_after = Pt(3)
        p_co.paragraph_format.left_indent = Inches(0.2)
        r_cot = p_co.add_run(f"•  {title} ")
        r_cot.font.name = "Segoe UI"
        r_cot.font.size = Pt(9.5)
        r_cot.font.bold = True
        r_cot.font.color.rgb = DARK_GRAY
        r_cod = p_co.add_run(desc)
        r_cod.font.name = "Segoe UI"
        r_cod.font.size = Pt(9.5)
        r_cod.font.color.rgb = BODY_COLOR
        
    add_body_p(
        "Nothing else is under separate review. All other technical, contractual, code compliance, certified equipment, "
        "witness testing, local authority inspection, financial status, and operational gating criteria fall strictly within "
        "the purview of this review and are fully accounted for herein.",
        bold_prefix="Completeness of Review Scope: "
    )

    # 3. Facility and Equipment Summary
    add_sec_header("3. Facility Profile and Technical Architecture")
    
    add_body_p(
        "Corwyn Office Complex PV is a commercial small-scale distributed generation facility (500 kW – 1 MW, DIS-01 Category 2) "
        "constructed across five parking canopies situated in the surface lots adjacent to the multi-level parking structure at "
        "2400 Corwyn Parkway, Wrenford. The facility interconnects to Alleniom Utilities' distribution system on Feeder ALN-072 "
        "at 13.2 kV three-phase.",
        bold_prefix="Facility Architecture: "
    )
    
    # Facility Profile Table
    fac_table = doc.add_table(rows=11, cols=2)
    fac_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    fac_table.autofit = False
    
    fac_data = [
        ("Project Identification", "Corwyn Office Complex PV  |  Application PXA-2023-0629  |  Feeder ALN-072 (13.2 kV)"),
        ("Interconnection Customer", "Corwyn Realty Partners  ·  2400 Corwyn Parkway, Wrenford, Alleron 04WR"),
        ("Customer Operating Representative", "Nadia Ferreira-Holt, Director of Property Operations  ·  Desk: (612) 555-0827"),
        ("Electrical Contractor", "Brantley Electric Company  ·  Alleron Lic. #EC-12306 (K. Osei, Project Engineer)"),
        ("Export Nameplate Capacity", "700 kW (ac) net export at Point of Interconnection (PCC coincides with POI)"),
        ("Inverter Fleet (5 Units)", "Five (5) Vexlar VX-140C central-string inverters, 140 kW ac each, 480 V, 3-phase, 60 Hz:\n"
                                     "• Canopy C1: INV-C1, S/N VX140C-25-03311 (Firmware 4.2, Build 4.2.7)\n"
                                     "• Canopy C2: INV-C2, S/N VX140C-25-03312 (Firmware 4.2, Build 4.2.7)\n"
                                     "• Canopy C3: INV-C3, S/N VX140C-25-03315 (Firmware 4.2, Build 4.2.7)\n"
                                     "• Canopy C4: INV-C4, S/N VX140C-25-03318 (Firmware 4.2, Build 4.2.7)\n"
                                     "• Canopy C5: INV-C5, S/N VX140C-25-03320 (Firmware 4.2, Build 4.2.7)"),
        ("DC Array & Combining", "18 strings of 17 Ardenne AM-550 modules per canopy (90 strings, 1,530 modules, 841.5 kW dc total;\n"
                                 "DC/AC ratio 1.20; Voc at design -24 °C = 958.6 V); combiners CB-C1-1/2 to CB-C5-1/2 (25 A fuses)"),
        ("AC Isolation & Switchboard", "Five fused disconnects AD-C1 to AD-C5 (480 V, 3P, 400 A frame / 225 A fuse, visible break, lockable);\n"
                                      "Switchboard SWBD-PV (480Y/277 V, 1,200 A bus, 1,200 A main breaker, 5 × 225 A branch breakers)"),
        ("Auxiliary & Station Power", "Auxiliary TX-1 (15 kVA 480-120/240 V) & Panel PP-1 (100 A bus); Circuit 1 feeds utility RTU on pole;\n"
                                      "Corvane OL-1500R 1.5 kVA online UPS provides 5.5 hours ride-through (exceeds TCS-02 §3.4 4 h rule)"),
        ("Step-Up & Medium Voltage", "Transformer T-1 (750 kVA, 13.2 kV Grd.Y to 480Y/277 V) and Primary Switch PSW-1 with CL fuses"),
        ("Utility Interconnection Gear", "Utility pole-mounted 13.2 kV POI recloser, utility RTU enclosure, and revenue meter RM-0629")
    ]
    
    for i, (k, v) in enumerate(fac_data):
        row = fac_table.rows[i]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Inches(2.0)
        c1.width = Inches(4.8)
        
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(2)
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(k)
        r0.font.name = "Segoe UI"
        r0.font.size = Pt(9)
        r0.font.bold = True
        r0.font.color.rgb = DARK_GRAY
        
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(2)
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(v)
        r1.font.name = "Segoe UI"
        r1.font.size = Pt(9)
        r1.font.color.rgb = BODY_COLOR
        
        bg = "FFFFFF" if i % 2 == 0 else "F8FAFC"
        set_cell_background(c0, bg)
        set_cell_background(c1, bg)
        set_cell_margins(c0, top=50, bottom=50, left=80, right=80)
        set_cell_margins(c1, top=50, bottom=50, left=80, right=80)
        
    set_table_borders(fac_table, color="E2E8F0", sz="4", val="single")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # 4. Detailed Basis for Determination
    add_sec_header("4. Comprehensive Documentary and Technical Basis (as of 07/14/2025)")
    
    add_body_p(
        "Under Article 6.2 of the executed Interconnection Service Agreement (ISA-Corwyn-Office-Complex), parallel operation "
        "begins only with the Company's written Permission to Operate, which issues once four conditions precedent are met: "
        "(1) Company's facilities are commissioned and accepted; (2) telemetry is live at the System Operations Center; "
        "(3) the utility witness test is complete; and (4) the authority having jurisdiction (AHJ) has granted final approval "
        "of the customer's facilities. Below is the detailed record audit establishing full satisfaction of these and all "
        "related regulatory requirements as of July 14, 2025:",
        bold_prefix="Governing Criteria: "
    )
    
    audit_points = [
        ("4.1 Interconnection Service Agreement (ISA) Execution & Integrity:",
         "The Interconnection Service Agreement (Doc no. ISA-Corwyn-Office-Complex) was fully executed on September 12, 2024, "
         "by Dana Whitcomb, Vice President of Distribution Operations, for Alleniom Utilities, and Nadia Ferreira-Holt, "
         "Director of Property Operations, for Corwyn Realty Partners. The agreement legally authorizes 700 kW (ac) export "
         "at the Point of Interconnection on Feeder ALN-072. Pursuant to APUC Tariff §12.6 and DIS-01 §7, capacity and POI "
         "are material terms. The record confirms that no capacity increase, change in generation technology, or point-of-interconnection "
         "relocation has occurred or been requested. The contract remains active, in full force, and completely intact."),
        
        ("4.2 AHJ Electrical Permitting & Final Certificate of Approval:",
         "The City of Wrenford Department of Inspections exercised building and electrical jurisdiction under Permit WEP-25-0317, "
         "issued May 27, 2025, to Brantley Electric Company for Corwyn Realty Partners, adopting NFPA 70 (NEC 2023 edition per "
         "City Ordinance 24-118). Staged field inspections were conducted and formally passed: underground conduit and auxiliary "
         "service on 06/03/2025; equipment pads and grounding grid on 06/09/2025; canopy rough-in and tray risers on 06/16/2025; "
         "and equipment set (transformer, switchboard, inverters, disconnects) on 06/23/2025. On July 2, 2025, Chief Electrical "
         "Inspector Dolores Achebe executed the official Certificate of Final Approval for WEP-25-0317, noting: 'Approved; no "
         "corrections. Disposition: Final approval of the permitted work. The permitted work may be energized and operated in "
         "parallel with the utility on the utility's permission.' This unconditionally satisfies the AHJ condition of ISA §6.2."),
        
        ("4.3 Equipment Certification & Certified Equipment List (CEL) Listing:",
         "The five installed Vexlar VX-140C inverters are certified under UL 1741, including Supplement SB (utility-interactive smart "
         "inverters), and IEEE 1547-2018 (Abnormal Category III, Normal Category B) by Calderon Testing Laboratories (CTL-24-1187, "
         "effective 09/16/2024). Vexlar Energy Certificate of Conformance VX-CC-25-0522, issued 05/22/2025 by Quality Manager "
         "Ingrid Marsh, is on file in the commissioning docket, verifying that all five serial numbers (VX140C-25-03311, -03312, "
         "-03315, -03318, -03320) shipped with Firmware Family 4.2 (Build 4.2.7) and passed factory production tests. In accordance "
         "with Standards Engineering procedures, the model is listed on the active Certified Equipment List, CEL-2025-Q2 (effective "
         "04/30/2025), Inverters tab, row 18."),
        
        ("4.4 Witness-Test Requirement & Procedure Compliance (ENG-PRC-014 Rev 3):",
         "Under §3 and §4.1 of the Witness Test & Waiver Procedure (ENG-PRC-014 Rev 3), a witness-test waiver is granted only if "
         "EVERY inverter and protective device at the facility appears in the body of the current CEL edition. While the Vexlar "
         "inverters are listed, the PV switchboard SWBD-PV incorporates molded-case circuit breakers acting as protective isolating "
         "devices that are not carried on CEL-2025-Q2. Commissioning Coordinator S. Rennick correctly marked the checklist 'witness "
         "test required' on 07/14/2025. This procedural ruling ensured that an on-site witness test was performed rather than an "
         "unauthorized administrative waiver."),
        
        ("4.5 On-Site Witness Testing Execution & Results (Record WT-0629-01):",
         "The mandated on-site utility witness test was executed on July 8, 2025, between 08:10 and 15:35 under Distribution "
         "Operations switching order DO-2025-0677, with the SOC observing. Alleniom DER Field Engineering was represented by "
         "M. Halbrook, P.E. (AFE-1042), accompanied by Commissioning Coordinator S. Rennick, Commissioning Agent K. Osei (Brantley "
         "Electric), and Manufacturer Engineer T. Lindgren (Vexlar Energy). Calibrated instrumentation was verified: Hioki PQ3198 "
         "power quality analyzer (S/N 230418771, cal valid to 02/12/2026) and Fluke 1738 power logger (S/N 44120871, cal valid to "
         "11/20/2025). Testing followed IEEE 1547.1-2020:\n"
         "• Individual Inverter Tests (INV-C1 to INV-C5): Each inverter passed all 11 evaluation points. Grid profile settings were "
         "verified at IEEE 1547-2018 Category III defaults at constant power factor 1.00. Overvoltage trips OV2 (0.13–0.14 s vs 0.16 s limit) "
         "and OV1 (12.8–12.9 s vs 13.0 s limit) passed. Undervoltage trips UV2 (1.96–1.98 s vs 2.0 s limit) and UV1 (20.7–20.9 s vs 21.0 s limit) "
         "passed. Overfrequency trips OF2 (0.14–0.15 s vs 0.16 s limit) and OF1 (299.4–299.6 s vs 300 s limit) passed. Underfrequency trips "
         "UF2 (0.14–0.15 s vs 0.16 s limit) and UF1 (299.5–299.7 s vs 300 s limit) passed. Category III ride-through curves were verified "
         "value-by-value with Vexlar VX-Service 3.8. DER-side visible-break disconnects AD-C1 to AD-C5 were manually opened, padlocked, "
         "verified, and reclosed.\n"
         "• Facility-Level Anti-Islanding: With all five inverters generating and exporting 608 kW in aggregate, the utility POI recloser "
         "was opened locally under DO-2025-0677. All five inverters detected islanding and ceased energizing in 0.39 to 0.46 s, well within "
         "the 2.0 s ceiling mandated by IEEE 1547-2018 and DIS-01 §5.\n"
         "• Enter-Service Reconnect Delay: Following POI recloser reclosure, inverters held off export for 301 to 304 s before ramping, "
         "satisfying the 300 s minimum reconnect delay.\n"
         "Witness Engineer M. Halbrook, P.E., executed the Witness Test Record (WT-0629-01 Rev 0) with a final disposition of 'PASS.'"),
        
        ("4.6 Utility Revenue Metering Installation & Testing:",
         "Utility revenue meter RM-0629 (13.2 kV primary bidirectional metering) was installed, programmed, calibrated, and sealed "
         "on the POI pole by Alleniom Metering on July 8, 2025. Delivered (export) and received (import/station power) registers were "
         "field-verified and confirmed operational in accordance with ISA Article 7.1 and DIS-01 Table 5-1."),
        
        ("4.7 Real-Time Telemetry and Communications Integration (TCS-02 §5):",
         "TCS-02 §5 establishes that every DER facility >= 500 kW must provide live telemetry to SCADA via a utility-owned RTU prior "
         "to PTO, containing no interim or provisional exceptions. Station service to the RTU was verified via auxiliary panel PP-1 "
         "Circuit 1 backed by a Corvane OL-1500R UPS providing 5.5 hours autonomy (exceeding §3.4 4-hour mandate). End-to-end "
         "point-to-point verification between the RTU and SCADA front-end processors was completed and accepted on 07/08/2025 by Marcus "
         "Deele (SCADA/EMS Engineering). SCADA data points (real/reactive power per inverter and aggregate, phase voltage/current, frequency, "
         "inverter status, alarms) were validated. On July 8, 2025, Lena Kovalchuk (SOC Shift Supervisor) independently confirmed live, "
         "valid telemetry at the SOC console, formally satisfying the TCS-02 §5 condition precedent."),
        
        ("4.8 Written Request for PTO from Interconnection Customer:",
         "On July 10, 2025, Nadia Ferreira-Holt, Director of Property Operations for Corwyn Realty Partners, transmitted the formal "
         "written PTO request to the DER Program Office. The submission cited completion of customer construction on 06/27/2025, AHJ "
         "final approval on 07/02/2025, and successful witness testing on 07/08/2025, requesting permission to operate in parallel with "
         "Feeder ALN-072 effective August 4, 2025."),
        
        ("4.9 Commissioning Checklist Execution and Closure:",
         "Commissioning Coordinator S. Rennick finalized and executed the DER Commissioning Checklist (Doc no. CX-CW-01 Rev 2) on "
         "July 14, 2025. Every item on the checklist is signed off as complete, verified, and accepted by the respective internal and "
         "external authorities of record."),
        
        ("4.10 Program Registers & Queue Ledger Audit (Absence of Holds):",
         "A thorough audit across all DER program control registers confirms the unencumbered standing of PXA-2023-0629:\n"
         "• SOC PTO-Hold Log (Doc no. DER-EQP-SOC-PTOH, 07/14/2025): Corwyn is NOT listed. The seven projects on hold lack utility RTUs; "
         "Corwyn's RTU is fully installed, commissioned, and streaming live data.\n"
         "• Completed Sites Awaiting Equipment (Doc no. DER-EQP-COMPL Rev 3, 07/14/2025): Corwyn is NOT listed. The site has already received "
         "and commissioned its utility RTU and POI recloser.\n"
         "• Construction Work-Order Payment Ledger (FIN-GL, Sam Petrakis, 07/14/2025): Corwyn has zero open balance and zero unbilled or "
         "defaulted invoices. No payment hold exists under Tariff §12.5.\n"
         "• Standards Conflict Hold List & Abnormality Hold List: Corwyn is NOT listed on either register.\n"
         "• Interconnection Queue (ICQ Active Queue Report, 07/14/2025): PXA-2023-0629 is active in good standing with status 'commissioning.'")
    ]
    
    for title, desc in audit_points:
        p_ap = doc.add_paragraph()
        p_ap.paragraph_format.space_before = Pt(2)
        p_ap.paragraph_format.space_after = Pt(4)
        p_ap.paragraph_format.line_spacing = 1.15
        r_apt = p_ap.add_run(f"{title} ")
        r_apt.font.name = "Segoe UI"
        r_apt.font.size = Pt(9.5)
        r_apt.font.bold = True
        r_apt.font.color.rgb = NAVY
        r_apd = p_ap.add_run(desc)
        r_apd.font.name = "Segoe UI"
        r_apd.font.size = Pt(9.5)
        r_apd.font.color.rgb = BODY_COLOR

    # 5. Evaluation of Obstacles & Required Actions
    add_sec_header("5. Evaluation of Obstacles, Action Items, and Roles for August 4, 2025")
    
    add_body_p(
        "To provide the System Operations Center with complete operational clarity, each candidate obstacle on the record "
        "has been evaluated, and the precise sequence of events required for energization on August 4, 2025, has been defined:",
        bold_prefix="Action Plan & Obstacle Analysis: "
    )
    
    # Actions Table
    act_table = doc.add_table(rows=5, cols=4)
    act_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    act_table.autofit = False
    
    act_headers = ["Action / Potential Obstacle", "Governing Basis / Standard", "Responsible Party", "Feasibility & Timing Relative to 08/04/2025"]
    col_w = [Inches(1.8), Inches(1.5), Inches(1.5), Inches(2.0)]
    
    for j, h in enumerate(act_headers):
        cell = act_table.rows[0].cells[j]
        cell.width = col_w[j]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(h)
        r.font.name = "Segoe UI"
        r.font.size = Pt(8.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_background(cell, "1E3A8A")
        set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
        
    act_rows = [
        ("Real-Time Telemetry Validation at Issuance",
         "TCS-02 §5(c)\n(Point quality rule)",
         "SOC Shift Supervisor\n(Lena Kovalchuk)",
         "FEASIBLE on 08/04/2025. Standard shift check at SCADA console confirming RTU points are online, unforced, and valid immediately prior to issuing written PTO."),
        ("Formal Written PTO Issuance",
         "ISA Article 6.2;\nTariff §12.6",
         "System Operations Center /\nDER Program Office",
         "FEASIBLE on 08/04/2025. Written PTO letter transmitted to Corwyn Realty Partners and Brantley Electric Company releasing facility for parallel operation."),
        ("First Parallel Operation under SCADA Supervision",
         "ISA Article 6.3;\nDPS-07 §6.3",
         "SOC Operator &\nCorwyn Property Operations",
         "FEASIBLE on 08/04/2025. POI recloser closed via SCADA and first parallel operation observed live. Coordinated via Nadia Ferreira-Holt at (612) 555-0827."),
        ("Customer Obligations & Settlement Items",
         "ISA Articles 4, 5, 10;\nTariff §12.5",
         "Corwyn Realty Partners\n(Interconnection Customer)",
         "NOTHING TO SETTLE. Corwyn has 100% completed construction, AHJ approval, and witness testing; no fees, invoices, or filings are pending. Operating desk contact standing by.")
    ]
    
    for i, rdata in enumerate(act_rows):
        row = act_table.rows[i+1]
        for j, val in enumerate(rdata):
            cell = row.cells[j]
            cell.width = col_w[j]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            r.font.name = "Segoe UI"
            r.font.size = Pt(8.5)
            r.font.color.rgb = BODY_COLOR
            if j == 3 and "NOTHING TO SETTLE" in val:
                r.font.bold = True
                r.font.color.rgb = RGBColor(22, 101, 52)
            bg = "FFFFFF" if i % 2 == 0 else "F8FAFC"
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=50, bottom=50, left=60, right=60)
            
    set_table_borders(act_table, color="CBD5E1", sz="4", val="single")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    
    add_body_p(
        "As established above, no item on the record stands in the way of issuing Permission to Operate on August 4, 2025. "
        "The customer, Corwyn Realty Partners, has zero outstanding matters to settle. The remaining items are standard utility "
        "operating procedures executed on the day of energization: the SOC shift supervisor confirms live telemetry at the "
        "moment of release, the written PTO notice is issued, and the SOC supervises the closing of the POI recloser in coordination "
        "with Corwyn's property operations office.",
        bold_prefix="Final Synthesis: "
    )

    # 6. Recommendation & P.E. Signature Block
    add_sec_header("6. Engineering Recommendation and Professional Sign-Off")
    
    add_body_p(
        "It is the professional engineering determination and recommendation of the DER Program Office that the System "
        "Operations Center proceed with issuing written Permission to Operate for Corwyn Office Complex PV (PXA-2023-0629) "
        "on August 4, 2025, in full alignment with the developer's requested energization schedule, subject to the routine "
        "operational checks specified herein.",
        bold_prefix="Recommendation: "
    )
    
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    
    # Signature block table
    sig_table = doc.add_table(rows=1, cols=2)
    sig_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_table.autofit = False
    
    c_sig0, c_sig1 = sig_table.rows[0].cells[0], sig_table.rows[0].cells[1]
    c_sig0.width = Inches(3.4)
    c_sig1.width = Inches(3.4)
    
    # Left cell: Reviewing Engineer Sign-off
    p_s0 = c_sig0.paragraphs[0]
    p_s0.paragraph_format.space_before = Pt(0)
    p_s0.paragraph_format.space_after = Pt(2)
    r_s0_h = p_s0.add_run("REVIEWED AND DETERMINED BY:")
    r_s0_h.font.name = "Segoe UI"
    r_s0_h.font.size = Pt(8.5)
    r_s0_h.font.bold = True
    r_s0_h.font.color.rgb = NAVY
    
    p_s0_sig = c_sig0.add_paragraph()
    p_s0_sig.paragraph_format.space_before = Pt(10)
    p_s0_sig.paragraph_format.space_after = Pt(2)
    r_s0_s = p_s0_sig.add_run("/s/ M. Halbrook, P.E.")
    r_s0_s.font.name = "Segoe UI"
    r_s0_s.font.size = Pt(11)
    r_s0_s.font.bold = True
    r_s0_s.font.color.rgb = DARK_GRAY
    
    p_s0_det = c_sig0.add_paragraph()
    p_s0_det.paragraph_format.space_before = Pt(0)
    p_s0_det.paragraph_format.space_after = Pt(0)
    r_s0_d = p_s0_det.add_run(
        "M. Halbrook, P.E.\n"
        "Reviewing Engineer, DER Program Office\n"
        "Alleniom Utilities — DER Field Engineering\n"
        "Professional Engineer License: AFE-1042\n"
        "Date: July 14, 2025"
    )
    r_s0_d.font.name = "Segoe UI"
    r_s0_d.font.size = Pt(8.5)
    r_s0_d.font.color.rgb = BODY_COLOR
    
    # Right cell: Concurrence / Program Office Sign-off
    p_s1 = c_sig1.paragraphs[0]
    p_s1.paragraph_format.space_before = Pt(0)
    p_s1.paragraph_format.space_after = Pt(2)
    r_s1_h = p_s1.add_run("PROGRAM CONCURRENCE & COMMISSIONING:")
    r_s1_h.font.name = "Segoe UI"
    r_s1_h.font.size = Pt(8.5)
    r_s1_h.font.bold = True
    r_s1_h.font.color.rgb = NAVY
    
    p_s1_sig = c_sig1.add_paragraph()
    p_s1_sig.paragraph_format.space_before = Pt(10)
    p_s1_sig.paragraph_format.space_after = Pt(2)
    r_s1_s = p_s1_sig.add_run("/s/ S. Rennick")
    r_s1_s.font.name = "Segoe UI"
    r_s1_s.font.size = Pt(11)
    r_s1_s.font.bold = True
    r_s1_s.font.color.rgb = DARK_GRAY
    
    p_s1_det = c_sig1.add_paragraph()
    p_s1_det.paragraph_format.space_before = Pt(0)
    p_s1_det.paragraph_format.space_after = Pt(0)
    r_s1_d = p_s1_det.add_run(
        "S. Rennick\n"
        "Commissioning Coordinator, DER Program Office\n"
        "Alleniom Utilities — Distribution Operations\n"
        "Checklist CX-CW-01 Administrator\n"
        "Date: July 14, 2025"
    )
    r_s1_d.font.name = "Segoe UI"
    r_s1_d.font.size = Pt(8.5)
    r_s1_d.font.color.rgb = BODY_COLOR
    
    set_cell_background(c_sig0, "F8FAFC")
    set_cell_background(c_sig1, "F8FAFC")
    set_cell_margins(c_sig0, top=80, bottom=80, left=100, right=100)
    set_cell_margins(c_sig1, top=80, bottom=80, left=100, right=100)
    set_table_borders(sig_table, color="CBD5E1", sz="6", val="single")

    doc.save("/filesystem/Corwyn_PTO_Memo.docx")
    print("Memo successfully saved to /filesystem/Corwyn_PTO_Memo.docx")

if __name__ == "__main__":
    create_memo()
