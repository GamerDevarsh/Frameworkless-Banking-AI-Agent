"""
Purpose:
    The custom framework-free agent runtime.

Flow:
    User Query -> Safety Gateway -> Intent Detection -> Planning Engine -> Tool
    Router -> Tool Execution/Retrieval -> Response Generator -> Memory Update ->
    Observability Logging -> Final Response.

OOP note:
    BankingOrchestrator is the central class because it coordinates many objects
    without mixing their responsibilities. This is composition: the orchestrator
    has a SafetyGateway, Planner, tools, memory, feedback, and LLM client.
"""

from typing import Any, Dict, List

from app.core.memory_manager import MemoryManager
from app.core.planner import Planner
from app.core.router import IntentRouter
from app.core.safety import SafetyGateway
from app.feedback.feedback_manager import FeedbackManager
from app.llm.llm_client import LLMClient
from app.models.response_models import ChatResponse, Citation
from app.observability.logger import get_logger
from app.observability.metrics import Timer, metrics_store
from app.tools.emi_tool import EMICalculator
from app.tools.escalation_tool import EscalationTool
from app.tools.policy_lookup_tool import PolicyLookupTool


class BankingOrchestrator:
    """Coordinates a deterministic, auditable banking advisory workflow.

    Beginner OOP explanation:
        A class is like a blueprint. An object is a real instance created from
        that blueprint. When FastAPI imports the routes, it creates one
        BankingOrchestrator object. That object owns smaller objects such as the
        SafetyGateway, IntentRouter, Planner, tools, memory manager, and LLM
        client.

        This is called composition: instead of making one giant function, we
        compose the system from smaller objects. Each object has one clear job.
    """

    def __init__(self) -> None:
        # __init__ is a special Python method. It runs automatically when we
        # create a BankingOrchestrator object.
        #
        # self means "this current object". For example, self.safety stores the
        # SafetyGateway object inside this BankingOrchestrator object.
        self.logger = get_logger(__name__)

        # These are the core "AI runtime" components. We built them ourselves
        # for Track B instead of using LangChain/CrewAI orchestration.
        self.safety = SafetyGateway()
        self.router = IntentRouter()
        self.planner = Planner()
        self.memory = MemoryManager()
        self.feedback = FeedbackManager()
        self.llm = LLMClient()

        # These are tools. A tool is just a Python object with a run() method.
        # The orchestrator decides which tool to call based on the plan.
        self.emi_tool = EMICalculator()
        self.policy_tool = PolicyLookupTool()
        self.escalation_tool = EscalationTool()

    def handle_chat(self, session_id: str, message: str) -> ChatResponse:
        """Process one user message from start to finish.

        Args:
            session_id: Identifies one user's conversation. Memory and feedback
                are stored by session_id.
            message: The user's latest question.

        Returns:
            ChatResponse: A structured response object containing answer,
                intent, confidence, citations, tool trace, latency, and safety
                details.
        """

        # Start a timer immediately so we can report latency. In production AI
        # systems, latency is an important monitoring metric.
        timer = Timer()

        # tool_trace is a list of dictionaries. We append each tool call here so
        # the UI can show exactly what happened. This is useful for debugging and
        # for your capstone evidence.
        tool_trace: List[Dict[str, Any]] = []

        # Step 1: Safety first. We check unsafe requests before routing, tools,
        # RAG, or LLM calls. This prevents the system from doing unnecessary work
        # on requests it must refuse.
        safety = self.safety.check(message)
        if not safety.allowed:
            # If blocked, we record refusal metrics and return immediately.
            # This is called an early return.
            metrics_store.increment("refusals")
            latency = timer.elapsed_ms()
            metrics_store.record_latency(latency)
            self.logger.info("request_refused", extra={"extra": {"session_id": session_id, "reason": safety.reason, "query": message}})
            return ChatResponse(
                answer=safety.response or "I cannot help with that request.",
                intent="refusal",
                confidence=1.0,
                refused=True,
                latency_ms=latency,
                safety_reason=safety.reason,
                tool_trace=[{"stage": "safety_gateway", "decision": "blocked", "reason": safety.reason}],
            )

        # Step 2: Intent detection. The router labels the request as emi,
        # policy, escalation, or general. This is deterministic and auditable.
        intent = self.router.detect_intent(message)

        # Step 3: Planning. The planner converts the intent into one or more
        # steps. Example: policy intent -> retrieve policy -> generate answer.
        plan = self.planner.create_plan(intent)

        # Step 4: Memory and feedback. We load previous conversation turns and
        # preferred answer style before generating the final response.
        history = self.memory.get_history(session_id)
        preference = self.feedback.get_preference(session_id)

        # These variables will be filled while tools run.
        tool_result: Dict[str, Any] = {}
        citations: List[Citation] = []
        context = ""
        escalated = False

        # Step 5: Tool execution. This loop is our custom "tool router".
        # Each PlanStep has a tool_name. We match that name to the correct Python
        # object and call its run() method.
        for step in plan:
            if step.tool_name == "emi_calculator":
                # EMI questions use a deterministic calculator, not an LLM. This
                # avoids hallucinating math.
                tool_result = self.emi_tool.run(message)
                metrics_store.increment("tool_emi")
            elif step.tool_name == "policy_lookup":
                # Policy questions use RAG: retrieve relevant document chunks
                # from FAISS, then pass those chunks as context to the answer
                # generator.
                tool_result = self.policy_tool.run(message)
                metrics_store.increment("tool_policy_lookup")

                # Convert raw dictionaries into Citation Pydantic models. This
                # gives the API a clean, validated response shape.
                citations = [
                    Citation(source=str(row["source"]), text=str(row["text"]), score=float(row["score"]))
                    for row in tool_result.get("citations", [])
                ]
                context = "\n\n".join([c.text for c in citations])

                # If retrieval is weak, we mark the answer as escalated. Banking
                # systems should admit uncertainty instead of pretending.
                if float(tool_result.get("confidence", 0.0)) < 0.25:
                    escalation = self.escalation_tool.run("Low retrieval confidence")
                    tool_result["escalation"] = escalation
                    escalated = True
            elif step.tool_name == "escalation":
                # Escalation creates a safe handoff message. It does not perform
                # a transaction or contact a real human.
                tool_result = self.escalation_tool.run(intent.reason)
                escalated = True
                metrics_store.increment("tool_escalation")

            # Store a trace item after each step so the UI can explain what the
            # system did.
            tool_trace.append({"step": step.name, "tool": step.tool_name, "description": step.description, "result": tool_result})

        # Step 6: Decide whether the LLM should reason or just format.
        # This is a new step that makes the LLM do meaningful work when needed.
        reasoning = self._should_reason(intent, tool_result, context)

        # If the system decided to escalate (low confidence or high risk), clear
        # the context and citations so the LLM does not synthesize irrelevant
        # retrieved chunks. The LLM should only return the escalation handoff.
        if escalated:
            context = ""
            citations = []
            # Also remove citations from tool_result so the LLM prompt does not
            # include irrelevant text that confused the retriever.
            tool_result = {"status": "escalated", "message": tool_result.get("escalation", {}).get("message", "")}

        # Step 7: Response generation. If OPENAI_API_KEY exists, LLMClient calls
        # OpenAI. If not, it uses deterministic fallback answers so the app still
        # runs for demos. The 'reasoning' flag tells the LLM how to behave.
        answer = self.llm.generate(message, context, tool_result, preference, history, reasoning)

        # Prefer tool confidence when available; otherwise use router confidence.
        confidence = float(tool_result.get("confidence", intent.confidence)) if tool_result else intent.confidence

        # Step 8: Save safe memory. The MemoryManager masks sensitive data before
        # storing conversation turns.
        self.memory.add_turn(session_id, message, answer, intent.intent)

        # Step 9: Observability. Record latency and write structured logs.
        latency = timer.elapsed_ms()
        metrics_store.record_latency(latency)
        self.logger.info(
            "request_completed",
            extra={"extra": {"session_id": session_id, "intent": intent.intent, "latency_ms": latency, "tool_trace": tool_trace, "query": message, "reasoning": reasoning}},
        )

        # Step 10: Return a typed response object. FastAPI automatically converts
        # this Pydantic object to JSON for the frontend.
        return ChatResponse(
            answer=answer,
            intent=intent.intent,
            confidence=round(confidence, 2),
            escalated=escalated,
            citations=citations,
            tool_trace=tool_trace,
            latency_ms=latency,
        )

    def _should_reason(self, intent, tool_result: Dict[str, Any], context: str) -> bool:
        """Decide whether the LLM should use reasoning mode.

        Beginner note:
            This is a helper method. It returns True or False based on simple
            rules. The orchestrator uses this to decide which prompt to send
            to the LLM.

            Think of it like this:
            - If the tool already has a complete answer (like EMI math), just
              format it (reasoning=False).
            - If retrieval is weak or the query is complex, let the LLM think
              and synthesize (reasoning=True).

        Args:
            intent: The IntentResult from the router.
            tool_result: The output from the tool that was called.
            context: The text retrieved from FAISS (RAG).

        Returns:
            True if the LLM should reason, False if it should just format.
        """

        # EMI queries have exact numbers from the calculator. No reasoning needed.
        if intent.intent == "emi":
            return False

        # Escalation queries have a fixed handoff message. No reasoning needed.
        if intent.intent == "escalation":
            return False

        # If the router flagged this as a complex/multi-topic query, enable
        # reasoning so the LLM can synthesize across sources.
        if getattr(intent, "complex", False):
            return True

        # If retrieval confidence is low (< 0.5), the LLM should reason beyond
        # the retrieved context and use general knowledge. A score below 0.5
        # means the chunks are only partially relevant, so formatting alone
        # would produce a weak answer.
        tool_confidence = float(tool_result.get("confidence", 0.0))
        if tool_confidence < 0.5:
            return True

        # If there is no context at all, let the LLM reason with general knowledge.
        if not context:
            return True

        # Default: the tool has a good answer with decent confidence. Just format.
        return False
