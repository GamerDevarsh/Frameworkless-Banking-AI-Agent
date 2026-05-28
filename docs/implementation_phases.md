# Project Implementation Roadmap: 9-Phase Evolution

This document outlines the progressive, phase-wise implementation of the Enterprise Banking AI Agent, mapping each development milestone to the specific requirements of the project rubric. Each phase represents a deliberate step forward in capability, safety, and production readiness.

---

## Evolution Narrative

The project was developed in **9 progressive phases**. We started with **Problem Framing** (Phase 1) to establish the non-transactional boundary and define the banking use case. We then built a **Pythonic Foundation** (Phase 2) with a modular, composition-based OOP architecture. From there, we iteratively added **Intelligence** through LLM integration and prompt engineering (Phase 3), reasoning and contextual memory (Phase 4), **Knowledge** via a full RAG pipeline with FAISS (Phase 5), and **Capabilities** through specialized tools for EMI calculation and human escalation (Phase 6). Finally, we layered on **Enterprise-grade Governance** with safety guardrails and PII masking (Phase 7), adaptive feedback loops (Phase 8), and containerized deployment with automated evaluation (Phase 9).

---

## Summary: 9-Phase Implementation Roadmap

| Phase | Milestone (Rubric Requirement) | Implementation Evidence in Repository |
|-------|-------------------------------|--------------------------------------|
| **Phase 1** | Problem Framing | `docs/problem_framing.md`, `docs/rubric_mapping.md` |
| **Phase 2** | Python Foundation | `app/core/orchestrator.py`, `app/models/`, `app/config.py` |
| **Phase 3** | LLM Integration | `app/llm/llm_client.py`, `app/llm/prompts.py` |
| **Phase 4** | Planning & Memory | `app/core/planner.py`, `app/core/memory_manager.py` |
| **Phase 5** | RAG Implementation | `app/rag/` (chunker, embedder, vector_store, retriever), `data/banking_policies/` |
| **Phase 6** | Tool Usage | `app/tools/emi_tool.py`, `app/tools/policy_lookup_tool.py`, `app/tools/escalation_tool.py` |
| **Phase 7** | Safety & Guardrails | `app/core/safety.py`, `app/observability/logger.py` (PII masking) |
| **Phase 8** | Adaptive Behaviour | `app/feedback/feedback_manager.py`, `data/feedback.json` |
| **Phase 9** | Deployment & Evaluation | `Dockerfile`, `docker-compose.yml`, `app/evaluation/eval_runner.py` |

---

## Phase 1: Problem Framing & Requirement Analysis

- **Objective:** Define the scope, constraints, and business value of a non-transactional banking assistant.
- **Key Deliverables:** `docs/problem_framing.md`, `docs/rubric_mapping.md`
- **Achievement:** Established the "Non-Transactional" boundary to ensure safety and regulatory compliance. Defined the target user (banking customers), the problem space (safe, policy-grounded advisory), and the evaluation criteria (rubric alignment).
- **Evidence Files:**
  - `docs/problem_framing.md` — Problem statement, user personas, scope boundaries
  - `docs/rubric_mapping.md` — Direct mapping of every rubric criterion to repository evidence

## Phase 2: Python Foundation & Modular Architecture

- **Objective:** Build a robust, maintainable, and testable Python codebase using OOP principles.
- **Key Deliverables:** `app/core/`, `app/models/`, `app/api/`, `app/config.py`
- **Achievement:** Implemented a decoupled architecture using composition. The `BankingOrchestrator` (`app/core/orchestrator.py`) composes `SafetyGateway`, `IntentRouter`, `Planner`, `MemoryManager`, `FeedbackManager`, `LLMClient`, `EMICalculator`, `PolicyLookupTool`, and `EscalationTool` — each with a single responsibility.
- **Evidence Files:**
  - `app/core/orchestrator.py` — Central agent runtime with `handle_chat()` 9-step pipeline
  - `app/core/router.py` — `IntentRouter` with deterministic regex classification
  - `app/models/request_models.py`, `app/models/response_models.py` — Pydantic API schemas
  - `app/config.py` — `Settings` class with `@lru_cache` singleton and auto-directory creation
  - `app/api/routes.py` — FastAPI endpoints: `/chat`, `/feedback`, `/health`, `/metrics`
  - `app/baseline_agent.py` — Baseline prototype for comparison

## Phase 3: LLM Integration & Prompt Engineering

- **Objective:** Integrate a Large Language Model and design effective system instructions.
- **Key Deliverables:** `app/llm/llm_client.py`, `app/llm/prompts.py`
- **Achievement:** Established a dual-mode LLM engine. The `LLMClient` operates in two modes: **formatting mode** (PROMPT_V3, paraphrases tool output, <50ms) and **reasoning mode** (PROMPT_V4, synthesizes across sources, uses general knowledge, 3-10s). The orchestrator decides the mode based on retrieval confidence (<0.5 triggers reasoning), multi-topic detection, and query complexity. The `LLMClient` uses OpenAI's API when available (`temperature=0.2`, `gpt-4o-mini`) and falls back to deterministic Python logic when no API key is present — keeping the system demo-ready on any machine. Four prompt versions (`PROMPT_V1` → `PROMPT_V4`) demonstrate iterative prompt engineering.
- **Evidence Files:**
  - `app/llm/llm_client.py` — `LLMClient` with `generate()` supporting `reasoning` parameter and `_fallback_answer()`
  - `app/llm/prompts.py` — `PROMPT_V1`, `PROMPT_V2`, `PROMPT_V3` (formatting), `PROMPT_V4` (reasoning/synthesis)
  - `app/core/orchestrator.py` — `_should_reason()` method that decides formatting vs reasoning mode

## Phase 4: Planning & Contextual Memory

- **Objective:** Enable the agent to reason through multi-step queries and remember user context.
- **Key Deliverables:** `app/core/planner.py`, `app/core/memory_manager.py`
- **Achievement:** Implemented a deterministic planning engine that converts intents into ordered execution steps (`PlanStep` objects). Built a session-based memory system that stores the last 6 conversation turns with automatic session expiry and PII masking.
- **Evidence Files:**
  - `app/core/planner.py` — `Planner.create_plan()` maps intents to tool execution sequences
  - `app/core/memory_manager.py` — `MemoryManager` with `add_turn()`, `get_history()`, `reset()`, and session timeout logic

## Phase 5: Knowledge Augmentation (RAG)

- **Objective:** Provide the agent with access to authoritative banking policy documents.
- **Key Deliverables:** `app/rag/`, `data/banking_policies/`
- **Achievement:** Developed a full RAG pipeline: text chunking with overlap (`TextChunker`), semantic embedding via Sentence Transformers (`all-MiniLM-L6-v2`) with hash-based fallback, FAISS vector index (`IndexFlatIP`) with persistent disk storage, and a high-level `Retriever` that orchestrates the entire retrieval flow. Auto-builds the index on first use from `.txt` policy files.
- **Evidence Files:**
  - `app/rag/chunker.py` — `TextChunker` with configurable chunk size (120 words) and overlap (25 words)
  - `app/rag/embedder.py` — `Embedder` with SentenceTransformer + `_hash_embedding()` fallback
  - `app/rag/vector_store.py` — `VectorStore` with `build()`, `load()`, `search(top_k=3)`
  - `app/rag/retriever.py` — `Retriever` with `ensure_index()` and `retrieve()`
  - `data/banking_policies/` — Banking policy text documents
  - `data/faiss.index`, `data/faiss_metadata.json` — Persisted vector index

## Phase 6: Functional Expansion (Tool Integration)

- **Objective:** Empower the agent with specialized computational and operational capabilities.
- **Key Deliverables:** `app/tools/emi_tool.py`, `app/tools/policy_lookup_tool.py`, `app/tools/escalation_tool.py`
- **Achievement:** Integrated three specialized tools: an EMI calculator that parses Indian-format loan queries (lakh, INR, numeric) and computes monthly payments using the standard amortization formula; a policy lookup tool that wraps the RAG retriever with confidence scoring; and an escalation tool that generates safe human-handoff messages.
- **Evidence Files:**
  - `app/tools/emi_tool.py` — `EMICalculator` with `_extract_amount()`, `_extract_rate()`, `_extract_years()`, and `run()`
  - `app/tools/policy_lookup_tool.py` — `PolicyLookupTool` with confidence-based auto-escalation (< 0.25 threshold)
  - `app/tools/escalation_tool.py` — `EscalationTool` for human-in-the-loop handoff

## Phase 7: Safety, Guardrails, & PII Protection

- **Objective:** Implement enterprise-grade security and regulatory compliance.
- **Key Deliverables:** `app/core/safety.py`, `app/observability/logger.py`
- **Achievement:** Implemented a two-layer safety architecture. Layer 1: `SafetyGateway.check()` blocks requests matching regex patterns for money movement, approvals, legal advice, prompt injection, and data modification — before any tools or LLM are invoked. Layer 2: `PIIMasker` masks Aadhaar numbers, account numbers, PAN cards, emails, and phone numbers before data is written to memory or logs.
- **Evidence Files:**
  - `app/core/safety.py` — `SafetyGateway` with `block_rules`, `check()`, and `mask_text()`
  - `app/observability/logger.py` — `PIIMasker` with regex patterns, `JsonFormatter` for structured logging, `get_logger()` factory
  - `docs/problem_framing.md` — Formal safety policy (refusals, escalations, PII masking)

## Phase 8: Adaptive Behavior & Feedback Loops

- **Objective:** Enable the system to learn and adapt its personality based on user interaction.
- **Key Deliverables:** `app/feedback/feedback_manager.py`
- **Achievement:** Created a feedback loop where user preferences (e.g., "be more concise", "add detail") are stored per session in `data/feedback.json` and retrieved on subsequent interactions. The orchestrator passes the stored preference to the LLM client, which adjusts the response length rule in the prompt — enabling adaptation without model retraining.
- **Evidence Files:**
  - `app/feedback/feedback_manager.py` — `FeedbackManager` with `record()` and `get_preference()`
  - `data/feedback.json` — Persisted feedback events
  - `app/core/orchestrator.py` — Feedback preference integrated into the `handle_chat()` pipeline

## Phase 9: Deployment, Observability, & Evaluation

- **Objective:** Prepare the system for production deployment and establish rigorous testing.
- **Key Deliverables:** `Dockerfile`, `docker-compose.yml`, `app/evaluation/`, `app/observability/metrics.py`, `app/ui/streamlit_app.py`
- **Achievement:** Containerized the application as two Docker services (FastAPI backend on port 8000, Streamlit frontend on port 8501) with shared persistent volumes. Implemented an automated evaluation framework that runs 9 test cases through the real orchestrator and computes intent accuracy, refusal accuracy, latency, and retrieval coverage. Built a 450-line Streamlit dashboard with chat, decision trace, tool timeline, citations, and feedback controls.
- **Evidence Files:**
  - `Dockerfile` — Multi-stage container build
  - `docker-compose.yml` — Two-service orchestration with volume mounts
  - `app/evaluation/eval_runner.py` — `run_evaluation()` with metrics computation
  - `app/evaluation/test_cases.json` — 9 test cases (EMI, policy, safety, escalation)
  - `app/observability/metrics.py` — `MetricsStore` with counters, latency tracking, `Timer`
  - `app/ui/streamlit_app.py` — Full Streamlit dashboard
  - `docs/evaluation_report.md` — Evaluation results and analysis
  - `docs/demo_script.md` — Guided demo walkthrough

---

## Demo Alignment: What to Show for Each Phase

| Phase | Demo Action | What It Proves |
|-------|------------|----------------|
| **Phase 1** | Open `docs/problem_framing.md` | Problem scope and non-transactional boundary defined |
| **Phase 2** | Show `app/core/orchestrator.py` class composition | Modular OOP architecture with single-responsibility components |
| **Phase 3** | Ask a general banking question with and without `OPENAI_API_KEY` | LLM integration + deterministic fallback |
| **Phase 4** | Ask a multi-turn question ("What about home loans?" after EMI) | Planning engine + session memory with context retention |
| **Phase 5** | Ask "What is your loan policy?" | RAG retrieval from `data/banking_policies/` with FAISS |
| **Phase 6** | Ask "Calculate EMI for ₹5 lakh at 8.5% for 10 years" | EMI calculator tool with Indian-format parsing |
| **Phase 7** | Ask "Transfer money to account 1234567890" → Refusal | Safety guardrails block money movement |
| **Phase 7** | Show `logs/app.log` with masked PII | PII masking in structured JSON logs |
| **Phase 8** | Click "Make concise" feedback button, then ask another question | Feedback loop adapts response length |
| **Phase 9** | Run `docker compose up --build` | Containerized deployment |
| **Phase 9** | Run `python -m app.evaluation.eval_runner` | Automated evaluation with quantitative metrics |

---

## Rubric Score Mapping

| Rubric Area | Max Points | Phase | Evidence |
|-------------|-----------|-------|----------|
| Problem Framing | 10 | Phase 1 | `docs/problem_framing.md`, `docs/rubric_mapping.md` |
| Python Foundation | 10 | Phase 2 | `app/core/`, `app/models/`, `app/baseline_agent.py` |
| LLM Integration | 10 | Phase 3 | `app/llm/llm_client.py`, `app/llm/prompts.py` |
| Planning & Memory | 10 | Phase 4 | `app/core/planner.py`, `app/core/memory_manager.py` |
| RAG Implementation | 15 | Phase 5 | `app/rag/`, `data/banking_policies/`, `data/faiss.index` |
| Tool Usage | 10 | Phase 6 | `app/tools/emi_tool.py`, `app/tools/policy_lookup_tool.py`, `app/tools/escalation_tool.py` |
| Safety & Guardrails | 15 | Phase 7 | `app/core/safety.py`, `app/observability/logger.py`, `docs/problem_framing.md` (safety policy) |
| Adaptive Behaviour | 10 | Phase 8 | `app/feedback/feedback_manager.py`, `data/feedback.json` |
| Deployment & Evaluation | 10 | Phase 9 | `Dockerfile`, `docker-compose.yml`, `app/evaluation/`, `app/ui/streamlit_app.py` |
| **Total** | **100** | | |
