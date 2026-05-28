"""
Purpose:
    Human-in-the-loop escalation tool for risky or ambiguous cases.

Flow:
    The orchestrator calls this tool when confidence is low or the user asks for
    human support. The tool returns a safe escalation note, not a transaction.

OOP note:
    EscalationTool is a class because it owns handoff-message behavior. This
    keeps escalation wording consistent across the API and Streamlit UI.
"""

from typing import Dict


class EscalationTool:
    """Creates safe handoff messages for a human banking advisor."""

    def run(self, reason: str) -> Dict[str, str]:
        """Return a structured escalation result.

        This does not send an email or create a real ticket. It only prepares a
        safe user-facing handoff message for the capstone demo.
        """

        return {
            "status": "escalated",
            "reason": reason,
            "message": (
                "This situation should be reviewed by a human banking advisor. "
                "Please contact your bank branch or official support channel with verified documents."
            ),
        }
