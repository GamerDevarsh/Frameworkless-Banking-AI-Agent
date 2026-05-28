"""Response schemas returned by the API and UI.

Beginner note:
    Response models make API output predictable. FastAPI converts these Pydantic
    objects into JSON automatically.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class Citation(BaseModel):
    """One retrieved policy snippet shown as evidence."""

    # source is the filename where the text came from.
    source: str

    # text is the actual retrieved policy chunk.
    text: str

    # score is similarity/confidence from retrieval.
    score: float


class ChatResponse(BaseModel):
    """Full response returned by /chat."""

    answer: str
    intent: str
    confidence: float
    refused: bool = False
    escalated: bool = False
    citations: List[Citation] = []
    tool_trace: List[Dict[str, Any]] = []
    latency_ms: float
    safety_reason: Optional[str] = None
