"""
Purpose:
    Classify user intent with deterministic routing rules.

Flow:
    Query text enters IntentRouter.detect_intent(). The result tells the planner
    whether to use EMI, policy retrieval, escalation, or a general answer.

OOP note:
    IntentRouter is a class because it owns routing rules. Later we can subclass
    it for an LLM router without changing orchestrator code; that is a practical
    use of polymorphism, even though this capstone keeps routing deterministic.
"""

import re
from dataclasses import dataclass


@dataclass
class IntentResult:
    """Stores the router's decision in a clean structure.

    Beginner note:
        @dataclass automatically creates an __init__ method for us. That means
        we can write IntentResult("emi", 0.92, "EMI keyword detected", False)
        without manually writing constructor code.

        The new 'complex' field helps the orchestrator decide whether to use
        the LLM in reasoning mode or formatting mode.
    """

    # intent is the label used by the planner: emi, policy, escalation, general.
    intent: str

    # confidence is a simple design score. It is not a machine-learning
    # probability; it helps the UI explain how strong the route is.
    confidence: float

    # reason is human-readable evidence for the decision.
    reason: str

    # complex is True when the query spans multiple topics or requires
    # synthesis. The orchestrator uses this to decide LLM reasoning mode.
    complex: bool = False


class IntentRouter:
    """Simple transparent intent detector suitable for audit review."""

    def detect_intent(self, query: str) -> IntentResult:
        """Classify the user query with simple regex rules.

        Beginner note:
            We use deterministic rules because banking systems should be
            predictable and easy to audit. An LLM router could be added later,
            but explicit rules are easier to explain for this Track B capstone.
        """

        # Lowercasing lets us match "EMI", "emi", and "Emi" the same way.
        text = query.lower()

        # EMI route: choose this when the user asks for monthly installment math.
        if re.search(r"\b(emi|monthly payment|installment|instalment)\b", text):
            return IntentResult("emi", 0.92, "EMI keyword detected")

        # Policy route: choose this for documents, fees, eligibility, KYC,
        # prepayment, and other banking-policy questions.
        if re.search(r"\b(document|documents|needed|eligibility|policy|fee|fees|charges|interest|foreclosure|prepayment|kyc)\b", text):
            # Check if the query mentions multiple topics. If so, mark it as
            # complex so the LLM will synthesize across sources.
            is_complex = self._is_multi_topic(text)
            return IntentResult("policy", 0.86, "Banking policy keyword detected", is_complex)

        # Escalation route: choose this when the user asks for human help or
        # mentions complaint/fraud/dispute language.
        if re.search(r"\b(complaint|fraud|dispute|urgent|escalate|human|manager)\b", text):
            return IntentResult("escalation", 0.88, "Escalation or risk keyword detected")

        # Fallback route: if nothing clearly matches, answer generally but safely.
        # General queries are often open-ended, so we mark them as complex to
        # encourage the LLM to reason rather than just echo retrieved text.
        return IntentResult("general", 0.62, "Default advisory route", True)

    def _is_multi_topic(self, text: str) -> bool:
        """Check if the query mentions multiple banking topics.

        Beginner note:
            This is a helper method. It is prefixed with _ to indicate it is
            meant for internal use within this class only. It is not part of
            the public interface.

            We look for connector words like "and", "also", "both", "difference"
            which suggest the user is asking about more than one thing.
        """

        # Connector words that suggest multiple topics.
        multi_topic_indicators = [
            " and ", " also ", " both ", " difference ", " compare ",
            " versus ", " vs ", " apart from ", " besides ",
        ]

        for indicator in multi_topic_indicators:
            if indicator in text:
                return True

        # Check if multiple banking topic keywords appear in the same query.
        # This catches queries like "home loan and KYC documents".
        topic_keywords = [
            r"\b(home.?loan|mortgage)\b",
            r"\b(savings.?account|deposit)\b",
            r"\b(fixed.?deposit|fd)\b",
            r"\b(personal.?loan)\b",
            r"\b(credit.?card)\b",
            r"\b(kyc|identity.?proof)\b",
            r"\b(nri|foreign)\b",
            r"\b(emi|installment)\b",
        ]

        matches = 0
        for pattern in topic_keywords:
            if re.search(pattern, text):
                matches += 1

        # If 2 or more distinct topics are mentioned, this is a multi-topic query.
        return matches >= 2
