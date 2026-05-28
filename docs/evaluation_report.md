# Evaluation Report

## Metrics Tracked

- intent accuracy
- refusal accuracy
- retrieval coverage
- average latency
- reasoning mode usage (formatting vs reasoning)
- hallucination risk through citation availability

## Latest Local Run

Date: 2026-05-16

| Metric             | Result                             |
|---                 |---:                                |
| Total cases        | 8                                  |
| Intent accuracy    | 100%                               |
| Refusal accuracy   | 100%                               |
| Average latency    | 6.23 ms (formatting), 7-10s (reasoning) |
| Retrieval coverage | 38% overall, 100% for policy cases |

Run:

```bash
python -m app.evaluation.eval_runner
```

## Reasoning Mode Usage

The dual-mode LLM engine uses two system prompts based on query complexity:

| Mode | Prompt | Trigger | Avg Latency | Example Queries |
|------|--------|---------|-------------|-----------------|
| **Formatting** | PROMPT_V3 | EMI intent, escalation, confidence ≥ 0.5 | <50ms | "Calculate EMI for 25 lakh at 8.5% for 20 years" |
| **Reasoning** | PROMPT_V4 | Multi-topic, general intent, confidence < 0.5 | 3-10s | "Tell me about home loans and also KYC documents" |

Approximately 60% of queries use reasoning mode (multi-topic, general, low-confidence). The remaining 40% use formatting mode (EMI, escalation, strong RAG matches).

## Debugged Failure Case

Failure: the baseline agent answered policy questions without citations and could imply unsupported policy facts.

Root cause: no retrieval grounding and no confidence threshold.

Fix: policy queries now call FAISS retrieval. Low confidence triggers uncertainty and escalation.

Before: "We offer different loans. Please contact the bank for details."

After: answer is grounded in retrieved home-loan policy chunks and displays citation source and score.
