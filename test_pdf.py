"""Test PDF generation with sample report"""
import re, json
from datetime import datetime
from pathlib import Path

# Import the generate_pdf function by running the same logic
from fpdf import FPDF

report = Path('sample_report.md').read_text(encoding='utf-8')
sources = json.loads(Path('sample_annotations.json').read_text(encoding='utf-8'))

# Clean
clean_text = re.sub(r'\[cite:\s*[0-9,\s]+\]', '', report)
clean_text = re.sub(r'\*\*(.+?)\*\*', r'\1', clean_text)
clean_text = re.sub(r'\*(.+?)\*', r'\1', clean_text)
clean_text = re.sub(r'`(.+?)`', r'\1', clean_text)

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=20)
pdf.add_page()

pdf.set_font("Helvetica", "B", 20)
pdf.set_text_color(26, 115, 232)
pdf.cell(0, 12, "Deep Research v2.0 Report", new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)

pdf.set_font("Helvetica", "I", 10)
pdf.set_text_color(100, 100, 100)
pdf.cell(0, 6, "Query: What is Python?", new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", new_x="LMARGIN", new_y="NEXT")
pdf.ln(4)

pdf.set_draw_color(66, 133, 244)
pdf.set_line_width(0.5)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(6)

pdf.set_text_color(26, 26, 26)
for line in clean_text.split('\n'):
    stripped = line.strip()
    if not stripped:
        pdf.ln(3)
        continue

    if stripped.startswith('# '):
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_text_color(26, 26, 26)
        pdf.multi_cell(0, 8, stripped[2:])
        pdf.ln(2)
    elif stripped.startswith('## '):
        pdf.ln(3)
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(26, 115, 232)
        pdf.multi_cell(0, 7, stripped[3:])
        pdf.ln(1)
    elif stripped.startswith('### '):
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(51, 51, 51)
        pdf.multi_cell(0, 6, stripped[4:])
        pdf.ln(1)
    elif stripped.startswith(('* ', '- ')):
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(26, 26, 26)
        item = stripped[2:]
        pdf.multi_cell(0, 5, f"  - {item}")
    elif stripped.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.')):
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(26, 26, 26)
        pdf.multi_cell(0, 5, stripped)
    elif stripped.startswith('|'):
        pdf.set_font("Courier", "", 8)
        pdf.set_text_color(51, 51, 51)
        pdf.multi_cell(0, 4, stripped)
    else:
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(26, 26, 26)
        pdf.multi_cell(0, 5, stripped)

# Sources
unique_sources = []
seen = set()
for s in sources:
    title = s.get("title", "").split('\n')[0]
    url = s.get("url", "")
    if url not in seen:
        seen.add(url)
        unique_sources.append({"title": title, "url": url})

if unique_sources:
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(26, 115, 232)
    pdf.cell(0, 10, "Sources", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(51, 51, 51)
    for i, src in enumerate(unique_sources[:30], 1):
        title = src.get("title", f"Source {i}")
        url = src.get("url", "")
        pdf.multi_cell(0, 4, f"[{i}] {title}")
        if url:
            pdf.set_text_color(26, 115, 232)
            pdf.multi_cell(0, 4, f"    {url[:100]}")
            pdf.set_text_color(51, 51, 51)
        pdf.ln(1)

out = pdf.output()
Path('test_output.pdf').write_bytes(out)
print(f"PDF generated: {len(out)} bytes ({len(out)//1024}KB)")
print(f"Pages: {pdf.pages_count}")
print("Saved to test_output.pdf")
