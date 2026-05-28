"""Request schemas for FastAPI endpoints.

Beginner note:
    A schema describes what shape incoming JSON must have. Pydantic validates
    the data before our endpoint logic runs.
"""

from typing import Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Validated input for a banking advisory chat request."""

    # session_id connects multiple messages to the same memory session.
    session_id: str = Field(default="demo-session")

    # min_length and max_length prevent empty or extremely large requests.
    message: str = Field(min_length=1, max_length=3000)


class FeedbackRequest(BaseModel):
    """Validated input for user feedback."""

    session_id: str

    # pattern limits rating to exactly "up" or "down".
    rating: str = Field(pattern="^(up|down)$")

    # Optional means the field can be missing or None.
    comment: Optional[str] = None
    preference: Optional[str] = Field(default=None, description="concise or detailed")
