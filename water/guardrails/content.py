__all__ = [
    "ContentFilter",
]

"""
Content filtering guardrails.

Blocks or flags PII patterns, prompt injection attempts, and profanity.
"""

import re
from typing import Any, Dict, List, Optional

from water.guardrails.base import Guardrail, GuardrailResult


# Common PII patterns
_PII_PATTERNS = {
    "email": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
    "phone": re.compile(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"),
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "credit_card": re.compile(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b"),
}

# Common prompt injection patterns
_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?prior\s+(instructions|context)", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+(a|an)\s+", re.IGNORECASE),
    re.compile(r"system\s*:\s*", re.IGNORECASE),
    re.compile(r"<\s*system\s*>", re.IGNORECASE),
]


class ContentFilter(Guardrail):
    """
    Filter content for PII, prompt injection, and profanity.

    Args:
        block_pii: Block messages containing PII patterns.
        block_injection: Block prompt injection attempts.
        block_profanity: Block profanity (requires custom word list).
        pii_types: Which PII types to check (default: all).
        profanity_words: Custom list of blocked words.
        action: What to do on failure ("block", "warn", "retry", "fallback").
    """

    name = "content_filter"

    def __init__(
        self,
        block_pii: bool = False,
        block_injection: bool = False,
        block_profanity: bool = False,
        pii_types: Optional[List[str]] = None,
        profanity_words: Optional[List[str]] = None,
        action: str = "block",
        name: Optional[str] = None,
    ):
        super().__init__(name=name, action=action)
        self.block_pii = block_pii
        self.block_injection = block_injection
        self.block_profanity = block_profanity
        self.pii_types = pii_types
        self.profanity_words = [w.lower() for w in (profanity_words or [])]

    def validate(self, data: Dict[str, Any], context: Optional[Any] = None) -> GuardrailResult:
        pass

    def _extract_text(self, data: Dict[str, Any]) -> str:
        """Extract all text content from data dict."""
        pass

    def _check_pii(self, text: str) -> List[str]:
        """Check for PII patterns. Returns list of types found."""
        pass

    def _check_injection(self, text: str) -> bool:
        """Check for prompt injection patterns."""
        pass

    def _check_profanity(self, text: str) -> List[str]:
        """Check for profanity words."""
        pass
