# Enterprise Banking AI Agent

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-✓-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-✓-FF4B4B?logo=streamlit)](https://streamlit.io/)
[![Docker](https://img.shields.io/badge/Docker-✓-2496ED?logo=docker)](https://www.docker.com/)

A **framework-free** (no LangChain/LlamaIndex) banking advisory AI — built entirely from scratch with custom Python orchestration, safety guardrails, RAG, tool routing, memory, and feedback-driven adaptation.

> Built as a Track B capstone: full custom runtime, zero third-party agent frameworks.

---

## Architecture

```
User → Safety Gate → Intent Router → Planner → Tool Router
                                                  ├── EMI Calculator (tool)
                                                  ├── RAG Retriever (tool)
                                                  └── Escalation Handler (tool)
                                                          ↓
                                LLM Format V3 (high confidence) / LLM Reason V4 (low/multi)
                                                          ↓
                                                    Memory Manager
                                                          ↓
                                              Logging + Metrics
```

**Why framework-free?** Every component — routing, planning, memory, safety, feedback — is handwritten Python. This demonstrates deep understanding of how AI agents work under the hood, rather than API call patterns to frameworks.

---

## Key Capabilities

| Capability | Implementation | For Learners |
|---|---|---|
| **Custom Agent Runtime** | Hand-rolled intent router + planner + tool orchestrator | [`app/core/`](app/core/) — full agent core explained step-by-step |
| **RAG Pipeline** | FAISS vector search + custom chunker + reranker | [`app/rag/`](app/rag/) — retrieval from scratch |
| **Safety Guardrails** | Input validation, topic blocking, PII masking, prompt injection defense | [`app/core/safety.py`](app/core/safety.py) — 6-layer safety |
| **Tool System** | EMI calculator, policy lookup, escalation — all registered via a custom tool interface | [`app/tools/`](app/tools/) — extendable tool framework |
| **Memory** | Short-term conversation + long-term user preference persistence | [`app/core/memory_manager.py`](app/core/memory_manager.py) |
| **Feedback Loop** | Thumbs up/down → persistence → periodic adaptation | [`app/feedback/`](app/feedback/) |
| **Observability** | Structured JSON logging, latency metrics, confidence tracking | [`app/observability/`](app/observability/) |
| **Evaluation** | Automated test suite with rubric-aligned scoring | [`app/evaluation/`](app/evaluation/) + [`docs/evaluation_report.md`](docs/evaluation_report.md) |
| **Fallback Mode** | Runs fully deterministically without any API key — great for demos | Graceful degradation, no black-box dependencies |

---

## Quick Start

```bash
# 1. Setup
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # optional — works without API key

# 2. Run backend
uvicorn app.main:app --reload --port 8000

# 3. Run UI (separate terminal)
streamlit run app/ui/streamlit_app.py
```

Or with Docker:
```bash
docker compose up --build
```

---

## Project Structure

```
├── app/
│   ├── core/               # Custom agent runtime (heart of the project)
│   │   ├── intent_router.py
│   │   ├── planner.py
│   │   ├── memory_manager.py
│   │   ├── safety.py       # 6-layer guardrails
│   │   └── …               # Completely framework-free
│   ├── rag/                # FAISS + custom chunking + retrieval
│   ├── tools/              # EMI calculator, policy lookup, escalation
│   ├── llm/                # Prompt templates + LLM gateway
│   ├── feedback/           # User feedback collection + adaptation
│   ├── evaluation/         # Automated evaluation runner
│   ├── observability/      # Logging, metrics, tracing
│   ├── api/                # FastAPI routes
│   └── ui/                 # Streamlit chat interface
├── docs/                   # ⭐ Learner-friendly documentation
│   ├── beginner_oop_walkthrough.md   # OOP concepts explained from scratch
│   ├── engineering_decisions.md      # Why each decision was made
│   ├── problem_framing.md
│   ├── evaluation_report.md
│   └── ...
├── data/                   # Banking policies, FAISS index
├── Dockerfile / docker-compose.yml
└── requirements.txt
```

---

## For Learners

This repo is designed to be a **teaching resource** for anyone learning AI agent development:

- [`docs/beginner_oop_walkthrough.md`](docs/beginner_oop_walkthrough.md) — OOP concepts explained from the ground up using this project as example
- [`docs/engineering_decisions.md`](docs/engineering_decisions.md) — Why framework-free? Why FAISS over Chroma? Why this architecture?
- All source code in [`app/`](app/) is heavily commented explaining the *why* not just the *what*
- Every component is built from scratch — no hidden framework magic

---

## Safety

The assistant **refuses** to execute: money movement, approvals, legal advice, credit decisions, or any unsafe banking action. It also:
- Masks PII before logging
- Blocks prompt injection and jailbreak attempts
- Escalates uncertain requests to human operators
- Provides confidence scores with every response

---

## What Makes This Portfolio-Worthy

| Differentiator | Detail |
|---|---|
| **Zero agent frameworks** | Pure Python — proves you understand AI architecture, not just API wrappers |
| **Production-grade** | Docker, logging, metrics, error handling, graceful degradation |
| **Safety-first** | 6-layer guardrails with PII masking — critical for enterprise AI |
| **Learner-focused** | Commented code + beginner docs — shows teaching ability |
| **Full evaluation** | Automated test suite + rubric-mapped report |
