"""
Testing utilities for the Water framework.

Provides MockTask and FlowTestRunner to simplify unit testing of flows.
"""

from typing import Any, Callable, Dict, List, Optional, Type

from pydantic import BaseModel

from water.core.task import Task


class _GenericInput(BaseModel):
    """Default input schema for MockTask when none is provided."""
    data: Dict[str, Any] = {}


class _GenericOutput(BaseModel):
    """Default output schema for MockTask when none is provided."""
    data: Dict[str, Any] = {}


class MockTask(Task):
    """
    A test double for Task that records calls and returns canned responses.

    Use ``return_value`` for a fixed response, or ``side_effect`` for dynamic
    behaviour (callable) or to simulate errors (Exception subclass/instance).
    """

    def __init__(
        self,
        id: str,
        return_value: Optional[Dict[str, Any]] = None,
        side_effect: Any = None,
        input_schema: Optional[Type[BaseModel]] = None,
        output_schema: Optional[Type[BaseModel]] = None,
    ) -> None:
        self.id = id
        self.description = f"MockTask {id}"
        self.input_schema = input_schema if input_schema is not None else _GenericInput
        self.output_schema = output_schema if output_schema is not None else _GenericOutput
        self.retry_count = 0
        self.retry_delay = 0
        self.retry_backoff = 1
        self.timeout = None
        self.validate_schema = False
        self.rate_limit = None
        self.cache = None
        self.circuit_breaker = None

        self._return_value = return_value
        self._side_effect = side_effect

        # Tracking state
        self.call_count: int = 0
        self.calls: List[Dict[str, Any]] = []
        self.last_call: Optional[Dict[str, Any]] = None

        # Assign the execute callable
        self.execute = self._execute

    def _execute(self, params: Dict[str, Any], context: Any = None) -> Dict[str, Any]:
        """Record the call and return the configured response."""
        pass

    # -- Assertion helpers --------------------------------------------------

    def reset(self) -> None:
        """Clear all tracking state."""
        pass

    def assert_called(self) -> None:
        """Raise ``AssertionError`` if the task was never called."""
        pass

    def assert_called_with(self, expected_data: Dict[str, Any]) -> None:
        """Raise ``AssertionError`` if the last call's input_data differs."""
        pass

    def assert_call_count(self, n: int) -> None:
        """Raise ``AssertionError`` if the call count does not match ``n``."""
        pass


class FlowTestRunner:
    """
    Convenience wrapper for running a Flow in tests and making assertions.

    Usage::

        runner = FlowTestRunner(my_flow)
        await runner.run({"key": "value"})
        runner.assert_completed()
        runner.assert_result_contains("key")
    """

    def __init__(self, flow: Any) -> None:
        self._flow = flow
        self._result: Optional[Dict[str, Any]] = None
        self._error: Optional[Exception] = None

    @property
    def result(self) -> Optional[Dict[str, Any]]:
        """The result of the last ``run`` invocation, or ``None``."""
        pass

    @property
    def error(self) -> Optional[Exception]:
        """The error from the last ``run`` invocation, or ``None``."""
        return self._error

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run the wrapped flow and capture the result or error."""
        self._result = None
        self._error = None
        try:
            self._result = await self._flow.run(input_data)
            return self._result
        except Exception as exc:
            self._error = exc
            raise

    async def run_expecting_error(
        self,
        input_data: Dict[str, Any],
        error_type: Type[Exception] = Exception,
    ) -> Exception:
        """Run the flow, asserting that it raises ``error_type``."""
        pass

    # -- Assertion helpers --------------------------------------------------

    def assert_completed(self) -> None:
        """Assert the last run succeeded (no error, result present)."""
        pass

    def assert_failed(self) -> None:
        """Assert the last run failed (error was captured)."""
        pass

    def assert_result_contains(self, key: str, value: Any = None) -> None:
        """Assert the result dict contains ``key``, optionally with ``value``."""
        pass

    def assert_result_equals(self, expected: Dict[str, Any]) -> None:
        """Assert the result dict equals ``expected`` exactly."""
        pass
