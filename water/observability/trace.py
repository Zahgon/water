__all__ = [
    "TraceSpan",
    "Trace",
    "TraceStore",
    "TraceCollector",
]

"""
Trace Visualization & Debugging.

Captures per-node timing, I/O, and metadata during flow execution
for visual debugging and performance analysis.
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from water.core.types import SerializableMixin


def _parse_iso_utc(iso_str: str) -> datetime:
    """Parse an ISO 8601 string into a timezone-aware UTC datetime.

    Handles both naive strings (assumes UTC) and aware strings with +00:00.
    Works on Python 3.8+ (where fromisoformat cannot parse +00:00).
    """
    pass


@dataclass
class TraceSpan(SerializableMixin):
    """A single span in a trace, representing one task execution."""
    span_id: str
    task_id: str
    flow_id: str
    execution_id: str
    parent_span_id: Optional[str] = None
    status: str = "running"  # running, completed, failed, retried, skipped
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    duration_ms: Optional[float] = None
    retry_attempt: int = 1
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "span_id": self.span_id,
            "task_id": self.task_id,
            "flow_id": self.flow_id,
            "execution_id": self.execution_id,
            "parent_span_id": self.parent_span_id,
            "status": self.status,
            "input_data": self.input_data,
            "output_data": self.output_data,
            "error": self.error,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "duration_ms": self.duration_ms,
            "retry_attempt": self.retry_attempt,
            "metadata": self.metadata,
        }


@dataclass
class Trace(SerializableMixin):
    """A complete execution trace for a flow run."""
    trace_id: str
    flow_id: str
    execution_id: str
    status: str = "running"
    spans: List[TraceSpan] = field(default_factory=list)
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    duration_ms: Optional[float] = None
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "trace_id": self.trace_id,
            "flow_id": self.flow_id,
            "execution_id": self.execution_id,
            "status": self.status,
            "spans": [s.to_dict() for s in self.spans],
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "duration_ms": self.duration_ms,
            "input_data": self.input_data,
            "output_data": self.output_data,
            "error": self.error,
            "metadata": self.metadata,
        }


class TraceStore:
    """
    Persists traces for querying and visualization.

    Uses in-memory storage by default. For production, replace with
    a storage-backed implementation.
    """

    def __init__(self, max_traces: int = 1000):
        self._traces: Dict[str, Trace] = {}
        self.max_traces = max_traces

    def save(self, trace: Trace) -> None:
        """Save or update a trace."""
        self._traces[trace.trace_id] = trace
        # Evict oldest if over limit
        if len(self._traces) > self.max_traces:
            oldest_key = next(iter(self._traces))
            del self._traces[oldest_key]

    def get(self, trace_id: str) -> Optional[Trace]:
        """Get a trace by ID."""
        return self._traces.get(trace_id)

    def find_by_execution(self, execution_id: str) -> Optional[Trace]:
        """Find a trace by execution ID."""
        pass

    def find_by_flow(self, flow_id: str, limit: int = 50) -> List[Trace]:
        """Find traces by flow ID."""
        pass

    def list_traces(self, limit: int = 50, status: Optional[str] = None) -> List[Trace]:
        """List recent traces, optionally filtered by status."""
        pass

    def delete(self, trace_id: str) -> bool:
        """Delete a trace. Returns True if found."""
        pass

    def clear(self) -> None:
        """Clear all traces."""
        self._traces.clear()


class TraceCollector:
    """
    Middleware that hooks into flow execution to capture traces.

    Use as a middleware on a flow::

        collector = TraceCollector(store=trace_store)
        flow.use(collector)
    """

    def __init__(self, store: Optional[TraceStore] = None):
        self.store = store or TraceStore()
        self._active_traces: Dict[str, Trace] = {}

    async def before_task(self, task_id: str, data: dict, context: Any) -> dict:
        """Called before each task execution."""
        pass

    async def after_task(self, task_id: str, data: dict, result: dict, context: Any) -> dict:
        """Called after each task execution."""
        pass

    def complete_trace(self, execution_id: str, output: Any = None, error: str = None) -> None:
        """Mark a trace as completed or failed."""
        pass

    def get_store(self) -> TraceStore:
        """Return the underlying trace store."""
        pass
