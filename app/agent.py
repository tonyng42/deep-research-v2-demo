# Copyright 2026
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.

from google.adk.agents import LlmAgent, BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.apps import App
from google.adk.events import Event
from .deep_research_tool import deep_research_v2_streaming
from . import config  # Initialize authentication
from collections.abc import AsyncGenerator

# Deep Research agent that shows real-time streaming progress
class DeepResearchPreviewAgent(BaseAgent):
    """Executes Deep Research v2.0 Preview (faster) with progress updates."""

    def __init__(self):
        super().__init__(name="deep_research_preview")

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        # Get the research query from state or last message
        query = ctx.session.state.get("research_query", "")
        if not query:
            # Fallback: get last user message
            for event in reversed(ctx.session.events):
                if event.author == "user" and event.content and event.content.parts:
                    query = event.content.parts[0].text
                    break

        # Stream Deep Research progress
        async for event in deep_research_v2_streaming(query=query, model="preview"):
            yield event


class DeepResearchMaxAgent(BaseAgent):
    """Executes Deep Research v2.0 Max (comprehensive) with progress updates."""

    def __init__(self):
        super().__init__(name="deep_research_max")

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        # Get the research query
        query = ctx.session.state.get("research_query", "")
        if not query:
            for event in reversed(ctx.session.events):
                if event.author == "user" and event.content and event.content.parts:
                    query = event.content.parts[0].text
                    break

        # Stream Deep Research progress
        async for event in deep_research_v2_streaming(query=query, model="max"):
            yield event


# Main coordinator agent
research_agent = LlmAgent(
    name="research_coordinator",
    model="gemini-flash-latest",
    instruction="""
    You coordinate Google Deep Research v2.0 autonomous research.

    Workflow:
    1. When user asks a research question, store it in state["research_query"]
    2. Ask: "Choose a model: 'preview' (faster, ~80 searches, 5-15 min) or 'max' (comprehensive, ~160 searches, 15-30 min)?"
    3. Based on their choice:
       - If "preview" or similar: delegate to deep_research_preview
       - If "max" or similar: delegate to deep_research_max
    4. The Deep Research agent will show live progress updates

    Do NOT answer research questions yourself. Always delegate to the Deep Research agents.
    """,
    sub_agents=[
        DeepResearchPreviewAgent(),
        DeepResearchMaxAgent(),
    ],
)

app = App(root_agent=research_agent, name="app")
