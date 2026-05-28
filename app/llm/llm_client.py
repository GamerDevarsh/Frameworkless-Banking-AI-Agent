"""
Purpose:
    LLM adapter with graceful local fallback and reasoning mode.

Flow:
    Response generator calls LLMClient.generate(). If OPENAI_API_KEY is present,
    the OpenAI SDK is used. Otherwise, a deterministic local response is returned
    so evaluation and demos still run without exposing credentials.

    The 'reasoning' parameter controls whether the LLM should just format tool
    output (reasoning=False) or actively synthesize and reason across sources
    (reasoning=True).

OOP note:
    LLMClient is a class because it hides provider-specific API details. If the
    project later moves from OpenAI to another provider, only this object changes.
"""

from typing import Dict, List

from app.config import get_settings
from app.llm.prompts import PROMPT_V3, PROMPT_V4


class LLMClient:
    """OpenAI-backed generation client with a safe fallback mode."""

    def __init__(self) -> None:
        # Load config once when the object is created.
        self.settings = get_settings()

        # self.client starts as None. None means "no OpenAI client available".
        self.client = None

        # Only create an OpenAI client when the user provided an API key.
        # This is why the app can run without a key.
        if self.settings.openai_api_key:
            from openai import OpenAI

            self.client = OpenAI(api_key=self.settings.openai_api_key, base_url=self.settings.openai_base_url)

    def generate(
        self,
        query: str,
        context: str,
        tool_result: Dict[str, object],
        preference: str,
        history: List[Dict[str, str]],
        reasoning: bool = False,
    ) -> str:
        """Generate the final user-facing answer.

        Beginner note:
            The 'reasoning' parameter is a boolean (True/False). When it is True,
            the LLM uses PROMPT_V4 which instructs it to synthesize across
            sources and use general knowledge. When False, it uses PROMPT_V3
            which instructs it to stick strictly to provided context.

            This is like telling the LLM: "just format this" (False) vs.
            "think about this and connect the dots" (True).
        """

        # If no OpenAI API key exists, use deterministic local fallback logic.
        if self.client is None:
            return self._fallback_answer(query, context, tool_result, preference, reasoning)

        # Feedback can influence answer length.
        length_rule = "Keep the answer under 80 words." if preference == "concise" else "Give useful detail without overexplaining."

        # Include recent memory so the LLM can understand conversation context.
        # We take only the last 3 turns to avoid exceeding the token limit.
        history_text = "\n".join([f"User: {h['user']}\nAssistant: {h['assistant']}" for h in history[-3:]])

        # Choose the system prompt based on reasoning mode.
        # PROMPT_V3 (formatting): "Use context only, be precise."
        # PROMPT_V4 (reasoning): "Synthesize, connect dots, use general knowledge."
        system_prompt = PROMPT_V4 if reasoning else PROMPT_V3

        # Build the user prompt from query, retrieved context, tool result, and
        # response preference. The system prompt is selected above.
        user_prompt = f"History:\n{history_text}\n\nQuestion: {query}\n\nContext:\n{context}\n\nTool result:\n{tool_result}\n\n{length_rule}"

        # OpenAI chat completion call. temperature=0.2 makes responses less
        # random, which is better for enterprise support.
        response = self.client.chat.completions.create(
            model=self.settings.openai_model,
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""

    def _fallback_answer(
        self,
        query: str,
        context: str,
        tool_result: Dict[str, object],
        preference: str,
        reasoning: bool = False,
    ) -> str:
        """Create a simple answer without calling OpenAI.

        Beginner note:
            This method runs when there is no OPENAI_API_KEY. It provides
            deterministic responses so the app still works for demos.

            When reasoning=True, we return more context (up to 1000 chars)
            instead of a short snippet, so the fallback answer is more helpful.
        """

        # EMI tool result has monthly_emi, so format a finance-style response.
        # This is the same for both formatting and reasoning mode.
        if tool_result.get("monthly_emi"):
            return (
                f"Illustrative EMI: INR {tool_result['monthly_emi']:,.2f} per month. "
                f"Total interest is about INR {tool_result['total_interest']:,.2f}. "
                "This is not a loan approval or final bank quote."
            )

        # Escalation tool result has status=escalated.
        if tool_result.get("status") == "escalated":
            return str(tool_result["message"])

        # RAG result has context. We return a snippet so the answer is grounded
        # even without an LLM.
        if context:
            prefix = "Based on the retrieved banking policy, "
            # In reasoning mode, return more context so the answer is richer.
            if reasoning:
                if preference == "concise":
                    return prefix + context[:500] + "..."
                return prefix + context[:1000] + "..."
            # In formatting mode, return shorter snippets.
            if preference == "concise":
                return prefix + context[:280] + "..."
            return prefix + context[:700] + "..."

        # Final fallback when there is not enough information.
        return "I do not have enough grounded policy context to answer confidently. Please consult a human banking advisor."
