# Deep Research v2.0 Demo Agent

A demo-ready agent showcasing **Google's Deep Research v2.0 API** integrated with the **Agent Development Kit (ADK)** framework.

## What is Deep Research v2.0?

Google's Deep Research v2.0 (released April 2026) is an autonomous AI research agent that:
- Executes **80-160 Google searches** automatically
- Reads, reasons, and synthesizes information
- Returns **fully cited reports** with markdown hyperlinks
- Runs in a **single API call** (no manual orchestration needed)

**Two models available:**
- `deep-research-preview-04-2026` - Fast version (~80 searches, 5-15 min)
- `deep-research-max-preview-04-2026` - Comprehensive version (~160 searches, 15-30 min)

## Quick Start

### Prerequisites
- Python 3.10+
- [uv](https://github.com/astral-sh/uv) package manager
- Google Cloud credentials with Vertex AI access

### Installation

```bash
cd deep-research-v2-demo

# Install dependencies
uv sync

# Authenticate with Google Cloud (if not already done)
gcloud auth application-default login
```

### Run the Playground

```bash
uv run adk web app --port 8501
```

Open `http://localhost:8501` in your browser.

## Demo Flow

### Example Query

In the playground, try:
```
Research quantum computing trends in 2025
```

### What Happens

1. **Agent asks for model preference:**
   - "preview" (faster) or "max" (comprehensive)?

2. **You choose a model**

3. **Deep Research v2.0 executes autonomously:**
   - Plans research strategy
   - Executes 80-160 web searches
   - Reads and analyzes sources
   - Synthesizes findings
   - Generates fully cited report

4. **Returns comprehensive report** with:
   - Markdown formatting
   - Hyperlinked citations
   - 80-160 sources
   - Charts/visualizations (when relevant)

**Time:** 5-30 minutes depending on model

## Customer Demo Talking Points

### Key Advantages

✅ **Single API Call** - No manual orchestration or multi-agent complexity  
✅ **Autonomous Research** - 80-160 searches executed automatically  
✅ **Fully Cited** - Every claim linked to authoritative sources  
✅ **Production Ready** - ADK integration for deployment, monitoring, observability  
✅ **Model Flexibility** - Choose speed (preview) or depth (max)

### Comparison to Custom Multi-Agent Approach

| Feature | Custom ADK Agent | Deep Research v2.0 |
|---------|------------------|-------------------|
| **Setup Complexity** | High (orchestrate planner → researcher → critic → composer) | Low (single API call) |
| **Search Queries** | Manual planning (~10-20 queries) | Autonomous (80-160 queries) |
| **Research Depth** | Limited by custom implementation | Google-scale autonomous research |
| **Citations** | Custom citation extraction | Native markdown hyperlinks |
| **Maintenance** | Maintain multi-agent workflow | Google-managed |

### Use Cases

- **Market Research** - Competitive analysis, industry trends
- **Due Diligence** - Company research, risk assessment
- **Academic Research** - Literature reviews, technical analysis
- **Strategic Planning** - Technology assessments, trend forecasting

## Project Structure

```
deep-research-v2-demo/
├── .env                          # Vertex AI credentials
├── pyproject.toml                # Dependencies
├── README.md                     # This file
└── app/
    ├── __init__.py
    ├── config.py                 # Authentication setup
    ├── deep_research_tool.py     # Interactions API wrapper
    └── agent.py                  # Main ADK agent
```

## Architecture

### How It Works

1. **User query** → ADK Orchestration Agent (Gemini Flash)
2. **Model selection** → User chooses "preview" or "max"
3. **Deep Research API call** → `client.interactions.create()`
4. **Polling** → Check status every 10 seconds
5. **Results** → Fully cited markdown report

### Key Design Decisions

- **Lightweight orchestration** - Gemini Flash only coordinates, Deep Research does research
- **Async polling** - Compatible with ADK's async agent execution
- **Model flexibility** - Runtime selection between preview/max
- **Minimal code** - ~150 lines total (easy to understand and demo)

## Testing

### Test Queries

**Fast test (preview model):**
```
Brief overview of AI safety regulations in 2025
```
Expected: ~80 searches, 5-15 min, comprehensive overview

**Comprehensive test (max model):**
```
Detailed analysis of the quantum computing market landscape
```
Expected: ~160 searches, 15-30 min, extremely detailed report

### Verification Checklist

- [ ] Model selection prompt appears
- [ ] Progress updates show during research
- [ ] Report includes 80-160 sources
- [ ] All citations are hyperlinked
- [ ] Markdown formatting renders correctly
- [ ] Charts/visualizations appear (when relevant)

## Deployment (Optional)

This demo can be deployed to Google Cloud using the same infrastructure as the full ADK agent:

```bash
# Using agents-cli (if available)
agents-cli deploy --deployment-target agent_runtime --no-confirm-project
```

## Troubleshooting

**Issue**: "Interaction API not found"  
**Solution**: Ensure `google-genai>=1.0.0` is installed: `uv sync`

**Issue**: Authentication errors  
**Solution**: Re-authenticate: `gcloud auth application-default login`

**Issue**: Deep Research takes too long  
**Solution**: Use "preview" model instead of "max" for faster results

**Issue**: Model not available  
**Solution**: Ensure you're using Vertex AI in a supported region (us-central1)

## Resources

- [Deep Research API Documentation](https://ai.google.dev/gemini-api/docs/interactions/deep-research)
- [Deep Research Preview Model](https://ai.google.dev/gemini-api/docs/models/deep-research-preview-04-2026)
- [Deep Research Max Model](https://ai.google.dev/gemini-api/docs/models/deep-research-max-preview-04-2026)
- [ADK Documentation](https://google.github.io/adk-docs/)

## License

Apache License 2.0
