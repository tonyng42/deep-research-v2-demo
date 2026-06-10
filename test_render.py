"""Test the rendering pipeline: raw report -> styled HTML"""

import re
import markdown as md_lib
from pathlib import Path

# Load the sample report we captured earlier
report_path = Path(__file__).parent / "sample_report.md"
report = report_path.read_text(encoding="utf-8")

# Convert [cite: N, M, ...] to superscript
def replace_citation(match):
    nums = match.group(1)
    return f'<span class="cite-num">[{nums}]</span>'

text = re.sub(r'\[cite:\s*([0-9,\s]+)\]', replace_citation, report)

# Convert to HTML
html = md_lib.markdown(text, extensions=['tables', 'fenced_code', 'nl2br'])

# Check results
print(f"Original length: {len(report)}")
print(f"HTML length: {len(html)}")
print(f"\nContains [cite:]: {'[cite:' in html}")
print(f"Contains cite-num class: {'cite-num' in html}")
print(f"Contains <table>: {'<table>' in html}")
print(f"Contains <h1>: {'<h1>' in html}")
print(f"Contains <h2>: {'<h2>' in html}")

# Save rendered HTML for inspection
out_path = Path(__file__).parent / "test_render.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(f"""<!DOCTYPE html>
<html><head><style>
body {{ font-family: Georgia, serif; max-width: 800px; margin: 2rem auto; padding: 0 1rem; line-height: 1.8; color: #1a1a1a; }}
h1 {{ border-bottom: 2px solid #4285f4; padding-bottom: 0.5rem; }}
h2 {{ color: #1a73e8; border-bottom: 1px solid #e8eaed; padding-bottom: 0.3rem; }}
h3 {{ color: #333; }}
p {{ text-align: justify; }}
table {{ width: 100%; border-collapse: collapse; margin: 1.5rem 0; font-family: Arial, sans-serif; font-size: 0.9rem; }}
th {{ background-color: #4285f4; color: white; padding: 10px 12px; text-align: left; }}
td {{ padding: 10px 12px; border-bottom: 1px solid #e0e0e0; }}
tr:nth-child(even) {{ background-color: #f8f9fa; }}
code {{ background-color: #f1f3f4; padding: 2px 6px; border-radius: 3px; color: #d93025; }}
.cite-num {{ font-size: 0.7em; vertical-align: super; color: #1a73e8; font-weight: 600; }}
</style></head><body>
{html}
</body></html>""")

print(f"\nRendered HTML saved to {out_path}")
print("Open it in a browser to verify styling.")

# Show first bit of HTML
print(f"\nFirst 500 chars of HTML:")
print(html[:500])
