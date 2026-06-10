"""Capture full report + annotations to see what needs styling"""

from google import genai
from pathlib import Path
from dotenv import load_dotenv
import json
import re
import base64

load_dotenv(dotenv_path=Path(__file__).parent / ".env")

client = genai.Client()
print("Running Deep Research...")

stream = client.interactions.create(
    input="What is Python? Brief overview.",
    agent="deep-research-preview-04-2026",
    background=True,
    stream=True,
    agent_config={
        "type": "deep-research",
        "thinking_summaries": "auto",
        "visualization": "auto",
    }
)

report_parts = []
annotations = []

for event in stream:
    if event.event_type == "step.delta":
        delta = event.delta
        if delta.type == "text":
            text = delta.text
            if not text.strip().startswith("```json") and text.strip() != "Generation complete.":
                report_parts.append(text)
        elif delta.type == "text_annotation_delta":
            if hasattr(delta, 'annotations') and delta.annotations:
                for ann in delta.annotations:
                    dump = ann.model_dump() if hasattr(ann, 'model_dump') else str(ann)
                    annotations.append(dump)

report = "".join(report_parts).strip()

# Save full report
with open(Path(__file__).parent / "sample_report.md", "w", encoding="utf-8") as f:
    f.write(report)

# Save annotations
with open(Path(__file__).parent / "sample_annotations.json", "w", encoding="utf-8") as f:
    json.dump(annotations, f, indent=2, default=str)

print(f"Report: {len(report)} chars -> sample_report.md")
print(f"Annotations: {len(annotations)} -> sample_annotations.json")
print(f"\nFirst 1000 chars:\n{report[:1000]}")
