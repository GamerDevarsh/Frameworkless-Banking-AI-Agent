"""
Purpose:
    Policy lookup tool that exposes RAG retrieval to the custom router.

Flow:
    Query -> Retriever.retrieve() -> citations + confidence.

OOP note:
    PolicyLookupTool is a class because tools share a common "run" style. This
    makes the router simple and mirrors framework tool calling without using a
    framework agent.
"""

from typing import Dict

from app.rag.retriever import Retriever


class PolicyLookupTool:
    """Retrieves policy context and calculates a simple confidence score."""

    def __init__(self) -> None:
        # The tool owns a Retriever object. This is composition again: the tool
        # delegates retrieval details to the RAG layer.
        self.retriever = Retriever()

    def run(self, query: str) -> Dict[str, object]:
        """Run retrieval and return citations plus confidence."""

        results = self.retriever.retrieve(query)

        # If retrieval returns nothing, the orchestrator can choose uncertainty
        # or escalation instead of hallucinating.
        if not results:
            return {"ok": False, "confidence": 0.0, "citations": [], "message": "No policy documents were found."}

        # The first result is the best match. We use its score as a simple
        # confidence signal for the UI and evaluation.
        top_score = float(results[0]["score"])
        confidence = max(0.0, min(1.0, round(top_score, 2)))
        return {"ok": confidence >= 0.25, "confidence": confidence, "citations": results}
