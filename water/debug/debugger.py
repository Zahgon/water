"""
Agentic Debugging & Time-Travel for Water flows.

Provides a programmatic debugger that wraps flow execution with step-by-step
control, breakpoints, state inspection, input modification, and time-travel
(rewind to any previous step and re-execute from that point).

The debugger works as middleware injected into the flow, intercepting
before_task / after_task hooks to pause execution and yield control back
to the caller.
"""

import asyncio
import copy
import logging
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)

from water.middleware.base import Middleware

__all__ = [
    "Breakpoint",
    "DebugStep",
    "FlowDebugger",
]


@dataclass
class Breakpoint:
    """A breakpoint that causes the debugger to pause execution.

    Attributes:
        task_id: If set, pause when execution reaches the task with this ID.
        condition: If set, pause only when this callable returns True for the
            current input data dict.  When both ``task_id`` and ``condition``
            are set, both must match for the breakpoint to trigger.
    """

    task_id: Optional[str] = None
    condition: Optional[Callable[[dict], bool]] = None

    def matches(self, task_id: str, data: dict) -> bool:
        """Return True if this breakpoint should trigger."""
        pass


@dataclass
class DebugStep:
    """Snapshot of execution state at a single task boundary.

    Yielded by :meth:`FlowDebugger.step_through` before each task executes.
    The caller can inspect ``input_data`` and optionally call
    :meth:`modify_input` to change the data before the task runs.

    Attributes:
        step_number: 1-based ordinal within the debug session.
        task_id: The ID of the task about to execute.
        input_data: The data dict the task will receive.
        output_data: Populated after the task completes (None while pending).
        status: One of ``"pending"``, ``"completed"``, or ``"error"``.
        error: Error message if the task raised an exception.
    """

    step_number: int
    task_id: str
    input_data: Dict[str, Any]
    output_data: Optional[Dict[str, Any]] = None
    status: str = "pending"  # pending / completed / error
    error: Optional[str] = None

    # -- internal plumbing (not part of public snapshot) --
    _modified_input: Optional[Dict[str, Any]] = field(
        default=None, repr=False, compare=False
    )

    def modify_input(self, new_data: Dict[str, Any]) -> None:
        """Replace the input data that will be passed to the task."""
        pass


class _DebugMiddleware(Middleware):
    """Internal middleware that pauses execution at each task for the debugger."""

    def __init__(self, debugger: "FlowDebugger") -> None:
        super().__init__(order=-1000)  # run first
        self._debugger = debugger

    async def before_task(self, task_id: str, data: dict, context: Any) -> dict:
        """Signal the debugger that a task is about to run, then wait."""
        pass

    async def after_task(
        self, task_id: str, data: dict, result: dict, context: Any
    ) -> dict:
        """Record the task output in the current debug step."""
        pass


class FlowDebugger:
    """Step-through debugger for Water flows with breakpoint and time-travel support.

    Usage::

        debugger = FlowDebugger(flow, breakpoints=[Breakpoint(task_id="analyse")])
        async for step in debugger.step_through({"query": "hello"}):
            print(step.task_id, step.input_data)
            if step.task_id == "analyse":
                step.modify_input({"query": "override"})

    Parameters
    ----------
    flow:
        A **registered** ``Flow`` instance.
    breakpoints:
        Optional list of :class:`Breakpoint` instances.  When no breakpoints
        are provided the debugger pauses at *every* task (full step-through
        mode).
    """

    def __init__(self, flow: Any, breakpoints: Optional[List[Breakpoint]] = None):
        self._flow = flow
        self._breakpoints: List[Breakpoint] = breakpoints or []
        self._history: List[DebugStep] = []
        self._step_counter: int = 0

        # Synchronisation primitives for pause/resume between the flow
        # execution task and the caller iterating via step_through.
        self._step_ready = asyncio.Event()  # middleware sets when step ready
        self._step_consumed = asyncio.Event()  # caller sets after inspecting
        self._current_step: Optional[DebugStep] = None
        self._flow_done = asyncio.Event()
        self._flow_error: Optional[Exception] = None
        self._flow_result: Optional[Dict[str, Any]] = None

        # Inject debug middleware
        self._middleware = _DebugMiddleware(self)
        self._flow.middleware.append(self._middleware)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def step_through(self, input_data: Dict[str, Any]) -> AsyncIterator[DebugStep]:
        """Run the flow, yielding a :class:`DebugStep` before each task.

        The caller can inspect each step and optionally call
        ``step.modify_input(...)`` before continuing iteration. Iteration
        drives execution forward.
        """
        pass

    def get_history(self) -> List[DebugStep]:
        """Return all recorded debug steps (completed or not)."""
        return list(self._history)

    def rewind(self, step_number: int) -> DebugStep:
        """Return a deep copy of the debug step at the given step number.

        This snapshot contains the ``input_data`` that was passed to the task
        at that step, enabling the caller to re-execute the flow from that
        point using :class:`~water.core.replay.ReplayEngine`.

        Raises:
            ValueError: If the step number is out of range.
        """
        pass

    # ------------------------------------------------------------------
    # Internal helpers (called by _DebugMiddleware)
    # ------------------------------------------------------------------

    async def _on_before_task(self, task_id: str, data: dict) -> dict:
        """Called by the debug middleware before each task."""
        pass

    def _on_after_task(self, task_id: str, result: dict) -> None:
        """Called by the debug middleware after each task."""
        pass

    def _should_pause(self, task_id: str, data: dict) -> bool:
        """Determine whether execution should pause at this task."""
        pass

    async def _run_flow(self, input_data: Dict[str, Any]) -> None:
        """Execute the flow in the background."""
        pass
