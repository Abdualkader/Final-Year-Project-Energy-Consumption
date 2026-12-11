"""
EnerVision — Final Report Document Generator
Converts docs/final_report_part_iv.md into:
1. docs/final_report_part_iv.docx (Professional Word Document with embedded images & tables)
2. docs/final_report_part_iv.html (Executive Standalone HTML Report for browser viewing & PDF printing)
"""

import os
import re
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DOCS_DIR = os.path.join(PROJECT_ROOT, "docs")
MD_FILE = os.path.join(DOCS_DIR, "final_report_part_iv.md")
DOCX_FILE = os.path.join(DOCS_DIR, "final_report_part_iv.docx")
HTML_FILE = os.path.join(DOCS_DIR, "final_report_part_iv.html")

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def generate_docx():
    print(f"Generating Word Document: {DOCX_FILE}...")
    doc = docx.Document()
    
    # Page Margins: 1 inch all around
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    with open(MD_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    in_code_block = False
    code_lines = []
    code_lang = ""
    table_lines = []
    
    i = 0
    n = len(lines)
    while i < n:
        raw_line = lines[i]
        line = raw_line.rstrip("\r\n")
        
        # Handle Code Blocks
        if line.startswith("```"):
            if not in_code_block:
                in_code_block = True
                code_lang = line[3:].strip()
                code_lines = []
                i += 1
                continue
            else:
                in_code_block = False
                # Emit code block table or formatted box
                code_text = "\n".join(code_lines)
                table = doc.add_table(rows=1, cols=1)
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                cell = table.cell(0, 0)
                cell.width = Inches(6.5)
                set_cell_background(cell, "F1F5F9")
                set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
                
                cp = cell.paragraphs[0]
                cp.paragraph_format.space_before = Pt(2)
                cp.paragraph_format.space_after = Pt(2)
                cp.paragraph_format.line_spacing = Pt(11)
                run = cp.add_run(code_text)
                run.font.name = "Consolas"
                run.font.size = Pt(8.5)
                run.font.color.rgb = RGBColor(15, 23, 42)
                
                doc.add_paragraph().paragraph_format.space_after = Pt(4)
                i += 1
                continue
                
        if in_code_block:
            code_lines.append(line)
            i += 1
            continue
            
        # Handle Tables
        if "|" in line and line.strip().startswith("|") and line.strip().endswith("|"):
            table_lines = [line]
            i += 1
            while i < n and "|" in lines[i] and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                table_lines.append(lines[i].rstrip("\r\n"))
                i += 1
                
            # Process table_lines
            rows = []
            for tl in table_lines:
                # Skip separator lines like | :--- | :---: |
                cleaned = tl.strip()[1:-1]
                cells = [c.strip() for c in cleaned.split("|")]
                if all(re.match(r'^:?-+:?$', c) for c in cells):
                    continue
                rows.append(cells)
                
            if rows:
                num_cols = max(len(r) for r in rows)
                docx_table = doc.add_table(rows=len(rows), cols=num_cols)
                docx_table.alignment = WD_TABLE_ALIGNMENT.CENTER
                
                for r_idx, r_data in enumerate(rows):
                    is_header = (r_idx == 0)
                    for c_idx in range(num_cols):
                        val = r_data[c_idx] if c_idx < len(r_data) else ""
                        c_cell = docx_table.cell(r_idx, c_idx)
                        set_cell_margins(c_cell, top=80, bottom=80, left=120, right=120)
                        
                        p = c_cell.paragraphs[0]
                        p.paragraph_format.space_before = Pt(2)
                        p.paragraph_format.space_after = Pt(2)
                        
                        # Strip simple markdown like ** or *
                        clean_val = val.replace("**", "").replace("$", "")
                        run = p.add_run(clean_val)
                        run.font.name = "Calibri"
                        run.font.size = Pt(9)
                        
                        if is_header:
                            set_cell_background(c_cell, "0F172A")
                            run.font.bold = True
                            run.font.color.rgb = RGBColor(255, 255, 255)
                        else:
                            bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
                            set_cell_background(c_cell, bg)
                            run.font.color.rgb = RGBColor(30, 41, 59)
                            
                doc.add_paragraph().paragraph_format.space_after = Pt(6)
            continue

        # Handle Images
        img_match = re.match(r'!\[(.*?)\]\((.*?)\)', line.strip())
        if img_match:
            caption = img_match.group(1)
            img_rel_path = img_match.group(2)
            img_path = os.path.normpath(os.path.join(DOCS_DIR, img_rel_path))
            
            if os.path.exists(img_path):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(8)
                p.paragraph_format.space_after = Pt(2)
                p.add_run().add_picture(img_path, width=Inches(5.8))
                
                if caption:
                    cap_p = doc.add_paragraph()
                    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    cap_p.paragraph_format.space_before = Pt(0)
                    cap_p.paragraph_format.space_after = Pt(8)
                    cap_run = cap_p.add_run(f"Figure: {caption}")
                    cap_run.font.name = "Calibri"
                    cap_run.font.size = Pt(9.5)
                    cap_run.font.italic = True
                    cap_run.font.color.rgb = RGBColor(100, 116, 139)
            i += 1
            continue

        # Handle Headings
        if line.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(8)
            run = p.add_run(line[2:].strip())
            run.font.name = "Calibri"
            run.font.size = Pt(20)
            run.font.bold = True
            run.font.color.rgb = RGBColor(15, 23, 42)
            i += 1
            continue

        if line.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run(line[3:].strip())
            run.font.name = "Calibri"
            run.font.size = Pt(16)
            run.font.bold = True
            run.font.color.rgb = RGBColor(16, 185, 129)
            i += 1
            continue

        if line.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(line[4:].strip())
            run.font.name = "Calibri"
            run.font.size = Pt(13)
            run.font.bold = True
            run.font.color.rgb = RGBColor(30, 41, 59)
            i += 1
            continue

        if line.startswith("#### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            run = p.add_run(line[5:].strip())
            run.font.name = "Calibri"
            run.font.size = Pt(11.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor(51, 65, 85)
            i += 1
            continue

        # Handle Bullet points
        if line.strip().startswith("* ") or line.strip().startswith("- "):
            clean_line = line.strip()[2:].strip()
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            
            # Simple bold parsing inside list
            parts = re.split(r'(\*\*.*?\*\*)', clean_line)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p.add_run(part[2:-2])
                    r.font.bold = True
                else:
                    r = p.add_run(part.replace("$", ""))
                r.font.name = "Calibri"
                r.font.size = Pt(10.5)
            i += 1
            continue

        # Handle numbered list items
        num_match = re.match(r'^(\d+)\.\s+(.*)$', line.strip())
        if num_match:
            num = num_match.group(1)
            text = num_match.group(2)
            p = doc.add_paragraph(style='List Number')
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            
            parts = re.split(r'(\*\*.*?\*\*)', text)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p.add_run(part[2:-2])
                    r.font.bold = True
                else:
                    r = p.add_run(part.replace("$", ""))
                r.font.name = "Calibri"
                r.font.size = Pt(10.5)
            i += 1
            continue

        # Handle Dividers
        if line.strip() == "---":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run("_________________________________________________________________________________")
            run.font.color.rgb = RGBColor(226, 232, 240)
            run.font.size = Pt(8)
            i += 1
            continue

        # Regular Paragraph
        if line.strip():
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.15
            
            parts = re.split(r'(\*\*.*?\*\*|\*.*?\*)', line)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p.add_run(part[2:-2])
                    r.font.bold = True
                elif part.startswith("*") and part.endswith("*") and len(part) > 1:
                    r = p.add_run(part[1:-1])
                    r.font.italic = True
                else:
                    r = p.add_run(part.replace("$", ""))
                r.font.name = "Calibri"
                r.font.size = Pt(10.5)
                r.font.color.rgb = RGBColor(30, 41, 59)
                
        i += 1
        
    doc.save(DOCX_FILE)
    print(f"[OK] Word Document successfully generated: {DOCX_FILE}")


def generate_html():
    print(f"Generating HTML Document: {HTML_FILE}...")
    with open(MD_FILE, "r", encoding="utf-8") as f:
        md_text = f.read()
        
    # Build complete HTML with embedded CSS styling
    html_lines = []
    html_lines.append("""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>EnerVision — Part IV: Implementation and Testing Phase</title>
  <style>
    body {
      font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
      line-height: 1.65;
      color: #1e293b;
      background-color: #f8fafc;
      margin: 0;
      padding: 40px 20px;
    }
    .report-container {
      max-width: 960px;
      margin: 0 auto;
      background: #ffffff;
      padding: 60px 80px;
      border-radius: 16px;
      box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05), 0 8px 10px -6px rgba(0, 0, 0, 0.05);
      border: 1px solid #e2e8f0;
    }
    h1 {
      color: #0f172a;
      font-size: 2.2rem;
      border-bottom: 3px solid #10b981;
      padding-bottom: 12px;
      margin-top: 40px;
      margin-bottom: 24px;
    }
    h2 {
      color: #10b981;
      font-size: 1.65rem;
      margin-top: 36px;
      margin-bottom: 16px;
      border-bottom: 1px solid #e2e8f0;
      padding-bottom: 8px;
    }
    h3 {
      color: #1e293b;
      font-size: 1.25rem;
      margin-top: 28px;
      margin-bottom: 12px;
    }
    h4 {
      color: #475569;
      font-size: 1.1rem;
      margin-top: 20px;
      margin-bottom: 8px;
    }
    p, li {
      font-size: 1.02rem;
      color: #334155;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 24px 0;
      font-size: 0.95rem;
      border-radius: 8px;
      overflow: hidden;
      box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    th, td {
      padding: 12px 14px;
      text-align: left;
      border-bottom: 1px solid #e2e8f0;
    }
    th {
      background-color: #0f172a;
      color: #ffffff;
      font-weight: 600;
    }
    tr:nth-child(even) {
      background-color: #f8fafc;
    }
    tr:hover {
      background-color: #f1f5f9;
    }
    pre {
      background-color: #0f172a;
      color: #f8fafc;
      padding: 16px 20px;
      border-radius: 8px;
      overflow-x: auto;
      font-family: 'Consolas', 'Monaco', monospace;
      font-size: 0.88rem;
      line-height: 1.5;
      margin: 20px 0;
    }
    code {
      font-family: 'Consolas', 'Monaco', monospace;
      background: #f1f5f9;
      color: #0f172a;
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 0.9em;
    }
    pre code {
      background: transparent;
      color: inherit;
      padding: 0;
    }
    .figure-box {
      text-align: center;
      margin: 32px 0;
      padding: 16px;
      background: #f8fafc;
      border-radius: 12px;
      border: 1px solid #e2e8f0;
    }
    .figure-box img {
      max-width: 100%;
      height: auto;
      border-radius: 8px;
      box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
    }
    .figure-caption {
      margin-top: 10px;
      font-size: 0.92rem;
      font-style: italic;
      color: #64748b;
    }
    hr {
      border: 0;
      height: 1px;
      background: #e2e8f0;
      margin: 36px 0;
    }
    @media print {
      body { background: white; padding: 0; }
      .report-container { box-shadow: none; border: none; padding: 0; }
    }
  </style>
</head>
<body>
<div class="report-container">
""")

    # Parse markdown to clean HTML
    lines = md_text.splitlines()
    in_code = False
    in_table = False
    table_rows = []
    
    for line in lines:
        if line.startswith("```"):
            if not in_code:
                in_code = True
                html_lines.append("<pre><code>")
            else:
                in_code = False
                html_lines.append("</code></pre>")
            continue
            
        if in_code:
            # Escape HTML characters inside code
            escaped = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            html_lines.append(escaped)
            continue
            
        if "|" in line and line.strip().startswith("|") and line.strip().endswith("|"):
            if not in_table:
                in_table = True
                table_rows = []
            table_rows.append(line)
            continue
        else:
            if in_table:
                in_table = False
                html_lines.append("<table>")
                header_done = False
                for tr in table_rows:
                    cleaned = tr.strip()[1:-1]
                    cells = [c.strip() for c in cleaned.split("|")]
                    if all(re.match(r'^:?-+:?$', c) for c in cells):
                        continue
                    if not header_done:
                        html_lines.append("<thead><tr>" + "".join(f"<th>{c}</th>" for c in cells) + "</tr></thead><tbody>")
                        header_done = True
                    else:
                        html_lines.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
                html_lines.append("</tbody></table>")
                table_rows = []
                
        # Image
        img_match = re.match(r'!\[(.*?)\]\((.*?)\)', line.strip())
        if img_match:
            caption = img_match.group(1)
            img_rel = img_match.group(2)
            html_lines.append(f"""
<div class="figure-box">
  <img src="{img_rel}" alt="{caption}">
  <div class="figure-caption">Figure: {caption}</div>
</div>
""")
            continue
            
        # Headings
        if line.startswith("# "):
            html_lines.append(f"<h1>{line[2:].strip()}</h1>")
            continue
        if line.startswith("## "):
            html_lines.append(f"<h2>{line[3:].strip()}</h2>")
            continue
        if line.startswith("### "):
            html_lines.append(f"<h3>{line[4:].strip()}</h3>")
            continue
        if line.startswith("#### "):
            html_lines.append(f"<h4>{line[5:].strip()}</h4>")
            continue
            
        # Divider
        if line.strip() == "---":
            html_lines.append("<hr>")
            continue
            
        # Lists
        if line.strip().startswith("* ") or line.strip().startswith("- "):
            item = line.strip()[2:]
            # formatting
            item = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', item)
            item = re.sub(r'\*(.*?)\*', r'<em>\1</em>', item)
            html_lines.append(f"<ul><li>{item}</li></ul>")
            continue
            
        num_match = re.match(r'^(\d+)\.\s+(.*)$', line.strip())
        if num_match:
            item = num_match.group(2)
            item = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', item)
            item = re.sub(r'\*(.*?)\*', r'<em>\1</em>', item)
            html_lines.append(f"<ol start='{num_match.group(1)}'><li>{item}</li></ol>")
            continue
            
        if line.strip():
            p_text = line.strip()
            p_text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', p_text)
            p_text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', p_text)
            html_lines.append(f"<p>{p_text}</p>")
            
    html_lines.append("</div>\n</body>\n</html>")
    
    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(html_lines))
    print(f"[OK] HTML Document successfully generated: {HTML_FILE}")

if __name__ == "__main__":
    generate_docx()
    generate_html()
    print("\nAll Final Report artifacts built successfully!")
