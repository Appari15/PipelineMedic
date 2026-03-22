# PipelineMedic

> An AI-powered observability system that diagnoses data pipeline failures and predicts change impact—built with local LLMs.

![Docker](https://img.shields.io/badge/Docker-Ready-2496ed?logo=docker)
![Python](https://img.shields.io/badge/Python-3.11-3776ab?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-1.38-red?logo=streamlit)

## The Problem

Data pipelines fail silently. When they do, engineers spend hours:
- Tracing lineage across upstream/downstream dependencies
- Guessing which schema change broke the transformation
- Manually assessing blast radius before deployments

## What I Built

An intelligent observability system that:

1. **Diagnoses failures automatically** — Takes an incident, analyzes lineage, and identifies root cause using AI
2. **Predicts change impact** — Simulates schema changes before deployment and scores risk
3. **Works offline** — Uses local LLM (no API keys, no data leaves your machine)

## Technical Highlights

| Challenge | Solution |
|-----------|----------|
| Dependency conflicts (LangGraph + LangChain) | Removed redundant dependencies |
| External service failures | Built mock fallbacks for OpenMetadata |
| Long-running AI inference | Async processing with real-time progress |
| Mixed data types (strings vs dicts) | Robust type handling in lineage traversal |

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit UI (:8501)                     │
│   [Incident Diagnosis]  [Change Risk]  [Asset Catalog]       │
├─────────────────────────────────────────────────────────────┤
│                      FastAPI (:8000)                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              LangGraph Agent (Mistral)                │   │
│  │  fetch_context → diagnose → blast_radius → fix        │   │
│  └──────────────────────────────────────────────────────┘   │
│           │                    │                            │
│    [Lineage Service]    [Incident Service]                   │
├─────────────────────────────────────────────────────────────┤
│                    Ollama (Local LLM)                        │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

```bash
# Clone and start
git clone https://github.com/YOUR_USERNAME/PipelineMedic.git
cd PipelineMedic
docker compose up -d

# Pull the AI model (~4GB)
docker exec pipelinemedic-ollama ollama pull mistral

# Verify it's working
curl http://localhost:8000/health

# Open the dashboard
open http://localhost:8501
```

## Key Features

### 🔍 Incident Diagnosis
- AI-powered root cause analysis using local Mistral model
- Blast radius estimation (which downstream assets are affected)
- Automatic fix recommendations
- Status update drafts for incident management

### ⚡ Change Risk Assessment
- Score risk before schema changes (0.0 = safe, 1.0 = dangerous)
- Identify which downstream models will break
- Support for: column drops, type changes, model removals

### 📊 Asset Catalog
- Track all data assets (tables, models, pipelines)
- View lineage (upstream dependencies, downstream consumers)
- See recent incidents per asset

## Tech Stack

| Layer | Technology |
|-------|------------|
| UI | Streamlit (real-time dashboard) |
| Backend | FastAPI (async REST API) |
| AI Agent | LangGraph (state-machine orchestration) |
| LLM | Ollama + Mistral 7B (local, private) |
| Container | Docker Compose |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | System health check |
| `GET` | `/api/v1/incidents` | List all incidents |
| `GET` | `/api/v1/incidents/{id}` | Incident details |
| `POST` | `/api/v1/diagnose` | Run AI diagnosis |
| `GET` | `/api/v1/diagnose/{run_id}` | Poll diagnosis result |
| `POST` | `/api/v1/replay` | Assess change risk |
| `GET` | `/api/v1/replay/{run_id}` | Poll risk assessment |
| `GET` | `/api/v1/assets` | List data assets |

## Project Structure

```
PipelineMedic/
├── apps/
│   ├── api/              # FastAPI backend
│   │   ├── routes/      # REST endpoints
│   │   ├── services/    # Business logic
│   │   └── schemas/     # Pydantic models
│   └── ui/
│       └── Home.py      # Streamlit dashboard
├── agents/
│   ├── graph.py         # LangGraph workflow
│   ├── nodes/           # Agent nodes
│   └── state.py         # State definitions
├── data/
│   ├── incidents/       # Sample incidents
│   └── logs/            # Sample log data
├── infra/
│   ├── api/Dockerfile
│   └── streamlit/Dockerfile
├── docker-compose.yml
└── README.md
```

## License

MIT
