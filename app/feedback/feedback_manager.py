"""
Purpose:
    Store user feedback and adapt response style.

Flow:
    /feedback saves thumbs up/down and optional preference. The orchestrator
    reads the latest preference and asks the response generator for concise or
    detailed answers.

OOP note:
    FeedbackManager is a class because file loading, saving, and preference
    lookup belong together. It hides file-format details from the rest of the app.
"""

import json
from datetime import datetime, timezone
from typing import Dict, List, Optional

from app.config import get_settings


class FeedbackManager:
    """Tiny JSON-backed feedback store for capstone adaptation evidence."""

    def __init__(self) -> None:
        # Feedback is stored in data/feedback.json. This keeps the demo simple
        # and visible to the evaluator.
        self.path = get_settings().feedback_path
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def _load(self) -> List[Dict[str, str]]:
        """Read all feedback rows from JSON."""

        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self, rows: List[Dict[str, str]]) -> None:
        """Write all feedback rows back to JSON."""

        self.path.write_text(json.dumps(rows, indent=2), encoding="utf-8")

    def record(self, session_id: str, rating: str, comment: Optional[str], preference: Optional[str]) -> None:
        """Append one feedback event."""

        rows = self._load()
        rows.append(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "session_id": session_id,
                "rating": rating,
                "comment": comment or "",
                "preference": preference or "",
            }
        )
        self._save(rows)

    def get_preference(self, session_id: str) -> str:
        """Return the latest response-style preference for a session."""

        rows = [row for row in self._load() if row.get("session_id") == session_id and row.get("preference")]
        if not rows:
            return "balanced"
        return rows[-1]["preference"]
