import docx

doc = docx.Document('output/Memo_to_Callaway_10-31-2026.docx')

lines = []
lines.append("# SUNDIAL ENGINEERING & SURVEY")
lines.append("**4720 South Rainbow Boulevard, Suite 210 · Las Vegas, NV 89103 · (702) 555-0142 · NV COA #C-3874**\n")
lines.append("---\n")
lines.append("## MEMORANDUM\n")

MAJOR_SECTIONS = [
    "1. EXECUTIVE SUMMARY",
    "2. TECHNICAL AUDIT",
    "3. CROSS-DISCIPLINE IMPACTS",
    "4. REGULATORY ANALYSIS",
    "5. THE FATAL STATUTORY TIME-BOMB",
    "6. AUDIT OF RESUBMITTAL TRACKER",
    "7. ACTIONABLE ACTION PLAN",
    "8. PROFESSIONAL CERTIFICATION"
]

SUB_SECTIONS = [
    "Frontage Reconciliation",
    "Physical, Civil",
    "The Alternative Standards",
    "Water Budget Recalculation",
    "Landscape Architect",
    "Engineer's Estimate",
    "Refutation of Outside",
    "The Value-Engineering Trap",
    "Condition 14 Design",
    "The Title Officer",
    "The Plain Language",
    "The Calendar Trap",
    "Phase 1: Emergency Entitlement",
    "Phase 2: Technical Design",
    "Phase 3: Package Sealing",
    "Phase 4: Accelerated Resubmittal"
]

table_idx = 0
for element in doc.element.body:
    if element.tag.endswith('tbl'):
        tbl = doc.tables[table_idx]
        table_idx += 1
        if len(tbl.columns) == 2 and table_idx == 1:
            for row in tbl.rows:
                k = row.cells[0].text.strip().replace('\n', ' ')
                v = row.cells[1].text.strip().replace('\n', '\n> ')
                lines.append(f"**{k}** {v}\n")
            lines.append("---\n")
        elif len(tbl.columns) == 2 and table_idx == 5:
            # signature table
            lines.append("\n| | |\n| :--- | :--- |")
            c0 = tbl.rows[0].cells[0].text.strip().replace('\n', '<br>')
            c1 = tbl.rows[0].cells[1].text.strip().replace('\n', '<br>')
            lines.append(f"| {c0} | {c1} |\n")
        else:
            lines.append("\n")
            headers = [c.text.strip().replace('\n', ' ') for c in tbl.rows[0].cells]
            lines.append("| " + " | ".join(headers) + " |")
            lines.append("| " + " | ".join([":---"] * len(headers)) + " |")
            for row in tbl.rows[1:]:
                cells = [c.text.strip().replace('\n', ' ') for c in row.cells]
                lines.append("| " + " | ".join(cells) + " |")
            lines.append("\n")
    elif element.tag.endswith('p'):
        for p in doc.paragraphs:
            if p._p == element:
                txt = p.text.strip()
                if not txt:
                    continue
                if any(txt.startswith(sec) for sec in MAJOR_SECTIONS):
                    lines.append(f"\n## {txt}\n")
                elif any(txt.startswith(sub) for sub in SUB_SECTIONS):
                    lines.append(f"\n### {txt}\n")
                elif p.style.name == 'List Bullet':
                    lines.append(f"- {txt}")
                elif "Respectfully submitted" in txt:
                    lines.append(f"\n{txt}\n")
                else:
                    lines.append(f"{txt}\n")
                break

with open('output/Memo_to_Callaway_10-31-2026.md', 'w') as f:
    f.write('\n'.join(lines))

print("Regenerated output/Memo_to_Callaway_10-31-2026.md successfully")
