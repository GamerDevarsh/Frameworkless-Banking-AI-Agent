"""
Baseline prototype for Phase 2 evidence.

This intentionally simple agent proves why rules alone are insufficient:
it has no retrieval, no memory, no confidence score, and weak safety coverage.
"""


def baseline_reply(query: str) -> str:
    text = query.lower()
    if "loan" in text:
        return "We offer different loans. Please contact the bank for details."
    if "emi" in text:
        return "EMI depends on amount, interest rate, and tenure."
    return "I can help with general banking questions."
