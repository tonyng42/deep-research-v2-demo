"""Capture raw API output to understand the actual data structure"""

from google import genai
from pathlib import Path
from dotenv import load_dotenv
import json

load_dotenv(dotenv_path=Path(__file__).parent / ".env")

client = genai.Client()

print("Starting Deep Research...")

stream = client.interactions.create(
    input="What is Python programming language? Brief overview.",
    agent="deep-research-preview-04-2026",
    background=True,
    stream=True,
    agent_config={
        "type": "deep-research",
        "thinking_summaries": "auto",
        "visualization": "auto",
    }
)

for event in stream:
    print(f"\n{'='*80}")
    print(f"event_type: {event.event_type}")

    if not hasattr(event, 'delta') or event.delta is None:
        continue

    delta = event.delta
    print(f"delta type (API): {delta.type}")
    print(f"delta Python type: {type(delta)}")
    print(f"delta dir: {[a for a in dir(delta) if not a.startswith('_')]}")

    # Try to get model_dump to see all fields
    if hasattr(delta, 'model_dump'):
        dump = delta.model_dump()
        print(f"delta model_dump keys: {list(dump.keys())}")
        for k, v in dump.items():
            val_str = str(v)[:300] if v is not None else "None"
            print(f"  {k}: ({type(v).__name__}) {val_str}")

    # Also check for common attributes
    for attr in ['text', 'content', 'data', 'image', 'markdown', 'parts', 'report']:
        if hasattr(delta, attr):
            val = getattr(delta, attr)
            if val is not None:
                print(f"\n  delta.{attr} type: {type(val)}")
                print(f"  delta.{attr} value: {str(val)[:500]}")

print("\nDone!")
