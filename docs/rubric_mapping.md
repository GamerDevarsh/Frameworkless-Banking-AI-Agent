# Rubric Mapping

This document maps the implementation to the capstone rubric so evaluators can quickly verify evidence.

| Rubric Criteria | Target Points | Evidence |
|---|---:|---|
| Problem Framing and Domain Understanding | 10 | `docs/problem_framing.md`, banking scenario, user workflow, constraints, assumptions, success metrics, edge cases |
| Python Foundations and Baseline Prototype | 5 | `app/baseline_agent.py`, modular package layout, typed functions, error handling, beginner comments |
| LLM Integration and Prompt Design | 15 | `app/llm/llm_client.py`, `app/llm/prompts.py`, `docs/prompt_comparison.md`, OpenAI SDK with fallback mode |
| Embeddings and Semantic Retrieval | 10 | `app/rag/`, FAISS index, sentence-transformers, citations, retrieval confidence |
| Tool-Using Agent Implementation | 15 | `app/tools/emi_tool.py`, `app/tools/policy_lookup_tool.py`, `app/tools/escalation_tool.py`, visible tool trace |
| Agent Architecture, Planning and Memory | 15 | `app/core/orchestrator.py`, `app/core/planner.py`, `app/core/router.py`, `app/core/memory_manager.py`, Track B custom runtime |
| Adaptive Behaviour and Feedback | 5 | `app/feedback/feedback_manager.py`, UI feedback buttons, concise/detailed preference adaptation |
| Deployment and Monitoring | 10 | FastAPI, Streamlit, Dockerfile, docker-compose, structured logs, metrics endpoint, latency capture |
| Safety, Evaluation and Governance | 15 | `app/core/safety.py`, `app/evaluation/`, `docs/problem_framing.md` (safety policy section), `docs/failure_analysis.md`, PII-safe logging |

## Track B Justification

This project intentionally avoids LangChain agents, CrewAI, LangGraph, AutoGen, and `initialize_agent()`. It uses libraries for infrastructure while implementing orchestration, planning, routing, memory, tool execution, safety, observability, and evaluation directly in Python.

That design demonstrates architectural ownership and makes the system easier to audit in a regulated banking environment.
