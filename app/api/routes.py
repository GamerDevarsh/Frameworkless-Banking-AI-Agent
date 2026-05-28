"""FastAPI routes for chat, feedback, health, and metrics.

Beginner note:
    FastAPI turns Python functions into HTTP API endpoints. For example,
    the chat() function below becomes POST /chat.
"""

from fastapi import APIRouter

from app.core.orchestrator import BankingOrchestrator
from app.feedback.feedback_manager import FeedbackManager
from app.models.request_models import ChatRequest, FeedbackRequest
from app.models.response_models import ChatResponse
from app.observability.metrics import metrics_store

# APIRouter groups related endpoints. app/main.py includes this router.
router = APIRouter()

# Create shared objects once. FastAPI reuses them for incoming requests.
orchestrator = BankingOrchestrator()
feedback_manager = FeedbackManager()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Main chat endpoint called by Streamlit."""

    return orchestrator.handle_chat(request.session_id, request.message)


@router.post("/feedback")
def feedback(request: FeedbackRequest) -> dict:
    """Save user feedback and response-style preference."""

    feedback_manager.record(request.session_id, request.rating, request.comment, request.preference)
    return {"status": "saved"}


@router.get("/health")
def health() -> dict:
    """Health endpoint used to check whether the backend is running."""

    return {"status": "ok", "service": "enterprise-banking-ai"}


@router.get("/metrics")
def metrics() -> dict:
    """Return current in-memory metrics."""

    return metrics_store.snapshot()
