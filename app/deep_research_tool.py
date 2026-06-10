# Copyright 2026
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.

"""
ADK tool that wraps the Deep Research v2.0 Interactions API.
Uses streaming to collect progress, then returns comprehensive summary.
"""

from google import genai
from google.adk.events import Event
from google.genai import types as genai_types
import logging
import asyncio
from typing import Literal, AsyncGenerator

logger = logging.getLogger(__name__)

async def deep_research_v2_streaming(
    query: str,
    model: Literal["preview", "max"] = "preview"
) -> AsyncGenerator[Event, None]:
    """
    Execute Deep Research v2.0 with real-time progress events.

    This is an ADK-compatible generator that yields Event objects with progress updates.
    """
    client = genai.Client()

    model_id = (
        "deep-research-preview-04-2026" if model == "preview"
        else "deep-research-max-preview-04-2026"
    )

    # Yield initial status
    yield Event(
        author="deep_research_v2",
        content=genai_types.Content(parts=[genai_types.Part(
            text=f"Starting Deep Research v2.0 ({model} mode)...\n\nThis will take 5-30 minutes. Progress updates will appear below.\n"
        )])
    )

    try:
        # Create streaming interaction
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

        report_text = []
        thought_count = 0
        last_update_count = 0

        # Process streaming events
        for event in stream:
            if event.event_type == "step.delta":
                if event.delta.type == "text":
                    # Accumulate report text
                    report_text.append(event.delta.text)

                elif event.delta.type == "thought":
                    # Send progress update to user every thought
                    thought_count += 1
                    thought_text = event.delta.text

                    yield Event(
                        author="deep_research_v2",
                        content=genai_types.Content(parts=[genai_types.Part(
                            text=f"[Step {thought_count}] {thought_text}\n"
                        )])
                    )

                    # Also update every 5 thoughts with summary
                    if thought_count % 5 == 0:
                        yield Event(
                            author="deep_research_v2",
                            content=genai_types.Content(parts=[genai_types.Part(
                                text=f"\n_Progress: {thought_count} research steps completed..._\n\n"
                            )])
                        )

                    logger.info(f"Thought #{thought_count}: {thought_text}")

        # Combine final report
        final_report = "".join(report_text)

        # Yield completion message
        yield Event(
            author="deep_research_v2",
            content=genai_types.Content(parts=[genai_types.Part(
                text=f"\n\n## Research Complete!\n\n**Total Steps:** {thought_count}\n**Report Length:** {len(final_report):,} characters\n\n---\n\n"
            )])
        )

        # Yield the final report
        yield Event(
            author="deep_research_v2",
            content=genai_types.Content(parts=[genai_types.Part(text=final_report)])
        )

        logger.info(f"Deep Research completed. Thoughts: {thought_count}, Report: {len(final_report)} chars")

    except Exception as e:
        error_msg = f"Deep Research error: {str(e)}"
        logger.error(error_msg)
        yield Event(
            author="deep_research_v2",
            content=genai_types.Content(parts=[genai_types.Part(text=f"ERROR: {error_msg}")])
        )
