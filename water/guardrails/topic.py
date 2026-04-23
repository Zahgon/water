"""
Topic guardrail.

Keeps agents on-topic by checking content against allowed/blocked topics
using keyword matching.
"""

import re
from typing import Any, Dict, List, Optional

from water.guardrails.base import Guardrail, GuardrailResult


class TopicGuardrail(Guardrail):
    """
    Keep agents on-topic with keyword/pattern matching.

    Args:
        allowed_topics: List of allowed topic keywords. If set, content must
            match at least one.
        blocked_topics: List of blocked topic keywords. Content matching any
            is rejected.
        case_sensitive: Whether matching is case-sensitive.
        action: What to do on failure.
    """

    name = "topic_guardrail"

    def __init__(
        self,
        allowed_topics: Optional[List[str]] = None,
        blocked_topics: Optional[List[str]] = None,
        case_sensitive: bool = False,
        action: str = "block",
        name: Optional[str] = None,
    ):
        super().__init__(name=name, action=action)
        self.allowed_topics = allowed_topics or []
        self.blocked_topics = blocked_topics or []
        self.case_sensitive = case_sensitive

    def validate(self, data: Dict[str, Any], context: Optional[Any] = None) -> GuardrailResult:
        pass

    @staticmethod
    def _extract_text(data: Dict[str, Any]) -> str:
        """Extract all text from a data dict."""
        pass
