# Engineering Decisions

## Architecture

This project uses Track B: framework-free orchestration. It intentionally avoids LangChain, CrewAI, LangGraph, AutoGen, and autonomous agent frameworks.

```mermaid
flowchart TD
    A[User Query] --> B[Safety Gateway]
    B --> C[Intent Detection]
    C --> D[Planning Engine]
    D --> E[Tool Router]
    E --> F[EMI Tool]
    E --> G[Policy RAG Tool]
    E --> H[Escalation Tool]
    F --> I[Response Generator]
    G --> I
    H --> I
    I --> J[Memory Update]
    J --> K[Structured Logs and Metrics]
    K --> L[Final Response]
```

The professional design goal is deterministic control. Every step can be logged, tested, and explained to a banking reviewer.

## Why Framework-Free

The project implements routing, planning, tool execution, RAG, safety, memory, and adaptation directly in Python. This improves explainability, auditability, and debugging transparency in a regulated banking environment.

## Baseline Limitation

The baseline rule agent only matches broad words such as `loan` and `emi`. It cannot cite policy, remember context, calculate EMI, or enforce all safety rules.

## Prompt Comparison

| Prompt                 | Output Quality | Safety    | Hallucination Risk | Verdict  |
|---                     |---:            |---:       |---:                |---       |
| V1 Basic               | Medium         | Poor      | High               | Rejected |
| V2 Rules               | Good           | Good      | Medium             | Improved |
| V3 Enterprise Grounded | Excellent      | Excellent | Low                | Selected |

## Tool Selection

The router uses deterministic intent rules first because banking systems need predictable behavior. EMI, policy lookup, and escalation are explicit tools with trace output.

## Reasoning vs Formatting: Dual-Mode LLM

### The Problem
Initially the LLM was called on every query but only acted as a formatter — echoing tool output in slightly different words. This wasted API latency and token cost on queries where the tool already had the exact answer (like EMI calculations).

### The Solution: Conditional Reasoning
The orchestrator now decides whether the LLM should **format** or **reason** based on three signals:

| Signal | Formatting (reasoning=False) | Reasoning (reasoning=True) |
|--------|---------------------------|--------------------------|
| **Intent type** | `emi`, `escalation` | `general`, complex `policy` |
| **Retrieval confidence** | ≥ 0.5 (strong match) | < 0.5 (partial/weak match) |
| **Multi-topic detection** | Single topic | Multiple topics (detected by `_is_multi_topic()`) |

### Why 0.5 Threshold
At 0.4, partially relevant chunks (score 0.49) were formatted without synthesis — producing weak answers. At 0.6, even well-matched queries (score 0.65) unnecessarily triggered reasoning — adding 3-10s latency. The 0.5 threshold balances quality and efficiency.

### Multi-Topic Detection
The `_is_multi_topic()` method in `IntentRouter` detects queries spanning multiple banking topics by:
1. Looking for connector words: "and", "also", "both", "compare", "difference between"
2. Counting distinct banking topic keywords (home loan, savings, FD, credit card, KYC, etc.)
3. If 2+ topics detected, marks the query as `complex=True` → triggers reasoning mode

### System Prompt Design
- **PROMPT_V3 (formatting):** "Use context only, be precise, cite sources."
- **PROMPT_V4 (reasoning):** "Synthesize across sources, use general knowledge when context is weak, connect dots, explicitly state what is grounded vs. general guidance."

### Escalation Handling
When confidence drops below 0.15, the system clears all retrieved context and citations before calling the LLM. This prevents the LLM from hallucinating irrelevant policy chunks and ensures it returns only the clean escalation handoff message.

### Performance Impact
| Mode | Latency | Token Usage | When Used |
|------|---------|-------------|-----------|
| Formatting | <50ms | Low | EMI, escalation, strong RAG matches |
| Reasoning | 3-10s | Medium-High | Multi-topic, general, weak RAG matches |
