import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def build_materials_acceptance_record():
    doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')
    
    # Helpers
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

    # 1. Update Header / Metadata (P3 - P6)
    # P3: To
    p3 = doc.paragraphs[3]
    p3.text = ""
    r = p3.add_run("To:")
    set_run(r, "To:", size_pt=10, bold=True)
    r = p3.add_run("\tAdrian Vance, Project Engineer (Structural/Geotechnical), Owner's Representative")
    set_run(r, "\tAdrian Vance, Project Engineer (Structural/Geotechnical), Owner's Representative", size_pt=10)
    add_tab_stop(p3, 1200)

    # P4: From
    p4 = doc.paragraphs[4]
    p4.text = ""
    r = p4.add_run("From:")
    set_run(r, "From:", size_pt=10, bold=True)
    r = p4.add_run("\tKaren Tarbray, Materials / QA Reviewer")
    set_run(r, "\tKaren Tarbray, Materials / QA Reviewer", size_pt=10)
    add_tab_stop(p4, 1200)

    # P5: Date
    p5 = doc.paragraphs[5]
    p5.text = ""
    r = p5.add_run("Date:")
    set_run(r, "Date:", size_pt=10, bold=True)
    r = p5.add_run("\t07/15/2026")
    set_run(r, "\t07/15/2026", size_pt=10)
    add_tab_stop(p5, 1200)

    # P6: Subject
    p6 = doc.paragraphs[6]
    p6.text = ""
    r = p6.add_run("Subject:")
    set_run(r, "Subject:", size_pt=10, bold=True)
    r = p6.add_run("\tMaterials Acceptance Record — Item 054: Block A Slab-on-Grade Fill Compaction Testing (Field Density Report SF-26-0708)")
    set_run(r, "\tMaterials Acceptance Record — Item 054: Block A Slab-on-Grade Fill Compaction Testing (Field Density Report SF-26-0708)", size_pt=10)
    add_tab_stop(p6, 1200)

    # We want Distribution line as P6b, with the bottom border moved to P6b
    remove_bottom_border(p6)
    p6.paragraph_format.space_after = Pt(2)
    
    # Add Distribution paragraph before P7
    p7 = doc.paragraphs[7] # '1.  PURPOSE'
    p_dist = p7.insert_paragraph_before()
    p_dist.paragraph_format.space_before = Pt(0)
    p_dist.paragraph_format.space_after = Pt(4)
    p_dist.paragraph_format.line_spacing = 1.15
    add_tab_stop(p_dist, 1200)
    r = p_dist.add_run("Distribution:")
    set_run(r, "Distribution:", size_pt=10, bold=True)
    r = p_dist.add_run("\tRachel Marlbeck (Thornbury State University); Steven Kendrow, Marcus Whitfield (Rowan Bay Constructors); Gregory Nash, PE (Calloway Braddock); Talia Brennard, PE (Vantree Materials Testing); Elena Prokopiou, Rahul Nimkar (Thelbridge)")
    set_run(r, "\tRachel Marlbeck (Thornbury State University); Steven Kendrow, Marcus Whitfield (Rowan Bay Constructors); Gregory Nash, PE (Calloway Braddock); Talia Brennard, PE (Vantree Materials Testing); Elena Prokopiou, Rahul Nimkar (Thelbridge)", size_pt=9.5)
    set_bottom_border(p_dist)

    print("Header updated successfully.")

build_materials_acceptance_record()
