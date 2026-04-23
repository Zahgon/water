"""
Execution Replay Engine for Water flows.

Allows replaying a flow execution from a given point, reusing cached task
outputs for steps before the replay point and re-executing from that point
onward.  Useful for debugging failures, iterating on individual tasks, and
overriding inputs without re-running an entire pipeline.
"""

import logging
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

__all__ = [
    "ReplayConfig",
    "ReplayResult",
    "ReplayEngine",
]

from water.core.types import SerializableMixin


@dataclass
class ReplayConfig(SerializableMixin):
    """Configuration that controls how a replay is performed."""

    from_task: Optional[str] = None
    from_step: Optional[int] = None
    override_inputs: Optional[Dict[str, Dict[str, Any]]] = None  # task_id -> input override
    skip_tasks: List[str] = field(default_factory=list)


@dataclass
class ReplayResult(SerializableMixin):
    """Outcome of a replay execution."""

    original_session_id: str
    replay_session_id: str
    replayed_from: str
    cached_steps: List[str]  # steps reused from original
    re_executed_steps: List[str]  # steps that were re-run
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    status: str = "completed"


class ReplayEngine:
    """Replays a flow execution from a given point using cached task outputs."""

    def __init__(self, storage=None):
        self.storage = storage
        self._task_outputs: Dict[str, Dict[str, Any]] = {}  # task_id -> output from original

    # ------------------------------------------------------------------
    # Session loading
    # ------------------------------------------------------------------

    def load_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Load a previous session's task outputs from storage (sync wrapper).

        Returns ``None`` when called inside an already-running event loop
        because blocking is not possible in that situation.
        """
        pass

    async def load_session_async(self, session_id: str) -> Dict[str, Dict[str, Any]]:
        """Load task outputs from a previous execution asynchronously."""
        pass

    # ------------------------------------------------------------------
    # Manual setup helpers
    # ------------------------------------------------------------------

    def set_task_outputs(self, outputs: Dict[str, Dict[str, Any]]) -> None:
        """Manually set task outputs for replay (useful for testing)."""
        pass

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _get_task_ids(flow) -> List[str]:
        """Extract ordered task IDs from a flow's execution graph."""
        pass

    # ------------------------------------------------------------------
    # Replay
    # ------------------------------------------------------------------

    async def replay(
        self,
        flow,
        session_id: str,
        config: Optional[ReplayConfig] = None,
    ) -> ReplayResult:
        """Replay a flow from a specific point.

        Parameters
        ----------
        flow:
            A *registered* ``Flow`` instance.
        session_id:
            The execution / session ID of the original run whose cached
            outputs should be reused.
        config:
            Optional :class:`ReplayConfig` controlling the replay behaviour.

        Returns
        -------
        ReplayResult
            A summary of the replay including which steps were cached vs
            re-executed and the final result (or error).
        """
        pass
