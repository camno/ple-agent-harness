import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

os.makedirs('output', exist_ok=True)

doc = docx.Document()

# Page Margins: 1 inch all around
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Colors
COLOR_PRIMARY = RGBColor(0, 43, 91)     # Deep Navy
COLOR_SECONDARY = RGBColor(70, 130, 180) # Steel Blue
COLOR_DARK = RGBColor(51, 51, 51)       # Charcoal / Off-black
COLOR_MUTED = RGBColor(102, 102, 102)   # Muted Gray
COLOR_RED = RGBColor(180, 0, 0)         # Crimson / Warning

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_header():
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("SUNDIAL ENGINEERING & SURVEY")
    run.font.name = "Calibri"
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = COLOR_PRIMARY

    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(14)
    p2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run2 = p2.add_run("4720 South Rainbow Boulevard, Suite 210  ·  Las Vegas, NV 89103  ·  (702) 555-0142  ·  NV COA #C-3874")
    run2.font.name = "Calibri"
    run2.font.size = Pt(9.5)
    run2.font.color.rgb = COLOR_MUTED

    # Add divider line
    p_hr = doc.add_paragraph()
    p_hr.paragraph_format.space_after = Pt(14)
    p_hr_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="1" w:color="002B5B"/></w:pBdr>')
    p_hr._p.get_or_add_pPr().append(p_hr_border)

add_header()

# Memo Meta Table
table = doc.add_table(rows=6, cols=2)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.autofit = False

meta_data = [
    ("MEMORANDUM DATE:", "October 31, 2026"),
    ("TO:", "Callaway Land Partners, LLC\nAttn: Garrett Nokes, Vice President, Land Development\nCc: Lee Chastain (Callaway Land Partners), Adrienne Vogel, Esq. (Vogel & Marsh LLP)"),
    ("FROM:", "Jonathan R. Kessler, PE, Principal-in-Charge (NV PE #14203)\nMax Braddock, Project Manager\nSundial Engineering & Survey"),
    ("PROJECT:", "Desert Sage Ranch — Phase 3 (Job No. 2201-03)"),
    ("APPLICATIONS:", "Clark County Public Works: IP-26-100288 (Civil Plans) · FM-26-100290 (Final Map)\nComprehensive Planning: TM-22-500041 · APN: 177-27-201-001"),
    ("SUBJECT:", "CRITICAL EVALUATION OF PROPOSED 11/30 RESUBMITTAL: County Comment L-4 (Street Frontage Trees), Landscape Package Reconciliation, Tracker Audit, and Statutory Map Presentation Deadline (NRS 278.360)")
]

col_widths = [Inches(1.8), Inches(4.7)]
for row_idx, (label, val) in enumerate(meta_data):
    row = table.rows[row_idx]
    
    c0 = row.cells[0]
    c0.width = col_widths[0]
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(3)
    p0.paragraph_format.space_before = Pt(3)
    r0 = p0.add_run(label)
    r0.font.name = "Calibri"
    r0.font.size = Pt(10)
    r0.font.bold = True
    r0.font.color.rgb = COLOR_PRIMARY
    
    c1 = row.cells[1]
    c1.width = col_widths[1]
    p1 = c1.paragraphs[0]
    p1.paragraph_format.space_after = Pt(3)
    p1.paragraph_format.space_before = Pt(3)
    r1 = p1.add_run(val)
    r1.font.name = "Calibri"
    r1.font.size = Pt(10)
    r1.font.color.rgb = COLOR_DARK
    if "CRITICAL" in label or "SUBJECT" in label:
        r1.font.bold = True

    set_cell_background(c0, "F2F5F8")
    set_cell_background(c1, "FAFAFA")
    set_cell_margins(c0, top=60, bottom=60, left=100, right=100)
    set_cell_margins(c1, top=60, bottom=60, left=100, right=100)

doc.add_paragraph().paragraph_format.space_after = Pt(8)

def add_heading_1(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = COLOR_PRIMARY
    # Underline border
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="4682B4"/></w:pBdr>')
    h._p.get_or_add_pPr().append(pBdr)

def add_heading_2(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(10)
    h.paragraph_format.space_after = Pt(3)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = COLOR_SECONDARY

def add_p(text, bold_prefix="", italic=False, alert=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Calibri"
        r_pre.font.size = Pt(10)
        r_pre.font.bold = True
        r_pre.font.color.rgb = COLOR_RED if alert else COLOR_PRIMARY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.italic = italic
    r.font.color.rgb = COLOR_DARK
    return p

def add_bullet(text, bold_prefix="", alert=False):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Calibri"
        r_pre.font.size = Pt(10)
        r_pre.font.bold = True
        r_pre.font.color.rgb = COLOR_RED if alert else COLOR_PRIMARY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.color.rgb = COLOR_DARK
    return p

# SECTION 1
add_heading_1("1. EXECUTIVE SUMMARY & DEFINITIVE DETERMINATION")
add_p(
    "On October 22, 2026, Callaway Land Partners directed Sundial Engineering & Survey to treat Clark County Public Works review comments L-4 (street frontage tree canopy) and L-2 (functional turf demonstration) as simple 'clerical redlines' against current landscape sheets L-1 through L-4, adopt outside legal counsel's single-family turf exemption memo, update the irrigation demand calculations accordingly, and commit to returning the complete Phase 3 resubmittal package to Dale Yeoman, PE by November 30, 2026, in order to preserve a December 18, 2026 final map recordation date. "
    "Following an exhaustive cross-discipline engineering review of the improvement plans (Sheets C-1 through C-9), landscape drawings (L-1 through L-4), dry utility composite (DU-1/DU-2), companion water budget and irrigation demand models, the project resubmittal tracker, and the governing statutory framework under Nevada Revised Statutes (NRS) Chapter 278, Sundial must advise Callaway in the most direct terms possible:"
)
add_p(
    "Sundial Engineering & Survey CANNOT commit to the November 30, 2026 resubmittal date on the terms requested. Furthermore, treating Comment L-4 and the associated landscape issues as clerical redlines guarantees an immediate second-round plan check rejection, triggers a mandatory public hearing before the Enterprise Town Advisory Board (TAB) and Clark County Planning Commission, and places the entire 60-lot subdivision at imminent risk of complete statutory forfeiture under NRS 278.360.",
    bold_prefix="DEFINITIVE COMMITMENT DETERMINATION: ",
    alert=True
)
add_p(
    "This conclusion is grounded upon six critical findings across engineering, regulatory, and statutory domains that cannot be bypassed or treated as administrative formalities:"
)
add_bullet(
    "Review Comment L-4 requires adding 150 street trees (increasing the count from 58 to 208) along 4,160 linear feet of dedicated frontage. These trees cannot simply be drafted into CAD without creating acute physical and regulatory conflicts with sight visibility triangles (CCC 30.52.025 / Condition 6), recorded 20-foot dry utility easements (Book 175, Page 60 / Comment U-1/U-5 / Advisory A-1), Line A storm drain infrastructure (Sheet C-8), streetlights, driveways, and fire hydrants (Comment F-3). Accommodating this deficit physically requires an Alternative Standards Application under CCC 30.64.050 and a 30% Shade Coverage Exhibit under County Guidance CP-PW-GM-2025-04, which entails discretionary staff review.",
    bold_prefix="1. Physical & Civil Conflict Grid Along Frontages: "
)
add_bullet(
    "Adding 150 trees expands annual tree irrigation demand by 300,000 gallons/year (0.92 acre-feet/year), increasing total Phase 3 landscape water demand by 28% (from 3.28 to 4.20 ac-ft/yr). This demands complete recalculation of the irrigation hydraulic network, verification of dedicated meter sizing (LVVWD 1½\" meter at Parcel A), and an $88,000 increase in the Engineer's Estimate of Probable Cost ($5,357,000 to $5,445,000). Jonathan R. Kessler, PE must re-certify the estimate, and Callaway must adjust its performance bond with Aegis Surety Company prior to map recordation.",
    bold_prefix="2. Water Budget Expansion & Performance Bond Re-Baselining: "
)
add_bullet(
    "Outside counsel's position (memo dated 10/20/2026) that Phase 3 is exempt from the AB 356 nonfunctional turf ban because it is zoned R-2 single-family is legally untenable. SNWA Compliance Bulletin WRC-2024-07 explicitly states that HOA-owned common areas are fully subject to the prohibition regardless of zoning. Because Callaway value-engineered out all playground equipment in July 2026, the 18,400 sf of turf in Parcel A is 100% nonfunctional turf that must be converted by December 31, 2026. Resubmitting with counsel's note will prompt immediate rejection by Dale Yeoman and Comprehensive Planning.",
    bold_prefix="3. Fatal Flaw in Outside Counsel's Turf Exemption Strategy: "
)
add_bullet(
    "Under Condition 14 of TM-22-500041 and County Advisory Comment A-3, material changes to common-area landscape character trigger a mandatory public hearing Design Review before the Enterprise TAB and Planning Commission. The Phase 1/2 HOA (Sagebrook Community Management letter dated 10/17/2026) has already organized homeowners to protest Callaway's elimination of playground amenities at the November 18 TAB meeting. Filing deadlines for the 11/18 meeting closed on October 28; the next available TAB meeting is December 16, pushing final action into January 2027.",
    bold_prefix="4. Enterprise TAB Hearing Trap & Active Homeowner Protest: "
)
add_bullet(
    "Callaway has been operating under severe misinformation provided by title officer Neil Petrosyan, who claimed Callaway has until March 2028 to record Phase 3. Under NRS 278.360, successive final maps in a series must be presented within two (2) years of the recordation date of the immediately preceding map. Desert Sage Ranch Phases 1 & 2 recorded on December 23, 2024 (Book 175, Page 60). Therefore, the absolute statutory presentation deadline for Phase 3 is DECEMBER 23, 2026. Failure to present a compliant map terminates all proceedings relating to the subdivision.",
    bold_prefix="5. Absolute Statutory Map Presentation Deadline — December 23, 2026: ",
    alert=True
)
add_bullet(
    "A standard County second-round review requires 20 business days. Transmitting on November 30 pushes County clearance to December 29, 2026—six days after the tentative map has expired by law. Concurrently, Clark County Water Reclamation District (CCWRD) Sewer Capacity Confirmation CCWRD-SCC-2025-1187 expired on September 30, 2026, NDEP stormwater permit coverage remains unverified following the March 2025 Phase 1-2 Notice of Termination, and CCFD secondary access remains open on the tracker.",
    bold_prefix="6. Expired Agency Clearances & The Calendar Trap: "
)

# SECTION 2
add_heading_1("2. TECHNICAL AUDIT: COMMENT L-4 VS. CURRENT LANDSCAPE SHEETS")
add_p(
    "In the first-round review letter dated October 9, 2026, Dale Yeoman, PE (Development Review Division) issued binding Comment L-4: "
    "'Street frontage planting shall meet the Title 30 ch. 30.64 standard of one (1) tree per twenty (20) linear feet of street frontage. Based on 4,160 linear feet of frontage, 208 trees are required; 58 trees are shown. Provide revised planting plan and a revised annual irrigation demand with the resubmittal.'"
)
add_heading_2("Frontage Reconciliation and Mathematical Deficit")
add_p(
    "A rigorous audit of Sheet L-2 (Streetscape Plan and Sections), Sheet L-1 (Plant Schedule), and Ocotillo Landscape Studio's Common Area Turf and Planting Tabulation confirms the exact breakdown of the 4,160 linear feet of dedicated frontage:"
)

# Table for Frontage
t_frontage = doc.add_table(rows=5, cols=5)
t_frontage.alignment = WD_TABLE_ALIGNMENT.CENTER
t_frontage.autofit = False

headers = ["Street Frontage Segment", "Frontage Length (LF)", "Code Standard (1:20 LF)", "Current Trees Shown", "Net Deficit"]
row_h = t_frontage.rows[0]
for idx, h_text in enumerate(headers):
    c = row_h.cells[idx]
    set_cell_background(c, "002B5B")
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(h_text)
    r.font.name = "Calibri"
    r.font.size = Pt(9)
    r.font.bold = True
    r.font.color.rgb = RGBColor(255, 255, 255)

f_data = [
    ("Windmill Lane (North Frontage, Phase 3 Extension)", "2,560 LF", "128 trees", "34 trees", "−94 trees"),
    ("Phase 3 Interior Collector (Both Sides)", "1,180 LF", "59 trees", "16 trees", "−43 trees"),
    ("Rainbow Boulevard (Entry Frontage, East Side)", "420 LF", "21 trees", "8 trees", "−13 trees"),
    ("TOTAL PHASE 3 DEDICATED FRONTAGE", "4,160 LF", "208 trees", "58 trees", "−150 trees")
]

for row_idx, data_tuple in enumerate(f_data):
    row = t_frontage.rows[row_idx + 1]
    is_total = (row_idx == len(f_data) - 1)
    for col_idx, text in enumerate(data_tuple):
        c = row.cells[col_idx]
        set_cell_background(c, "EAF0F6" if is_total else ("FAFAFA" if row_idx % 2 == 0 else "FFFFFF"))
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9)
        if is_total:
            r.font.bold = True
            r.font.color.rgb = COLOR_PRIMARY
        elif col_idx == 4:
            r.font.bold = True
            r.font.color.rgb = COLOR_RED

doc.add_paragraph().paragraph_format.space_after = Pt(4)

add_p(
    "Internal Drafting Contradiction: Sheet L-1 General Landscape Note 7 explicitly recites that street tree spacing shall meet the Clark County canopy standard of one tree per twenty linear feet, and Sheet L-2 typical cross-sections (Sections A, B, and C) graphically call out trees at 20' on center. "
    "However, the Streetscape Frontage Summary table on Sheet L-2 and the actual graphic linework depicted only 58 trees—resulting in an actual spacing of approximately 72 feet on center. "
    "Dale Yeoman correctly caught this 150-tree discrepancy. Correcting it requires a complete graphic replatting of all streetscape sheets, not a simple notation change."
)

add_heading_2("Physical, Civil, and Utility Conflicts Precluding Simple Tree Addition")
add_p(
    "Placing 150 additional 24-inch box canopy trees into the streetscape cannot be done in isolation from the civil and utility sheets. A direct overlay against Sheets C-2, C-3, C-8, and DU-1 identifies severe site conflicts:"
)
add_bullet(
    "Under Clark County Code Section 30.52.025 and Condition 6 of TM-22-500041, sight visibility triangles (minimum 30' × 30' or 15' × 15' depending on street classification) must be maintained at all intersections and driveway approaches. Canopy trees that branch within the 2.5-foot to 8.0-foot vertical sight zone are prohibited. Along the 4,160 LF frontage, multiple driveway curb cuts, the Rainbow Blvd / Collector intersection, and the Windmill Ln / Desert Sage Pkwy intersection eliminate substantial linear footage from planting eligibility.",
    bold_prefix="Sight Visibility Triangles (SVE): "
)
add_bullet(
    "Per Sheet DU-1, DU-2, and Schedule B Exception 4(b) of Title Report SBT-2026-04188, a 20-foot private dry utility easement runs along the north boundary in favor of NV Energy, Southwest Gas, CenturyLink, and Cox, within which Joint Trench Trunk JT-A is aligned. Furthermore, joint-trench distribution runs within the frontage landscape strips. Sheet L-1 General Note 12 forbids planting trees within dedicated utility easements without grantee permission, and Sheet L-2 forbids planting within 5 feet of joint trenches or 10 feet of pad-mounted transformers (TX-1 through TX-6) and telecom pedestals. Advisory Comment A-1 expressly reminds Callaway that modifying or vacating this easement requires the formal joinder of all utility purveyors.",
    bold_prefix="Recorded 20-Foot Dry Utility Easement & Joint Trench: "
)
add_bullet(
    "Sheet C-8 depicts storm drain Line A (36\" to 60\" RCP) and 14 major curb inlets (SD-INL-1 through SD-INL-14) along the street frontages. Deep tree root balls and required root barriers (Detail 6/L-1) cannot conflict with storm drain trenches, lateral crossings, or catch basin vault structures.",
    bold_prefix="Storm Drain Infrastructure (Line A): "
)
add_bullet(
    "Comment F-3 mandates fire hydrants every 500 feet, within 250 feet of lot corners. Hydrants, water meters, service laterals, and streetlights impose mandatory 5-foot horizontal clearance envelopes that further restrict tree placement.",
    bold_prefix="Wet Utilities & Fire Access: "
)

add_heading_2("The Alternative Standards Route (CCC 30.64.050) & 30% Shade Coverage")
add_p(
    "Because physical obstructions make continuous 20-foot on-center planting mathematically and physically impossible along certain reaches of Windmill Lane and the Interior Collector, Callaway cannot simply 'draw in' 208 trees without triggering plan check rejections for utility interference. "
    "Under Clark County Code Section 30.64.050 (Alternative Standards) and Clark County Guidance Memorandum CP-PW-GM-2025-04, the proper regulatory mechanism is to submit a formal Alternative Standards Application demonstrating that the proposed streetscape achieves the County's 30% shade coverage performance target at 15-year canopy maturity through strategic clustering or high-canopy species substitution (e.g., substituting Pistacia lentiscus or Prosopis thornless cultivars for Desert Willow). "
    "Preparing this application requires drafting a dedicated 30% Shade Coverage Exhibit showing 15-year canopy circles overlaid on streetscape geometry. This is an engineering and landscape analysis that requires Comprehensive Planning approval—it cannot be resolved as a clerical redline."
)

# SECTION 3
add_heading_1("3. CROSS-DISCIPLINE IMPACTS: WATER BUDGET, IRRIGATION, AND BONDING")
add_p(
    "Garrett Nokes' email states: 'Get the L-4 tree count fixed, get the irrigation number updated behind it, and get the package back to Yeoman before month end.' This instruction fails to recognize that irrigation demand and bonding are legally binding submittals that tie directly to County approval and security posting."
)

add_heading_2("Water Budget Recalculation & Hydraulic Capacity")
add_p(
    "Per companion worksheets DSR_Irrigation_Demand_Worksheet.xlsx and DSR_Ph3_Water_Budget.xlsx (prepared by Bea Cortland, PLA, dated 08/15/2026), landscape water application is computed using SNWA Water Budget methodology:"
)
add_bullet(
    "Turf (Spray, Dedicated Station): 5.5 feet/year applied depth.",
    bold_prefix="Rate Basis: "
)
add_bullet(
    "Desert Planting (Drip, Low-Volume Emitters): 1.0 foot/year applied depth.",
    bold_prefix="Rate Basis: "
)
add_bullet(
    "Canopy Trees (Point-Source Drip / Bubbler): 2,000 gallons per tree per year (0.006137 ac-ft/tree/yr).",
    bold_prefix="Rate Basis: "
)

# Table for Water Budget
t_water = doc.add_table(rows=5, cols=4)
t_water.alignment = WD_TABLE_ALIGNMENT.CENTER
t_water.autofit = False

w_headers = ["Hydrozone Category", "08/21 Submittal Baseline", "Revised (with 208 Street Trees)", "Net Variance"]
for idx, h_text in enumerate(w_headers):
    c = t_water.rows[0].cells[idx]
    set_cell_background(c, "002B5B")
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(h_text)
    r.font.name = "Calibri"
    r.font.size = Pt(9)
    r.font.bold = True
    r.font.color.rgb = RGBColor(255, 255, 255)

w_data = [
    ("HZ-1: Common-Area Park Turf (Parcel A, 18,400 SF)", "2.32 ac-ft/yr (101,200 cu ft)", "2.32 ac-ft/yr (101,200 cu ft)", "0.00 ac-ft/yr"),
    ("HZ-2: Drip Desert Planting (22,200 SF)", "0.51 ac-ft/yr (22,200 cu ft)", "0.51 ac-ft/yr (22,200 cu ft)", "0.00 ac-ft/yr"),
    ("HZ-3: Trees (Street, Entry, Park)", "0.45 ac-ft/yr (74 trees @ 2k gal)", "1.37 ac-ft/yr (224 trees @ 2k gal)", "+0.92 ac-ft/yr (+300,000 gal)"),
    ("TOTAL PHASE 3 ANNUAL DEMAND", "3.28 ac-ft/yr (1,069,000 gal)", "4.20 ac-ft/yr (1,369,000 gal)", "+0.92 ac-ft/yr (+28.0%)")
]

for row_idx, data_tuple in enumerate(w_data):
    row = t_water.rows[row_idx + 1]
    is_total = (row_idx == len(w_data) - 1)
    for col_idx, text in enumerate(data_tuple):
        c = row.cells[col_idx]
        set_cell_background(c, "EAF0F6" if is_total else ("FAFAFA" if row_idx % 2 == 0 else "FFFFFF"))
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9)
        if is_total:
            r.font.bold = True
            r.font.color.rgb = COLOR_PRIMARY
        elif col_idx == 3:
            r.font.bold = True
            r.font.color.rgb = COLOR_RED if "+0.92" in text else COLOR_DARK

doc.add_paragraph().paragraph_format.space_after = Pt(4)

add_p(
    "Infrastructure & Will-Serve Consequences: Adding 150 trees requires adding 150 to 300 point-source drip emitter assemblies (Detail 4/L-1), extending drip lateral piping across 4,160 LF, and potentially adding control valves. "
    "Ocotillo must verify that the 1½\" dedicated landscape meter serving Parcel A and the streetscapes has adequate continuous flow capacity without inducing excessive friction losses. "
    "Furthermore, the Las Vegas Valley Water District (LVVWD) Will-Serve Letter (LVVWD-WS-2026-3341, dated 07/22/2026) was issued based on the lower common-area irrigation demand. While the domestic commitment remains intact, a 28% demand increase must be verified with LVVWD Engineering Services."
)

add_heading_2("Landscape Architect Professional Sealing (Comment L-1)")
add_p(
    "Under County Comment L-1, Sheets L-1 through L-4 must be sealed and signed by the Landscape Architect of Record on the resubmittal. Bea Cortland, PLA (NV LA #742) cannot legally stamp a plan containing known utility conflicts or an unverified water budget. "
    "Bea must receive civil base files, complete the planting revisions, re-calculate the demand models, and affix her professional seal. Ocotillo indicated delivery by November 4, 2026; however, that turnaround assumed client resolution of the turf program, which remains unresolved."
)

add_heading_2("Engineer's Estimate and Performance Bond Re-Baselining")
add_p(
    "Under Clark County Development Review rules and Advisory Comment A-6, the itemized Engineer's Estimate of Probable Cost establishes the exact penal sum of the Performance Bond posted with the Subdivision Improvement Agreement (SIA) prior to final map recordation. "
    "Sundial's estimate (dated 10/10/2026, sealed by Jonathan R. Kessler, PE) is currently locked at $5,357,000.00. Updating the street tree count directly impacts Section 6 (Landscape and Irrigation) under the County Uniform Unit Cost Schedule:"
)
add_bullet(
    "Schedule Item 7.09 (24-Inch Box Trees): Sched rate $485.00/EA. Increasing street trees from 58 to 208 increases total 24\" box trees (including 6 entry accent trees) from 64 EA to 214 EA. Net increase: 150 EA × $485.00 = +$72,750.00.",
    bold_prefix="Item 7.09: "
)
add_bullet(
    "Schedule Item 7.42 (Point-Source Drip Emitter Assemblies): Sched rate $12.50/EA. Adding 150 trees requires at least 150 additional emitter assemblies: 150 EA × $12.50 = +$1,875.00 (or $3,750.00 if dual-emitter assemblies are utilized).",
    bold_prefix="Item 7.42: "
)
add_bullet(
    "Schedule Items 7.40 & 7.41 (Laterals and Tubing): Additional lateral runs and connections along 4,160 LF add approximately $3,500.00.",
    bold_prefix="Distribution: "
)
add_bullet(
    "Direct Construction Subtotal Impact: Construction Subtotal increases from $4,856,565.75 to approximately $4,935,000.00. Adding Section 9 lump-sum allowances ($350,000 mobilization/insurance + $150,000 contingency) yields an unrounded total of $5,435,000.00. Under Schedule Section 12.02, rounding up to the next $1,000 establishes a revised Performance Bond basis of $5,445,000.00 (an increase of $88,000.00 over the current $5,357,000.00 figure).",
    bold_prefix="Bond Penal Sum: ",
    alert=True
)
add_p(
    "This revision requires Jonathan R. Kessler, PE to formally re-seal the Engineer's Estimate. More critically, Callaway must notify Aegis Surety Company to adjust the bond rider penal sum from $5,357,000 to $5,445,000. If the bond rider submitted with the SIA does not match the final approved civil estimate to the dollar, Public Works will reject final map presentation."
)

# SECTION 4
add_heading_1("4. REGULATORY ANALYSIS: COMMENTS L-2/L-3, NONFUNCTIONAL TURF, AND THE TAB TRAP")
add_p(
    "Garrett Nokes' email states: 'Adrienne's memo answers the turf issue; use it and move on.' "
    "We must inform Callaway that submitting outside counsel's memo will cause an immediate rejection by Clark County and could trigger formal enforcement action under Nevada Assembly Bill 356."
)

add_heading_2("Refutation of Counsel's Single-Family Carve-Out Theory")
add_p(
    "Adrienne Vogel, Esq. (memo dated 10/20/2026) asserts that because Desert Sage Ranch Phase 3 is zoned R-2 single-family and platted for detached residences, the AB 356 nonfunctional turf prohibition does not apply to any portion of Phase 3, including the common-area park (Parcel A). "
    "This assertion directly contradicts the published regulatory standards governing the Southern Nevada Water Authority service area. "
    "SNWA Compliance Bulletin WRC-2024-07 (Nonfunctional Turf Prohibition Compliance Bulletin and Functional Turf Definitions, Section 1 and Section 2) explicitly defines the scope of AB 356:"
)
add_bullet(
    "'The nonfunctional turf prohibition applies to: HOA-owned or HOA-managed common-area parcels of any description, including but not limited to park parcels, tot lots, greenbelts, drainage tracts, entry features, monument islands, and landscape maintenance strips... A property is within the carve-out ONLY where the turf in question lies inside the recorded boundary of an individually-owned single-family residential lot. Turf lying outside those boundaries is subject to the prohibition.'",
    bold_prefix="SNWA Bulletin WRC-2024-07 (Page 2): ",
    alert=True
)
add_p(
    "Parcel A (Common-Area Parcel 'D' on civil sheets) is owned and maintained by the Desert Sage Ranch Community Association under recorded CC&Rs (Book 175, Page 61). It is NOT an individually owned lot. Under Nevada law and Clark County Code Section 30.64.030(j), Parcel A is fully subject to the nonfunctional turf mandate."
)

add_heading_2("The Value-Engineering Trap and the 12/31/2026 Statutory Conversion Deadline")
add_p(
    "Under SNWA Bulletin WRC-2024-07, turf on an HOA common parcel can only be classified as 'Functional Turf' if it meets one of two rigid criteria:"
)
add_bullet(
    "Playground Turf: Turf located within a 'designated play area' containing installed playground amenities (slides, swings, climbing structures).",
    bold_prefix="1. "
)
add_bullet(
    "Athletic Field Turf: Contiguous turf of not less than 1,500 SF with no dimension less than 30 feet, programmed for organized athletic play.",
    bold_prefix="2. "
)
add_p(
    "In July 2026, Callaway value-engineered out all playground structures from the Phase 3 park to reduce capital expenditure, leaving only a passive open lawn, walking trail, and benches. "
    "Ocotillo's own tabulation sheet (DSR_Ph3_Turf_Planting_Tabulation.xlsx) explicitly documents the consequence: "
    "'Phase 3 turf located within a designated play area with playground amenities: 0 sf.' "
    "Because no play equipment exists and no organized sports field is designated, the entire 18,400 sf of turf in Parcel A is 100% NONFUNCTIONAL TURF under AB 356. "
    "The statutory deadline for complete removal/conversion of nonfunctional turf is DECEMBER 31, 2026. "
    "Approving improvement plans on 12/18/2026 that install 18,400 sf of illegal cool-season turf that must be eradicated 13 days later is an administrative impossibility. Dale Yeoman and Odette Marchetti will reject the resubmittal on this basis alone."
)

add_heading_2("Condition 14 Design Review and Enterprise TAB Homeowner Protest")
add_p(
    "Condition 14 of Tentative Map TM-22-500041 mandates: "
    "'Any significant change to approved plans, including but not limited to landscape and streetscape treatments in common areas, shall be subject to design review as a public hearing before the applicable Town Advisory Board and Planning Commission prior to staff-level action.' "
    "County Advisory Comment A-3 specifically cautions Callaway regarding this requirement."
)
add_p(
    "On October 17, 2026, Ruthann Meeker, Community Association Manager for Sagebrook Community Management (representing the Phase 1/2 HOA Board), sent a formal letter to Garrett Nokes (copied to Sundial). The letter raises two critical alerts:"
)
add_bullet(
    "The Phase 1/2 HOA is facing tens of thousands of dollars in reserve expenditures to convert Phase 1/2 nonfunctional turf at $2.85/sf to meet the 12/31/2026 deadline, and homeowners are monitoring Phase 3 compliance closely.",
    bold_prefix="HOA Turf Conversion Costs: "
)
add_bullet(
    "Homeowners discovered that Callaway stripped the playground amenities (slides, swings, climbing structures) from the Phase 3 park plan. In response, a coalition of Phase 1/2 homeowners has formally organized to attend the November 18, 2026 Enterprise Town Advisory Board (TAB) meeting to publicly protest Callaway's landscape design during public comment.",
    bold_prefix="Organized TAB Protest on 11/18/2026: ",
    alert=True
)
add_p(
    "TAB Calendar Constraints: The Enterprise TAB standard calendar establishes that planning items must be submitted 21 days prior to the meeting date. The submittal cutoff for the November 18 meeting was OCTOBER 28, 2026 (closed). The next regular TAB meeting is DECEMBER 16, 2026 (submittal cutoff November 25). "
    "Because TAB actions are advisory recommendations forwarded to the Planning Commission, any item heard on December 16 cannot be acted upon by the Planning Commission until JANUARY 2027. "
    "If public comment on November 18 prompts the TAB or Comprehensive Planning staff (Odette Marchetti) to require a formal Design Review under Condition 14, administrative approval of the landscape sheets is halted, destroying any possibility of a December 2026 recordation."
)

# SECTION 5
add_heading_1("5. THE FATAL STATUTORY TIME-BOMB: NRS 278.360 & MAP PRESENTATION DEADLINE")
add_p(
    "This is the single most critical legal exposure facing Callaway Land Partners. Garrett Nokes' email emphasizes: 'We can't lose the map... The 12/18 recordation is the whole ballgame.' "
    "Yet, Callaway is operating under a catastrophic misunderstanding of Nevada subdivision law."
)

add_heading_2("The Title Officer's Fatal Misadvice")
add_p(
    "On October 26, 2026, title officer Neil Petrosyan (Silver Butte Title & Escrow) sent an email to Garrett Nokes stating: "
    "'Under NRS 278.360 the tentative gets four years from approval to run its course. Yours was approved 03/14/2022, so the base clock runs to 03/14/2026 — but the statute also allows a two-year extension on top of that, so effectively you're covered out to 03/14/2028. That's a comfortable window. Bottom line: you've got plenty of runway on the entitlement side. I wouldn't sweat the December recordation date from a TM standpoint...'"
)
add_p(
    "Neil Petrosyan's advice is completely, unequivocally incorrect as a matter of Nevada statutory law.",
    bold_prefix="LEGAL WARNING: ",
    alert=True
)

add_heading_2("The Plain Language of NRS 278.360 and Successive Final Maps")
add_p(
    "Nevada Revised Statutes Section 278.360(1) governs the presentation and recordation of final maps in a multi-phase subdivision. It establishes two entirely distinct presentation clocks:"
)
add_bullet(
    "A final map presented for recordation as the first map in a series must be presented to the governing body within four (4) years after tentative map approval.",
    bold_prefix="First Final Map: "
)
add_bullet(
    "'Each successive final map in the same series must be presented within two (2) years after the date on which the immediately preceding final map is recorded. Failure to timely present a map terminates all proceedings relating to the subdivision.' (NRS 278.360(1)(a)(2)).",
    bold_prefix="Successive Final Maps: ",
    alert=True
)

# Table for Map Timeline
t_statute = doc.add_table(rows=5, cols=3)
t_statute.alignment = WD_TABLE_ALIGNMENT.CENTER
t_statute.autofit = False

s_headers = ["Entitlement Event", "Operative Statutory Date", "Legal Status / Consequence"]
for idx, h_text in enumerate(s_headers):
    c = t_statute.rows[0].cells[idx]
    set_cell_background(c, "002B5B")
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(h_text)
    r.font.name = "Calibri"
    r.font.size = Pt(9)
    r.font.bold = True
    r.font.color.rgb = RGBColor(255, 255, 255)

s_data = [
    ("Tentative Map TM-22-500041 Approval", "March 14, 2022", "Established 4-year clock for first final map (extinguished upon Phase 1/2 recordation)."),
    ("Phase 1 & 2 Final Map Recordation (Book 175, Page 60)", "December 23, 2024", "First map recorded. Triggered the mandatory 2-year successive-map presentation clock under NRS 278.360."),
    ("NRS 278.360 Statutory Presentation Deadline for Phase 3", "DECEMBER 23, 2026", "ABSOLUTE STATUTORY DEADLINE. Final map must be formally presented to the governing body on or before this date."),
    ("Statutory Expiration / Termination Event", "December 24, 2026", "If map is not presented by 12/23/2026, ALL PROCEEDINGS TERMINATE. Tentative map becomes VOID by operation of law.")
]

for row_idx, data_tuple in enumerate(s_data):
    row = t_statute.rows[row_idx + 1]
    is_crit = (row_idx >= 2)
    for col_idx, text in enumerate(data_tuple):
        c = row.cells[col_idx]
        set_cell_background(c, "FDE8E8" if is_crit else ("FAFAFA" if row_idx % 2 == 0 else "FFFFFF"))
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9)
        if is_crit:
            r.font.bold = True
            r.font.color.rgb = COLOR_RED if "DECEMBER" in text or "TERMINATE" in text else COLOR_DARK

doc.add_paragraph().paragraph_format.space_after = Pt(4)

add_p(
    "Odette Marchetti's Binding Written Precedent: In an official Department letter dated December 30, 2024 (DSR_ExtensionOfTime_request_and_response.pdf), Clark County Comprehensive Planning formally rejected Callaway's premature extension request, ruling: "
    "'The four-year first-map presentation clock... has accordingly been satisfied and is no longer at issue... The applicable statutory framework under NRS 278.360 continues to govern the tentative map... Failure to timely present a successive map within the applicable statutory period would terminate all further proceedings under TM-22-500041.' "
    "Marchetti reiterated on October 16, 2026 (RE_DSR_tentative_map_status_thread.eml) that informal staff comments cannot modify the statutory clock and directed Sundial to confirm the recording date of Phase 1/2. "
    "Furthermore, Marchetti ruled that under NRS 278.360, an extension can only be applied for AFTER the applicable period has expired—meaning Callaway CANNOT obtain a protective extension prior to December 23, 2026."
)

add_heading_2("The Calendar Trap of a November 30 Resubmittal")
add_p(
    "Dale Yeoman's review letter specifically states: 'Second-round review is generally completed within twenty (20) business days of receipt of a complete resubmittal, subject to workload.' "
    "Consider the calendar math if Callaway resubmits on Monday, November 30, 2026:"
)
add_bullet("Week 1: Dec 1, 2, 3, 4 (4 business days)", bold_prefix="Timeline: ")
add_bullet("Week 2: Dec 7, 8, 9, 10, 11 (5 business days)", bold_prefix="Timeline: ")
add_bullet("Week 3: Dec 14, 15, 16, 17, 18 (5 business days)", bold_prefix="Timeline: ")
add_bullet("Week 4: Dec 21, 22, 23, 24 (4 business days — Dec 25 Christmas holiday)", bold_prefix="Timeline: ")
add_bullet("Day 19 & 20: December 28 & December 29, 2026.", bold_prefix="Completion: ", alert=True)
add_p(
    "The 20-business-day review period alone expires on DECEMBER 29, 2026—SIX DAYS AFTER THE TENTATIVE MAP HAS DIED BY STATUTE. "
    "Even if County reviewers shaved review time to 14 days (clearing on Dec 18), 'presentation' under NRS 278.360 requires: (i) signed technical plan check clearance, (ii) routing and physical endorsement of Mylar certificates by County Surveyor B.J. Trescher, Zoning Administrator Delfina Osmundson, Division of Water Resources, and Southern Nevada Health District, (iii) execution of the SIA, (iv) posting of the $5.445M Performance Bond, and (v) formal submission across the counter to the Board of County Commissioners. "
    "Submitting an uncoordinated package on November 30 that contains fatal turf defects and tree-utility conflicts guarantees second-round rejection. When technical clearance is denied, the map cannot be presented by December 23, 2026, and TM-22-500041 TERMINATES ENTIRELY."
)

# SECTION 6
add_heading_1("6. AUDIT OF RESUBMITTAL TRACKER & OUTSTANDING IMPEDIMENTS")
add_p(
    "In addition to the landscape and presentation deadline crises, Sundial's audit of DSR_Ph3_Resubmittal_Tracker.xlsx reveals multiple technical prerequisites that remain open and must be cleared prior to resubmittal:"
)
add_bullet(
    "Comment U-2 and Condition 22 require current utility capacity confirmations at plan approval. Clark County Water Reclamation District (CCWRD) Sanitary Sewer Capacity Confirmation CCWRD-SCC-2025-1187 (issued 09/30/2025 by Vince Alarid) explicitly states in Paragraph 3: 'This capacity confirmation is issued for a period of one (1) year from the date of issuance and expires on 09/30/2026.' This confirmation EXPIRED 31 DAYS AGO. Plan approval cannot occur without written CCWRD renewal.",
    bold_prefix="Expired CCWRD Sewer Capacity Confirmation (Comment U-2 / Condition 22): ",
    alert=True
)
add_bullet(
    "Comment G-8 and Advisory A-5 mandate a stand-alone ESC sheet identifying NDEP General Permit NVR100000 coverage and NOI tracking number. On March 24, 2025, Sundial filed a Notice of Termination (NDEP-NOT-2025-0442) terminating coverage for Phases 1 & 2 under original authorization NDEP-NVR-2022-1188. Sundial must verify with NDEP Bureau of Water Pollution Control whether Phase 3 requires an active authorization renewal or a dedicated 40-acre NOI prior to ESC sheet finalization.",
    bold_prefix="NDEP Stormwater Authorization Status (Comment G-8 / Advisory A-5 / Tracker Item 10): "
)
add_bullet(
    "Comment F-1 mandates confirming a permanent second point of emergency access for Phase 3 buildout with CCFD and documenting prior approvals on Sheet C-2. A coordination call with Capt. Emmett Roark is targeted for 11/10/2026. This must be closed to satisfy County Fire.",
    bold_prefix="CCFD Permanent Second Access Coordination (Comment F-1 / Tracker Item 5): "
)
add_bullet(
    "Comments U-1 and U-5 mandate showing the joint-trench alignment along the north boundary on storm drain Sheet C-8 to resolve conflicts with the private 20-foot dry utility easement recorded on the Phase 1/2 plat (Book 175, Page 60). Coordination with NV Energy and Southwest Gas must be formally documented.",
    bold_prefix="Dry Utility Joint-Trench / Easement Coordination (Comments U-1, U-5 / Advisory A-1): "
)
add_bullet(
    "Preliminary Title Report SBT-2026-04188 (effective 07/01/2026) remains valid through 01/01/2027 under the County's 6-month rule. However, Schedule B exceptions must be plotted on final map sheets, and Callaway must provide current corporate signatory documentation for the Owner's Dedication certificate (Comment M-5).",
    bold_prefix="Title Report & Owner's Dedication Signatory (Comments M-4, M-5 / Tracker Items 6, 7): "
)

# SECTION 7
add_heading_1("7. ACTIONABLE ACTION PLAN: 'WHAT HAS TO HAPPEN FIRST'")
add_p(
    "To prevent the statutory death of Tentative Map TM-22-500041, resolve the landscape deadlock, and achieve a defensible, approvable resubmittal that can actually record, the project team must execute the following structured sequence of actions immediately. The November 30 date must be abandoned in favor of an accelerated technical filing:"
)

add_heading_2("Phase 1: Emergency Entitlement & Client Strategy Alignment (Target: Nov 2 – Nov 6, 2026)")
add_bullet(
    "Callaway Land Partners must formally acknowledge that under NRS 278.360, the Phase 3 final map presentation deadline is December 23, 2026. Sundial will transmit written confirmation of Phase 1/2 recording data (Book 175, Page 60) to Odette Marchetti to secure Comprehensive Planning's formal presentation deadline letter.",
    bold_prefix="1. Correct Entitlement Presentation Clock: "
)
add_bullet(
    "Callaway must abandon the unviable single-family exemption argument and select one of two legally compliant paths for Parcel A: "
    "(Option A — Amenity Restoration) Reintroduce the value-engineered playground equipment (slides, swings, climbing structure) within a defined 4,200 SF 'designated play area', qualifying it as Functional Playground Turf under SNWA Bulletin WRC-2024-07, and convert the remaining 14,200 SF of turf to drip desert landscape; OR "
    "(Option B — 100% Desert Conversion) Eliminate all turf from Parcel A and redesign the park as an enhanced desert botanical gathering space with shaded ramadas, decomposed granite trails, and zero spray irrigation. Option A neutralizes HOA opposition; Option B provides dramatic water savings.",
    bold_prefix="2. Executive Resolution of Parcel A Park Program: ",
    alert=True
)
add_bullet(
    "Host an urgent working session with Ruthann Meeker (Sagebrook Community Management) and Phase 1/2 Board leadership to present the resolved park program, neutralizing their planned protest at the November 18 Enterprise TAB meeting.",
    bold_prefix="3. HOA Outreach & TAB Neutralization: "
)
add_bullet(
    "Sundial (Max Braddock) to submit an urgent renewal application to Vince Alarid (CCWRD) to re-verify downstream capacity and re-issue capacity confirmation CCWRD-SCC-2025-1187 prior to resubmittal.",
    bold_prefix="4. CCWRD Sewer Capacity Renewal: "
)

add_heading_2("Phase 2: Technical Design & Conflict Resolution (Target: Nov 9 – Nov 16, 2026)")
add_bullet(
    "Sundial (Priya Sarwal) and Ocotillo (Bea Cortland) to conduct a joint CAD/field conflict audit along the 4,160 LF frontage. Map exact tree locations, eliminating plantings within sight visibility triangles (C-2/C-3), within 5' of joint trench (DU-1), within 10' of transformers/pedestals, and clear of storm drain Line A structures (C-8) and fire hydrants.",
    bold_prefix="5. Street Frontage Tree Conflict Audit: "
)
add_bullet(
    "If the audit confirms that physical obstructions restrict frontage capacity below 208 trees, prepare a formal Alternative Standards Application under CCC 30.64.050 and draft the companion 30% Shade Coverage Exhibit per CP-PW-GM-2025-04, documenting that substituted large-canopy species satisfy the County's 15-year thermal shade mandate.",
    bold_prefix="6. Alternative Standards Application & Shade Exhibit: "
)
add_bullet(
    "Conduct coordination call with Capt. Emmett Roark (CCFD), finalize secondary emergency access notes, and update Sheet C-2 alignment.",
    bold_prefix="7. CCFD Emergency Access Sign-Off (Comment F-1): "
)
add_bullet(
    "Verify Phase 3 NDEP NVR100000 NOI authorization tracking number with Bureau of Water Pollution Control and finalize stand-alone ESC Sheet C-10 consistent with the BMP Guidance Manual.",
    bold_prefix="8. NDEP Stormwater ESC Finalization (Comment G-8): "
)
add_bullet(
    "Meet informally with Odette Marchetti to present the resolved landscape plan and confirm that the package does not constitute a 'significant change' requiring TAB Design Review under Condition 14.",
    bold_prefix="9. Comprehensive Planning Pre-Check: "
)

add_heading_2("Phase 3: Package Sealing, Re-Baselining, and QC (Target: Nov 17 – Nov 20, 2026)")
add_bullet(
    "Bea Cortland, PLA to finalize Sheets L-1 through L-4, revise plant schedules to match graphic counts (Comment L-6), update compliance notes (Comment L-3), apply professional seal and signature (Comment L-1), and regenerate companion files DSR_Irrigation_Demand_Worksheet.xlsx and DSR_Ph3_Water_Budget.xlsx.",
    bold_prefix="10. Landscape Finalization & Stamping: "
)
add_bullet(
    "Sundial to update DSR_Ph3_Engineers_Estimate.xlsx reflecting revised landscape quantities (+$88,000). Jonathan R. Kessler, PE to re-seal estimate. Transmit updated $5,445,000 figure to Callaway and Aegis Surety Company for performance bond rider preparation.",
    bold_prefix="11. Engineer's Estimate Re-Certification & Bond Rider: "
)
add_bullet(
    "Sundial survey group to finalize County Surveyor closure sheets (Comment M-7), reconcile Basis of Bearings (Comment M-3), plot Schedule B title exceptions (Comment M-4), and verify Mylar certificate blocks (Comment M-6). Callaway to execute Owner's Dedication certificate (Comment M-5).",
    bold_prefix="12. Final Map Closure & Certificate Check: "
)

add_heading_2("Phase 4: Accelerated Resubmittal & Presentation Routing (Target: Nov 20 – Dec 23, 2026)")
add_bullet(
    "Deliver complete, coordinated, sealed resubmittal package (annotated response matrix, clean revised sheets, red-lined sets, updated water budget, renewed sewer letter, title report, ESC plan, and Alternative Standards package) to Dale Yeoman no later than FRIDAY, NOVEMBER 20, 2026 (or at latest Tuesday, November 24). The November 30 date must be abandoned.",
    bold_prefix="13. Accelerated Resubmittal Delivery: ",
    alert=True
)
add_bullet(
    "Meet with Dale Yeoman and Public Works management at submittal to request an expedited 12-to-14-day technical review, citing the imminent December 23 statutory presentation deadline under NRS 278.360. Target technical sign-off by FRIDAY, DECEMBER 11, 2026.",
    bold_prefix="14. Negotiate Expedited County Review: "
)
add_bullet(
    "Upon technical approval, immediately print Mylar sets and route for physical signatures: County Surveyor B.J. Trescher, Zoning Administrator Delfina Osmundson, Division of Water Resources, and SNHD. Execute SIA, post the $5.445M Aegis Surety Performance Bond, pay fees, and formally present final map FM-26-100290 to the Board of County Commissioners on or before DECEMBER 23, 2026, preserving the subdivision entitlement.",
    bold_prefix="15. Final Map Presentation Routing: ",
    alert=True
)

# SECTION 8 - SIGNATURE BLOCK
add_heading_1("8. PROFESSIONAL CERTIFICATION & SIGNATURE")
add_p(
    "This memorandum represents the professional engineering and surveying evaluation of Sundial Engineering & Survey (NV COA #C-3874), prepared pursuant to the standards of professional practice in the State of Nevada. We remain committed to partnering with Callaway Land Partners to bring Desert Sage Ranch Phase 3 to a successful recordation, but we must do so upon a technical and legal foundation that withstands regulatory scrutiny."
)

doc.add_paragraph().paragraph_format.space_after = Pt(8)

p_sig = doc.add_paragraph()
p_sig.paragraph_format.keep_with_next = True
p_sig.paragraph_format.space_after = Pt(2)
r_sig = p_sig.add_run("Respectfully submitted,")
r_sig.font.name = "Calibri"
r_sig.font.size = Pt(10)

doc.add_paragraph().paragraph_format.space_after = Pt(14)

# Signatures Table
t_sig = doc.add_table(rows=1, cols=2)
t_sig.alignment = WD_TABLE_ALIGNMENT.CENTER
t_sig.autofit = False

c_sig0 = t_sig.rows[0].cells[0]
c_sig0.width = Inches(3.25)
p_s0 = c_sig0.paragraphs[0]
p_s0.paragraph_format.space_after = Pt(2)
r_s0 = p_s0.add_run("_________________________________________\n")
r_s0.font.name = "Calibri"
r_s0.font.size = Pt(10)
r_s0_b = p_s0.add_run("Jonathan R. Kessler, PE\n")
r_s0_b.font.name = "Calibri"
r_s0_b.font.size = Pt(10)
r_s0_b.font.bold = True
r_s0_b.font.color.rgb = COLOR_PRIMARY
r_s0_t = p_s0.add_run("Principal-in-Charge\nNevada Professional Engineer No. 14203\nSundial Engineering & Survey\njkessler@sundialensv.com")
r_s0_t.font.name = "Calibri"
r_s0_t.font.size = Pt(9.5)
r_s0_t.font.color.rgb = COLOR_DARK

c_sig1 = t_sig.rows[0].cells[1]
c_sig1.width = Inches(3.25)
p_s1 = c_sig1.paragraphs[0]
p_s1.paragraph_format.space_after = Pt(2)
r_s1 = p_s1.add_run("_________________________________________\n")
r_s1.font.name = "Calibri"
r_s1.font.size = Pt(10)
r_s1_b = p_s1.add_run("Max Braddock\n")
r_s1_b.font.name = "Calibri"
r_s1_b.font.size = Pt(10)
r_s1_b.font.bold = True
r_s1_b.font.color.rgb = COLOR_PRIMARY
r_s1_t = p_s1.add_run("Project Manager\nSundial Engineering & Survey\nDirect: (702) 555-0144\nmbraddock@sundialensv.com")
r_s1_t.font.name = "Calibri"
r_s1_t.font.size = Pt(9.5)
r_s1_t.font.color.rgb = COLOR_DARK

# Save docx
docx_path = "output/Memo_to_Callaway_10-31-2026.docx"
doc.save(docx_path)
print(f"Saved {docx_path}")

