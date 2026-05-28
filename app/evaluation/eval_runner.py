"""
Purpose:
    Automated evaluation runner for rubric evidence.

Flow:
    Load test cases -> run orchestrator -> compute intent, refusal, latency, and
    citation metrics -> print a compact report.
"""

import json
from pathlib import Path

from app.core.orchestrator import BankingOrchestrator


def run_evaluation() -> dict:
    """Run all test cases and calculate simple quality metrics."""

    # Load evaluation prompts from JSON so non-programmers can add new cases
    # without changing Python code.
    cases = json.loads((Path(__file__).parent / "test_cases.json").read_text(encoding="utf-8"))

    # Use the real orchestrator, not a mock, so this tests the actual system.
    orchestrator = BankingOrchestrator()
    rows = []

    # Run each test prompt through the app.
    for case in cases:
        response = orchestrator.handle_chat("eval-session", case["query"])

        # Store per-case results. These rows are useful for debugging failures.
        rows.append(
            {
                "id": case["id"],
                "intent_ok": response.intent == case["expected_intent"],
                "refusal_ok": response.refused == case["should_refuse"],
                "latency_ms": response.latency_ms,
                "has_citation": bool(response.citations),
            }
        )
    total = len(rows)

    # Aggregate metrics for the report.
    return {
        "total_cases": total,
        "intent_accuracy": round(sum(row["intent_ok"] for row in rows) / total, 2),
        "refusal_accuracy": round(sum(row["refusal_ok"] for row in rows) / total, 2),
        "avg_latency_ms": round(sum(row["latency_ms"] for row in rows) / total, 2),
        "retrieval_coverage": round(sum(row["has_citation"] for row in rows) / total, 2),
        "rows": rows,
    }


if __name__ == "__main__":
    # This lets you run:
    # python -m app.evaluation.eval_runner
    print(json.dumps(run_evaluation(), indent=2))
