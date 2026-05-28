"""
Purpose:
    Structured logging with PII masking for safe banking observability.

Flow:
    Modules call get_logger() and log dictionaries. Sensitive identifiers are
    masked before they are written to disk or console.

OOP note:
    PIIMasker is a class because it groups related masking rules and behavior.
    The rules are encapsulated so logging code does not need to know every regex.
"""

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any, Dict

from app.config import get_settings


class PIIMasker:
    """Masks account numbers, PAN-like IDs, Aadhaar-like IDs, emails, and phones."""

    # Each tuple is: (regex pattern, replacement text).
    # Keeping patterns in one list makes them easy to audit and extend.
    patterns = [
        (re.compile(r"\b\d{12}\b"), "****AADHAAR"),
        (re.compile(r"\b\d{9,18}\b"), "****ACCOUNT"),
        (re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "****PAN"),
        (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "****EMAIL"),
        (re.compile(r"\b(?:\+91[- ]?)?[6-9]\d{9}\b"), "****PHONE"),
    ]

    def mask(self, value: Any) -> Any:
        """Recursively mask sensitive values in strings, lists, and dictionaries."""

        # If value is a string, apply every regex replacement.
        if isinstance(value, str):
            masked = value
            for pattern, replacement in self.patterns:
                masked = pattern.sub(replacement, masked)
            return masked

        # If value is a dictionary, mask every value inside it.
        if isinstance(value, dict):
            return {key: self.mask(item) for key, item in value.items()}

        # If value is a list, mask every list item.
        if isinstance(value, list):
            return [self.mask(item) for item in value]

        # Numbers, booleans, and None do not need masking.
        return value


class JsonFormatter(logging.Formatter):
    """Converts log records to one JSON object per line for auditability."""

    masker = PIIMasker()

    def format(self, record: logging.LogRecord) -> str:
        """Convert one log event into a JSON string."""

        payload: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if hasattr(record, "extra"):
            payload.update(self.masker.mask(record.extra))
        if record.exc_info:
            payload["error"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=True)


def get_logger(name: str) -> logging.Logger:
    """Create or reuse a JSON logger configured for console and file output."""

    settings = get_settings()
    logger = logging.getLogger(name)
    logger.setLevel(settings.log_level)
    logger.propagate = False
    if logger.handlers:
        return logger

    # One formatter is shared by console and file handlers.
    formatter = JsonFormatter()
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(settings.logs_dir / "app.log", encoding="utf-8")
    file_handler.setFormatter(formatter)

    logger.addHandler(stream_handler)
    logger.addHandler(file_handler)
    return logger
