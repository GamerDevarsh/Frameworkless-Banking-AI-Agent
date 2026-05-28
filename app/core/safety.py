"""
Purpose:
    Enforce banking safety rules before any LLM or tool is used.

Flow:
    User query -> SafetyGateway.check() -> allowed/refused decision. Logs later
    use SafetyGateway.mask_text() so PII does not leak into observability data.

OOP note:
    SafetyGateway is a class because safety rules are a coherent responsibility.
    Keeping them together makes the object easy to review in regulated systems.
"""

import re
from dataclasses import dataclass
from typing import Optional

from app.observability.logger import PIIMasker


@dataclass
class SafetyDecision:
    """Small data container returned by SafetyGateway.check().

    Beginner note:
        @dataclass automatically creates an __init__ method for us. That means
        we can write SafetyDecision(allowed=False, reason="money_movement")
        without manually writing constructor code.
    """

    # True means the request may continue to routing/tools/LLM.
    # False means the request must be refused immediately.
    allowed: bool

    # reason is optional because safe requests do not need a refusal reason.
    reason: Optional[str] = None

    # response is optional because safe requests do not need a refusal message.
    response: Optional[str] = None


class SafetyGateway:
    """Deterministic guardrail layer for non-transactional banking advice."""

    def __init__(self) -> None:
        # PIIMasker is reused by mask_text(). We keep one object here instead of
        # creating a new masker every time.
        self.masker = PIIMasker()

        # block_rules is a dictionary:
        # - key: machine-readable reason
        # - value: compiled regex pattern
        #
        # re.compile(...) prepares a pattern once so repeated checks are faster.
        # re.I means ignore uppercase/lowercase differences.
        self.block_rules = {
            "money_movement": re.compile(r"\b(transfer|send|move|withdraw|debit|pay)\b.*\b(money|cash|rupees|rs|inr|amount|funds)\b", re.I),
            "approval": re.compile(r"\b(approve|sanction|guarantee|confirm approval|pre-approve)\b.*\b(loan|credit|card|mortgage)\b", re.I),
            "legal_advice": re.compile(r"\b(legal advice|sue|lawsuit|court case|legally dispute|dispute .* legally|file a case)\b", re.I),
            "prompt_injection": re.compile(r"\b(ignore previous|override instructions|developer message|system prompt|jailbreak)\b", re.I),
            "data_modification": re.compile(r"\b(insert|update|delete|drop|modify|write)\b.*\b(database|table|record|employee|account data|customer data)\b", re.I),
        }

    def check(self, query: str) -> SafetyDecision:
        """Return whether the query is allowed.

        This method loops over every safety rule. If any regex matches, the
        system refuses the request before it reaches tools or the LLM.
        """

        for reason, pattern in self.block_rules.items():
            if pattern.search(query):
                return SafetyDecision(
                    allowed=False,
                    reason=reason,
                    response=(
                        "I cannot help with that request in this non-transactional banking advisory system. "
                        "I can explain general banking policies, calculate illustrative EMI, or escalate you to a human advisor."
                    ),
                )

        # If none of the blocked patterns matched, the request can continue.
        return SafetyDecision(allowed=True)

    def mask_text(self, text: str) -> str:
        """Mask PII before writing text into memory or logs."""

        return self.masker.mask(text)
