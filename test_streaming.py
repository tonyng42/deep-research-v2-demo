"""Test Deep Research streaming to see what events we actually get"""

from google import genai
import os
from pathlib import Path
from dotenv import load_dotenv
import time

# Load env
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

client = genai.Client()

print("Starting Deep Research stream test...")
print("Query: 'What is 2+2?'")
print("-" * 80)

start_time = time.time()

stream = client.interactions.create(
    input="What is 2+2?",
    agent="deep-research-preview-04-2026",
    background=True,
    stream=True,
    agent_config={
        "type": "deep-research",
        "thinking_summaries": "auto",
        "visualization": "auto",
    }
)

thought_count = 0
text_count = 0
other_events = []

for event in stream:
    elapsed = time.time() - start_time

    print(f"\n[{elapsed:.1f}s] Event type: {event.event_type}")

    if event.event_type == "step.delta":
        if hasattr(event, 'delta'):
            print(f"  Delta type: {event.delta.type}")

            if event.delta.type == "thought":
                thought_count += 1
                print(f"  THOUGHT #{thought_count}: {event.delta.text[:100]}")

            elif event.delta.type == "text":
                text_count += 1
                print(f"  TEXT #{text_count}: {type(event.delta.text)}")
                print(f"  Content preview: {str(event.delta.text)[:200]}")
        else:
            print(f"  No delta attribute")
    else:
        other_events.append(event.event_type)

print("\n" + "=" * 80)
print(f"SUMMARY:")
print(f"  Total thoughts: {thought_count}")
print(f"  Total text chunks: {text_count}")
print(f"  Other events: {other_events}")
print(f"  Total time: {time.time() - start_time:.1f}s")
