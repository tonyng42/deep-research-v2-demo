"""Test the full flow: call API, separate events, verify report is clean markdown"""

from google import genai
from pathlib import Path
from dotenv import load_dotenv
import json
import re
import base64

load_dotenv(dotenv_path=Path(__file__).parent / ".env")

client = genai.Client()

print("Starting Deep Research (simple query to keep it fast)...")

stream = client.interactions.create(
    input="What is 2+2? Explain briefly.",
    agent="deep-research-preview-04-2026",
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
                            progress_steps.append(f"{title}: {content}")
                except (json.JSONDecodeError, AttributeError):
                    progress_steps.append(f"Step {step_count}")

                print(f"  [PROGRESS] Update #{step_count}")

            elif text.strip() == "Generation complete.":
                print(f"  [STATUS] Generation complete.")

            else:
                report_markdown_parts.append(text)
                print(f"  [REPORT] Got {len(text)} chars of markdown")

        elif delta_type == "image":
            if hasattr(delta, 'data') and delta.data:
                try:
                    img_bytes = base64.b64decode(delta.data)
                    images.append(img_bytes)
                    print(f"  [IMAGE] Got {len(img_bytes)} bytes PNG")
                except Exception as e:
                    print(f"  [IMAGE] Decode error: {e}")

        elif delta_type == "text_annotation_delta":
            print(f"  [CITATION] Got annotation delta")

    else:
        print(f"  [EVENT] {event.event_type}")

final_report = "".join(report_markdown_parts).strip()

print(f"\n{'='*80}")
print(f"RESULTS:")
print(f"  Progress updates: {step_count}")
print(f"  Images: {len(images)}")
print(f"  Report length: {len(final_report)} chars")
print(f"\nFIRST 500 CHARS OF REPORT:")
print(final_report[:500])
print(f"\nLAST 200 CHARS OF REPORT:")
print(final_report[-200:])

# Verify: no JSON in the report
has_json = "```json" in final_report
has_generation_complete = "Generation complete." in final_report
print(f"\nContains ```json: {has_json}")
print(f"Contains 'Generation complete.': {has_generation_complete}")

if not has_json and not has_generation_complete and final_report.startswith("#"):
    print("\nVERDICT: CLEAN MARKDOWN REPORT")
else:
    print("\nVERDICT: STILL HAS ISSUES")
    if has_json:
        print("  - JSON blocks leaked into report")
    if has_generation_complete:
        print("  - Status message leaked into report")
    if not final_report.startswith("#"):
        print(f"  - Report starts with: {final_report[:50]}")
