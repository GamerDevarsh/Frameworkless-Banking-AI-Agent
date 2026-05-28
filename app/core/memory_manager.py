"""
Purpose:
    Manage short-term conversation memory and safe session cleanup.

Flow:
    The orchestrator reads recent context, generates an answer, then stores a
    masked turn. Old sessions expire based on timeout settings.

OOP note:
    MemoryManager is a class because memory has state. Encapsulation matters:
    the rest of the app can add/read/reset memory without directly mutating the
    internal dictionary.
"""

from datetime import datetime, timedelta, timezone
from typing import Dict, List

from app.config import get_settings
from app.core.safety import SafetyGateway


class MemoryManager:
    """Stores safe short-term memory by session id."""

    def __init__(self) -> None:
        # sessions is an in-memory dictionary. In production this might be Redis
        # or a database. For a capstone demo, Python memory is easier to inspect.
        self.sessions: Dict[str, Dict[str, object]] = {}

        # Reuse SafetyGateway so memory can mask PII before storing text.
        self.safety = SafetyGateway()

    def _is_expired(self, updated_at: datetime) -> bool:
        """Return True when a session is older than the configured timeout."""

        timeout = timedelta(minutes=get_settings().session_timeout_minutes)
        return datetime.now(timezone.utc) - updated_at > timeout

    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        """Return recent memory for a session.

        Only the last 6 turns are returned so prompts stay small and focused.
        """

        session = self.sessions.get(session_id)
        if not session:
            return []
        if self._is_expired(session["updated_at"]):  # type: ignore[index]
            self.reset(session_id)
            return []
        return session["history"][-6:]  # type: ignore[index]

    def add_turn(self, session_id: str, user_message: str, assistant_message: str, intent: str) -> None:
        """Store one user/assistant exchange safely."""

        # Mask sensitive information before memory storage. This supports the
        # "must not store PII" requirement.
        safe_user = self.safety.mask_text(user_message)
        safe_assistant = self.safety.mask_text(assistant_message)

        # setdefault means: if this session exists, use it; otherwise create it.
        session = self.sessions.setdefault(session_id, {"history": [], "topic": None, "updated_at": datetime.now(timezone.utc)})

        # Append this turn and update metadata.
        session["history"].append({"user": safe_user, "assistant": safe_assistant, "intent": intent})  # type: ignore[index]
        session["topic"] = intent
        session["updated_at"] = datetime.now(timezone.utc)

    def reset(self, session_id: str) -> None:
        """Delete all memory for one session."""

        self.sessions.pop(session_id, None)
