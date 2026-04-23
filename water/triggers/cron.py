"""Cron trigger for schedule-based flow execution."""

import asyncio
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Callable

from water.triggers.base import Trigger, TriggerEvent


class CronTrigger(Trigger):
    """Trigger that fires on a cron-like schedule.

    Supports standard five-field cron expressions:
    ``minute hour day month weekday``

    Each field may be ``*`` (any), a single integer, or a comma-separated
    list of integers.

    Args:
        flow_name: The ID of the flow to execute.
        schedule: Cron expression string (default ``"* * * * *"`` = every minute).
        input_data: Static input data to pass to the flow on each invocation.
        transform: Optional callable to transform the input data.
        timezone: Optional timezone label (informational; matching uses UTC).

    Example::

        trigger = CronTrigger(
            flow_name="daily-report",
            schedule="0 9 * * 1-5",   # 9 AM weekdays
            input_data={"report_type": "daily"},
        )
    """

    def __init__(
        self,
        flow_name: str,
        schedule: str = "* * * * *",
        input_data: Optional[Dict[str, Any]] = None,
        transform: Optional[Callable] = None,
        timezone: Optional[str] = None,
    ) -> None:
        super().__init__(flow_name, transform)
        self.schedule = schedule
        self.input_data = input_data or {}
        self.timezone = timezone
        self._task: Optional[asyncio.Task] = None
        self._fired_events: List[TriggerEvent] = []

    @staticmethod
    def _parse_field(field: str, min_val: int, max_val: int) -> List[int]:
        """Parse a single cron field into a list of matching integer values.

        Supports:
        - ``*`` (all values in range)
        - single integer (``5``)
        - comma-separated list (``1,3,5``)
        - range with dash (``1-5``)
        - step with slash (``*/5``, ``1-10/2``)

        Args:
            field: The cron field string.
            min_val: Minimum value for the field.
            max_val: Maximum value for the field.

        Returns:
            Sorted list of integers that match.
        """
        pass

    def parse_schedule(self) -> Dict[str, List[int]]:
        """Parse the full cron expression into per-field match lists.

        Returns:
            Dictionary with keys ``minute``, ``hour``, ``day``, ``month``,
            ``weekday``, each mapping to a list of matching integers.

        Raises:
            ValueError: If the schedule does not contain exactly five fields.
        """
        pass

    def should_run(self, now: Optional[datetime] = None) -> bool:
        """Check whether the trigger should fire at the given time.

        Args:
            now: The datetime to check against (defaults to ``datetime.now(timezone.utc)``).

        Returns:
            ``True`` if all cron fields match the given time.
        """
        pass

    async def _run_loop(self, callback: Optional[Callable] = None) -> None:
        """Internal loop that checks the schedule every 30 seconds."""
        pass

    async def start(self, callback: Optional[Callable] = None) -> None:
        """Activate the cron trigger.

        Args:
            callback: Optional async callable invoked each time the trigger fires.
        """
        pass

    async def stop(self) -> None:
        """Deactivate the cron trigger and cancel the background task."""
        pass
