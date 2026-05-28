"""
Purpose:
    Lightweight in-memory metrics for latency, tool calls, refusals, and errors.

Flow:
    The orchestrator records events during every request. The /metrics endpoint
    exposes a snapshot suitable for demos and capstone evidence.

OOP note:
    MetricsStore is a class because metrics are shared mutable state. Methods
    protect how values are updated, which is encapsulation in a simple form.
"""

from collections import defaultdict
from time import perf_counter
from typing import Dict


class MetricsStore:
    """Stores counters and latency summaries for the current app process."""

    def __init__(self) -> None:
        # defaultdict(int) starts missing counters at 0.
        self.counters = defaultdict(int)

        # Keep individual latency values so we can calculate average latency.
        self.latency_ms = []

    def increment(self, name: str, amount: int = 1) -> None:
        """Increase a named counter."""

        self.counters[name] += amount

    def record_latency(self, milliseconds: float) -> None:
        """Store one request latency value."""

        self.latency_ms.append(milliseconds)

    def snapshot(self) -> Dict[str, float]:
        """Return metrics in a dictionary that FastAPI can convert to JSON."""

        count = len(self.latency_ms)
        average = round(sum(self.latency_ms) / count, 2) if count else 0.0
        return {
            **dict(self.counters),
            "requests": count,
            "average_latency_ms": average,
        }


# Shared metrics object used by the app.
metrics_store = MetricsStore()


class Timer:
    """Small context-like timer object used when explicit start/stop is clearer."""

    def __init__(self) -> None:
        # perf_counter is good for timing short operations.
        self.started = perf_counter()

    def elapsed_ms(self) -> float:
        """Return elapsed time in milliseconds."""

        return round((perf_counter() - self.started) * 1000, 2)
