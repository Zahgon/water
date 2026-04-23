__all__ = [
    "SchemaGuardrail",
]

"""
Schema validation guardrail.

Validates that LLM output matches an expected JSON schema or Pydantic model.
"""

import json
from typing import Any, Dict, Optional, Type

from pydantic import BaseModel

from water.guardrails.base import Guardrail, GuardrailResult


class SchemaGuardrail(Guardrail):
    """
    Validate output data against a Pydantic model or JSON schema.

    Args:
        schema: A Pydantic BaseModel class to validate against.
        strict: If True, disallow extra fields.
        response_key: Key in data dict containing the JSON to validate.
            If None, validates the entire data dict.
        action: What to do on failure.
    """

    name = "schema_guardrail"

    def __init__(
        self,
        schema: Type[BaseModel],
        strict: bool = False,
        response_key: Optional[str] = None,
        action: str = "block",
        name: Optional[str] = None,
    ):
        super().__init__(name=name, action=action)
        self.schema = schema
        self.strict = strict
        self.response_key = response_key

    def validate(self, data: Dict[str, Any], context: Optional[Any] = None) -> GuardrailResult:
        pass
