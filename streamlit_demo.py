"""
Deep Research v2.0 Interactions API Demo
Showcases how to integrate Google's Deep Research v2.0 with streaming progress.
"""

import streamlit as st
from google import genai
import time
import os
import json
import re
import base64
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
import graphviz

# Load environment variables
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

# Sessions directory for auto-save
SESSIONS_DIR = Path(__file__).parent / "sessions"
SESSIONS_DIR.mkdir(exist_ok=True)


def save_session(query, model, report, sources, images, elapsed):
    """Auto-save a completed session to disk."""
    images_b64 = [base64.b64encode(img).decode() for img in images]
    session_data = {
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "model": model,
        "report": report,
        "sources": sources,
        "images_b64": images_b64,
        "elapsed": elapsed,
    }
    # Use timestamp + truncated query as filename
    slug = re.sub(r'[^a-zA-Z0-9]+', '_', query[:40]).strip('_').lower()
    filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{slug}.json"
    filepath = SESSIONS_DIR / filename
    filepath.write_text(json.dumps(session_data, indent=2), encoding="utf-8")
    return filepath


def list_saved_sessions():
    """List all saved sessions, newest first."""
    files = sorted(SESSIONS_DIR.glob("*.json"), reverse=True)
    sessions = []
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            label = f"{data.get('timestamp', '')[:16]}  —  {data.get('query', '')[:60]}"
            sessions.append({"label": label, "path": f, "data": data})
        except Exception:
            continue
    return sessions


def load_session(session_info):
    """Load a saved session into session state."""
    data = session_info["data"]
    st.session_state.final_report = data.get("report", "")
    st.session_state.last_query = data.get("query", "")
    st.session_state.elapsed = data.get("elapsed", 0)
    st.session_state.report_sources = data.get("sources", [])
    st.session_state.report_images = [
        base64.b64decode(img_b64) for img_b64 in data.get("images_b64", [])
    ]

# Page config
st.set_page_config(
    page_title="Deep Research v2.0 API Demo",
    page_icon="🔬",
    layout="wide"
)

# Custom CSS for professional report styling
st.markdown("""
<style>
    .report-container {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 2rem 2.5rem;
        margin: 1rem 0;
        font-family: 'Georgia', 'Times New Roman', serif;
        line-height: 1.8;
        color: #1a1a1a;
    }
    .report-container h1 {
        font-size: 1.8rem;
        border-bottom: 2px solid #4285f4;
        padding-bottom: 0.5rem;
        margin-bottom: 1.5rem;
        color: #1a1a1a;
    }
    .report-container h2 {
        font-size: 1.4rem;
        color: #1a73e8;
        margin-top: 2rem;
        margin-bottom: 0.8rem;
        border-bottom: 1px solid #e8eaed;
        padding-bottom: 0.3rem;
    }
    .report-container h3 {
        font-size: 1.15rem;
        color: #333;
        margin-top: 1.5rem;
    }
    .report-container p {
        margin-bottom: 1rem;
        text-align: justify;
    }
    .report-container ul, .report-container ol {
        margin-bottom: 1rem;
        padding-left: 1.5rem;
    }
    .report-container li {
        margin-bottom: 0.5rem;
    }
    .report-container table {
        width: 100%;
        border-collapse: collapse;
        margin: 1.5rem 0;
        font-family: 'Arial', sans-serif;
        font-size: 0.9rem;
    }
    .report-container th {
        background-color: #4285f4;
        color: white;
        padding: 10px 12px;
        text-align: left;
        font-weight: 600;
    }
    .report-container td {
        padding: 10px 12px;
        border-bottom: 1px solid #e0e0e0;
    }
    .report-container tr:nth-child(even) {
        background-color: #f8f9fa;
    }
    .report-container tr:hover {
        background-color: #e8f0fe;
    }
    .report-container code {
        background-color: #f1f3f4;
        padding: 2px 6px;
        border-radius: 3px;
        font-size: 0.9em;
        color: #d93025;
    }
    .report-container blockquote {
        border-left: 4px solid #4285f4;
        padding-left: 1rem;
        margin: 1rem 0;
        color: #555;
        font-style: italic;
    }
    .cite-num {
        font-size: 0.7em;
        vertical-align: super;
        color: #1a73e8;
        font-weight: 600;
        cursor: default;
    }
    .sources-container {
        background-color: #f8f9fa;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1.5rem 2rem;
        margin: 1rem 0;
        font-family: 'Arial', sans-serif;
        font-size: 0.85rem;
    }
    .sources-container h3 {
        color: #1a73e8;
        margin-bottom: 1rem;
    }
    .sources-container a {
        color: #1a73e8;
        text-decoration: none;
    }
    .sources-container a:hover {
        text-decoration: underline;
    }
    .source-item {
        padding: 4px 0;
        border-bottom: 1px solid #eee;
    }
    .source-title {
        font-weight: 500;
    }
    .source-domain {
        color: #888;
        font-size: 0.85em;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "final_report" not in st.session_state:
    st.session_state.final_report = ""
if "report_images" not in st.session_state:
    st.session_state.report_images = []
if "report_sources" not in st.session_state:
    st.session_state.report_sources = []
if "last_query" not in st.session_state:
    st.session_state.last_query = ""
if "elapsed" not in st.session_state:
    st.session_state.elapsed = 0

# Title
st.title("Deep Research v2.0 Interactions API Demo")
st.markdown("**Showcase:** Google's autonomous research agents via the Interactions API")

# Architecture diagram
with st.expander("**Architecture & Flow Diagram**", expanded=False):
    st.markdown("### Deep Research v2.0 Interactions API Flow")

    diagram = graphviz.Digraph()
    diagram.attr(rankdir='TB', size='10,12')
    diagram.attr('node', shape='box', style='rounded,filled', fontname='Arial', fontsize='11')

    diagram.node('A', 'User enters\nresearch query', fillcolor='#e1f5ff')
    diagram.node('E', 'Initialize genai.Client()', fillcolor='#f0e6ff')
    diagram.node('F', 'interactions.create(\n  stream=True,\n  background=True\n)', fillcolor='#f0e6ff')
    diagram.node('I', 'Process Stream\nEvents', fillcolor='#fff4e1', shape='diamond')
    diagram.node('J', 'JSON text delta\n(progress update)', fillcolor='#e6f3ff')
    diagram.node('K', 'Markdown text delta\n(report content)', fillcolor='#e6f3ff')
    diagram.node('IMG', 'Image delta\n(visualizations)', fillcolor='#ffe6f0')
    diagram.node('ANN', 'Annotation delta\n(citations/URLs)', fillcolor='#d4f4dd')
    diagram.node('O', 'Render Report\n+ Images + Citations', fillcolor='#d4f4dd')

    diagram.edge('A', 'E')
    diagram.edge('E', 'F')
    diagram.edge('F', 'I')
    diagram.edge('I', 'J', label='```json')
    diagram.edge('I', 'K', label='markdown')
    diagram.edge('I', 'IMG', label='image')
    diagram.edge('I', 'ANN', label='annotation')
    diagram.edge('J', 'I')
    diagram.edge('K', 'I')
    diagram.edge('IMG', 'I')
    diagram.edge('ANN', 'I')
    diagram.edge('I', 'O', label='stream end')

    st.graphviz_chart(diagram)

# Sidebar
with st.sidebar:
    # Saved Sessions
    st.header("Saved Sessions")
    saved = list_saved_sessions()
    if saved:
        labels = ["(select a session)"] + [s["label"] for s in saved]
        choice = st.selectbox("Load a previous session:", labels, key="session_picker")
        if choice != "(select a session)":
            idx = labels.index(choice) - 1
            if st.button("Load Session", key="load_session"):
                load_session(saved[idx])
                st.rerun()

            if st.button("Delete Session", key="delete_session"):
                saved[idx]["path"].unlink()
                st.rerun()

        st.caption(f"{len(saved)} saved session(s)")
    else:
        st.caption("No saved sessions yet. Run a query to auto-save.")

    st.markdown("---")

    st.header("API Integration Code")

    st.subheader("1. Initialize Client")
    st.code("""
from google import genai
client = genai.Client()
""", language="python")

    st.subheader("2. Create Interaction")
    st.code("""
stream = client.interactions.create(
    input="Your research query",
    agent="deep-research-preview-04-2026",
    background=True,
    stream=True,
    agent_config={
        "type": "deep-research",
        "thinking_summaries": "auto",
        "visualization": "auto",
    }
)
""", language="python")

    st.subheader("3. Process Stream")
    st.code("""
for event in stream:
  if event.event_type == "step.delta":
    d = event.delta
    if d.type == "text":
      if d.text.startswith("```json"):
        show_progress(d.text)
      else:
        report.append(d.text)
    elif d.type == "image":
      imgs.append(
        base64.b64decode(d.data))
    elif d.type == "text_annotation_delta":
      for a in d.annotations:
        sources.append(a)
""", language="python")


def format_report_html(markdown_text, sources):
    """Convert markdown report to styled HTML with citation handling."""
    import markdown as md_lib

    def replace_citation(match):
        nums = match.group(1)
        return f'<span class="cite-num">[{nums}]</span>'

    text = re.sub(r'\[cite:\s*([0-9,\s]+)\]', replace_citation, markdown_text)
    html = md_lib.markdown(text, extensions=['tables', 'fenced_code', 'nl2br'])
    return html


def generate_pdf(markdown_text, query, sources, images=None):
    """Generate a styled PDF from the markdown report."""
    from fpdf import FPDF
    import io
    import tempfile

    def sanitize(text):
        """Remove markdown formatting and non-latin-1 characters."""
        text = re.sub(r'\[cite:\s*[0-9,\s]+\]', '', text)
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        text = re.sub(r'`(.+?)`', r'\1', text)
        return text.encode('latin-1', errors='replace').decode('latin-1')

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(26, 115, 232)
    pdf.cell(0, 12, "Deep Research v2.0 Report", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # Query
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(100, 100, 100)
    q = sanitize(query[:120])
    pdf.cell(0, 6, f"Query: {q}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Divider
    pdf.set_draw_color(66, 133, 244)
    pdf.set_line_width(0.5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)

    # Body — group lines so tables can be rendered as blocks
    pdf.set_text_color(26, 26, 26)
    all_lines = sanitize(markdown_text).split('\n')

    def render_table(table_lines):
        """Render a group of markdown table rows as a proper PDF table."""
        rows = []
        for tl in table_lines:
            if re.match(r'^\|[\s:\-|]+\|$', tl.strip()):
                continue
            cells = [c.strip() for c in tl.split('|')]
            if cells and cells[0] == '':
                cells = cells[1:]
            if cells and cells[-1] == '':
                cells = cells[:-1]
            if cells:
                rows.append(cells)
        if not rows:
            return

        num_cols = max(len(r) for r in rows)
        for i in range(len(rows)):
            while len(rows[i]) < num_cols:
                rows[i].append('')

        usable = pdf.w - pdf.l_margin - pdf.r_margin
        col_w = usable / num_cols

        pdf.ln(2)
        for row_idx, row in enumerate(rows):
            is_header = (row_idx == 0)
            row_h = 6
            pdf.set_x(pdf.l_margin)

            if is_header:
                pdf.set_font("Helvetica", "B", 8)
                pdf.set_fill_color(66, 133, 244)
                pdf.set_text_color(255, 255, 255)
            else:
                pdf.set_font("Helvetica", "", 8)
                if row_idx % 2 == 0:
                    pdf.set_fill_color(245, 245, 250)
                else:
                    pdf.set_fill_color(255, 255, 255)
                pdf.set_text_color(26, 26, 26)

            pdf.set_draw_color(200, 200, 200)
            for cell_text in row:
                pdf.cell(col_w, row_h, cell_text[:50], border=1, fill=True)
            pdf.ln(row_h)

        pdf.set_text_color(26, 26, 26)
        pdf.ln(2)

    i = 0
    while i < len(all_lines):
        stripped = all_lines[i].strip()

        if not stripped:
            pdf.ln(3)
            i += 1
            continue

        if stripped.startswith('|'):
            table_block = []
            while i < len(all_lines) and all_lines[i].strip().startswith('|'):
                table_block.append(all_lines[i])
                i += 1
            try:
                render_table(table_block)
            except Exception:
                pdf.set_x(pdf.l_margin)
            continue

        pdf.set_x(pdf.l_margin)
        try:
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
                pdf.set_text_color(26, 26, 26)
                pdf.ln(1)
            elif stripped.startswith('### '):
                pdf.ln(2)
                pdf.set_font("Helvetica", "B", 11)
                pdf.set_text_color(51, 51, 51)
                pdf.multi_cell(0, 6, stripped[4:])
                pdf.set_text_color(26, 26, 26)
                pdf.ln(1)
            elif stripped.startswith(('* ', '- ')):
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(26, 26, 26)
                pdf.multi_cell(0, 5, f"  - {stripped[2:]}")
            else:
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(26, 26, 26)
                pdf.multi_cell(0, 5, stripped)
        except Exception:
            pdf.set_x(pdf.l_margin)

        i += 1

    # Visualizations section
    if images:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(26, 115, 232)
        pdf.cell(0, 10, "Visualizations", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

        for i, img_bytes in enumerate(images):
            try:
                # Write image bytes to a temp file (fpdf needs a file path or BytesIO)
                img_stream = io.BytesIO(img_bytes)
                # Calculate width to fit page (max 180mm with margins)
                pdf.set_x(pdf.l_margin)
                pdf.image(img_stream, x=pdf.l_margin, w=180)
                pdf.ln(4)
                pdf.set_font("Helvetica", "I", 8)
                pdf.set_text_color(100, 100, 100)
                pdf.cell(0, 4, f"Figure {i+1}", new_x="LMARGIN", new_y="NEXT", align="C")
                pdf.set_text_color(26, 26, 26)
                pdf.ln(6)
            except Exception:
                continue

    # Sources section
    if sources:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(26, 115, 232)
        pdf.cell(0, 10, "Sources", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(51, 51, 51)
        for i, src in enumerate(sources, 1):
            title = src.get("title", f"Source {i}")
            title = title.encode('latin-1', errors='replace').decode('latin-1')
            pdf.set_x(pdf.l_margin)
            try:
                pdf.multi_cell(0, 4, f"[{i}] {title}")
            except Exception:
                pdf.set_x(pdf.l_margin)
            pdf.ln(1)

    return bytes(pdf.output())


# Main demo area
col1, col2 = st.columns([3, 1])

with col1:
    st.header("Live Demo")

    st.info("**Model:** deep-research-preview-04-2026 (~80 autonomous searches)")
    model_id = "deep-research-preview-04-2026"

    query = st.text_area(
        "Enter Research Query:",
        placeholder="e.g., Research quantum computing trends in 2025",
        height=100
    )

    if st.button("Start Deep Research", type="primary", disabled=not query):
        client = genai.Client()
        start_time = time.time()

        status_placeholder = st.empty()
        progress_placeholder = st.empty()

        status_placeholder.warning("**Deep Research running...**")

        try:
            stream = client.interactions.create(
                input=query,
                agent=model_id,
                background=True,
                stream=True,
                agent_config={
                    "type": "deep-research",
                    "thinking_summaries": "auto",
                    "visualization": "auto",
                }
            )

            report_markdown_parts = []
            images = []
            sources = []
            progress_steps = []
            step_count = 0

            for event in stream:
                if event.event_type == "step.delta":
                    delta = event.delta
                    delta_type = delta.type

                    if delta_type == "text":
                        text = delta.text
                        if text.strip().startswith("```json"):
                            step_count += 1
                            try:
                                json_str = re.sub(r'^```json\s*', '', text.strip())
                                json_str = re.sub(r'\s*```$', '', json_str)
                                steps = json.loads(json_str)
                                if isinstance(steps, list):
                                    for step in steps:
                                        title = step.get("title", "")
                                        content = step.get("content", "")
                                        progress_steps.append(f"**{title}:** {content}")
                            except (json.JSONDecodeError, AttributeError):
                                progress_steps.append(f"Step {step_count}: Processing...")

                            elapsed = int(time.time() - start_time)
                            recent = progress_steps[-3:]
                            progress_text = "\n\n".join(recent)
                            progress_placeholder.info(
                                f"**Progress** | {step_count} updates | {elapsed}s elapsed\n\n{progress_text}"
                            )

                        elif text.strip() == "Generation complete.":
                            progress_placeholder.success("Report generation complete. Receiving content...")

                        else:
                            report_markdown_parts.append(text)

                    elif delta_type == "image":
                        if hasattr(delta, 'data') and delta.data:
                            try:
                                img_bytes = base64.b64decode(delta.data)
                                images.append(img_bytes)
                            except Exception:
                                pass

                    elif delta_type == "text_annotation_delta":
                        if hasattr(delta, 'annotations') and delta.annotations:
                            for ann in delta.annotations:
                                if hasattr(ann, 'url') and ann.url:
                                    title = getattr(ann, 'title', '') or ''
                                    title_clean = title.split('\n')[0] if title else ''
                                    sources.append({
                                        "title": title_clean,
                                        "url": ann.url,
                                    })

            # Deduplicate sources by URL
            seen_urls = set()
            unique_sources = []
            for s in sources:
                if s["url"] not in seen_urls:
                    seen_urls.add(s["url"])
                    unique_sources.append(s)

            st.session_state.final_report = "".join(report_markdown_parts).strip()
            st.session_state.report_images = images
            st.session_state.report_sources = unique_sources
            st.session_state.last_query = query
            st.session_state.elapsed = int(time.time() - start_time)

            # Auto-save session to disk
            save_session(
                query, model_id,
                st.session_state.final_report,
                unique_sources, images,
                st.session_state.elapsed,
            )

            status_placeholder.empty()
            progress_placeholder.empty()

        except Exception as e:
            st.error(f"Error: {str(e)}")
            st.stop()

    # Display results from session state
    if st.session_state.final_report:
        if st.session_state.elapsed:
            st.success(f"**Deep Research Complete!** ({st.session_state.elapsed}s)")
        else:
            st.success("**Session Loaded!**")

        # Export button
        images_b64 = [base64.b64encode(img).decode() for img in st.session_state.report_images]
        session_export = {
            "timestamp": datetime.now().isoformat(),
            "query": st.session_state.last_query,
            "model": model_id,
            "report": st.session_state.final_report,
            "sources": st.session_state.report_sources,
            "images_b64": images_b64,
        }

        st.download_button(
            label="Export Session (for demo replay)",
            data=json.dumps(session_export, indent=2),
            file_name=f"deep_research_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            key="dl_export"
        )

        st.header("Research Report")

        # Try to use python-markdown for proper HTML, fall back to st.markdown
        try:
            report_html = format_report_html(
                st.session_state.final_report,
                st.session_state.report_sources
            )
            st.markdown(
                f'<div class="report-container">{report_html}</div>',
                unsafe_allow_html=True
            )
        except ImportError:
            # Fallback: strip [cite: ...] and use st.markdown
            clean_report = re.sub(r'\[cite:\s*[0-9,\s]+\]', '', st.session_state.final_report)
            st.markdown(clean_report)

        # Display images
        if st.session_state.report_images:
            st.subheader("Visualizations")
            cols = st.columns(min(len(st.session_state.report_images), 3))
            for i, img_bytes in enumerate(st.session_state.report_images):
                with cols[i % len(cols)]:
                    st.image(img_bytes, caption=f"Figure {i+1}", use_container_width=True)

        # Sources section
        if st.session_state.report_sources:
            sources_html = '<div class="sources-container"><h3>Sources</h3>'
            for i, src in enumerate(st.session_state.report_sources, 1):
                title = src.get("title", f"Source {i}")
                url = src.get("url", "#")
                sources_html += f'<div class="source-item"><span class="cite-num">[{i}]</span> <a href="{url}" target="_blank"><span class="source-title">{title}</span></a></div>'
            sources_html += '</div>'
            st.markdown(sources_html, unsafe_allow_html=True)

        # Download buttons
        col_dl1, col_dl2, col_dl3 = st.columns(3)
        with col_dl1:
            pdf_bytes = generate_pdf(
                st.session_state.final_report,
                st.session_state.last_query,
                st.session_state.report_sources,
                st.session_state.report_images,
            )
            st.download_button(
                label="Download PDF",
                data=pdf_bytes,
                file_name="deep_research_report.pdf",
                mime="application/pdf",
                key="dl_pdf"
            )
        with col_dl2:
            st.download_button(
                label="Download Markdown",
                data=st.session_state.final_report,
                file_name="deep_research_report.md",
                mime="text/markdown",
                key="dl_md"
            )
        with col_dl3:
            st.download_button(
                label="Download JSON",
                data=json.dumps(session_export, indent=2),
                file_name="session_data.json",
                mime="application/json",
                key="dl_json"
            )

with col2:
    st.header("About")

    st.markdown("""
    ### Deep Research v2.0

    **Capabilities:**
    - Autonomous research planning
    - ~80 Google searches
    - Source reading & analysis
    - Fully cited reports
    - Auto-generated visualizations

    **Model:**
    - `deep-research-preview-04-2026`

    **API Event Types:**
    - `text` (JSON) - Progress
    - `text` (markdown) - Report
    - `image` - Visualizations
    - `text_annotation_delta` - Citations
    """)

    st.markdown("---")

    st.markdown("""
    ### Integration Steps

    1. **Install SDK:**
       `pip install google-genai`

    2. **Authenticate:**
       Set `GOOGLE_CLOUD_PROJECT`
       and `GOOGLE_CLOUD_LOCATION`

    3. **Create interaction:**
       `client.interactions.create()`
       with `stream=True`

    4. **Process events:**
       Handle text, image, and
       annotation deltas

    5. **Display results:**
       Render markdown + images
    """)

# Footer
st.markdown("---")
st.caption("Deep Research v2.0 Interactions API Demo | Google Cloud Vertex AI")
