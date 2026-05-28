"""
Purpose:
    Convert intent into an explicit execution plan.

Flow:
    Intent -> list of PlanStep objects -> ToolRouter executes each step.

OOP note:
    Planner is a class because planning is a separate responsibility from
    execution. PlanStep is a small data object; using it makes plans readable,
    testable, and easy to show in the Streamlit trace panel.
"""

from dataclasses import dataclass
from typing import List

from app.core.router import IntentResult


@dataclass
class PlanStep:
    """One step in the execution plan.

    A plan step is intentionally simple:
        name: label for humans and logs
        tool_name: which tool the orchestrator should call
        description: why this step exists
    """

    name: str
    tool_name: str
    description: str


class Planner:
    """Creates deterministic plans for banking advisory tasks."""

    def create_plan(self, intent: IntentResult) -> List[PlanStep]:
        """Convert an intent into ordered steps.

        Beginner note:
            The planner does not execute anything. It only decides the recipe.
            The orchestrator reads this recipe and runs the tools.
        """

        # EMI questions need extraction/calculation first, then explanation.
        if intent.intent == "emi":
            return [
                PlanStep("extract_loan_details", "emi_calculator", "Extract principal, rate, and tenure from query."),
                PlanStep("explain_result", "response_generator", "Explain EMI as an illustration, not approval."),
            ]

        # Policy questions need retrieval first, then a grounded answer.
        if intent.intent == "policy":
            return [
                PlanStep("retrieve_policy", "policy_lookup", "Retrieve grounded policy chunks from FAISS."),
                PlanStep("generate_grounded_answer", "response_generator", "Answer using citations and uncertainty rules."),
            ]

        # Escalation questions go directly to the escalation tool.
        if intent.intent == "escalation":
            return [PlanStep("create_escalation", "escalation", "Prepare a safe handoff to a human advisor.")]

        # General questions still try retrieval, but with more uncertainty.
        return [
            PlanStep("retrieve_general_context", "policy_lookup", "Look for helpful banking context."),
            PlanStep("generate_advisory_answer", "response_generator", "Answer safely with boundaries."),
        ]
