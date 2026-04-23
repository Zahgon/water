import inspect
import asyncio
import logging
from enum import Enum
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone

from water.core.types import (
    ExecutionGraph,
    ExecutionNode,
    InputData,
    OutputData,
    SequentialNode,
    ParallelNode,
    BranchNode,
    LoopNode
)
from water.core.context import ExecutionContext

logger = logging.getLogger(__name__)

__all__ = [
    "NodeType",
    "FlowPausedError",
    "FlowStoppedError",
    "ExecutionEngine",
]

class NodeType(Enum):
    """Enumeration of supported execution node types."""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    BRANCH = "branch"
    LOOP = "loop"
    MAP = "map"
    DAG = "dag"
    TRY_CATCH = "try_catch"
    AGENTIC_LOOP = "agentic_loop"


class FlowPausedError(Exception):
    """Raised when a flow execution is paused."""
    pass


class FlowStoppedError(Exception):
    """Raised when a flow execution is stopped."""
    pass


class ExecutionEngine:
    """
    Core execution engine for Water flows.

    Orchestrates the execution of different node types including sequential tasks,
    parallel execution, conditional branching, and loops. Supports pause/stop/resume
    via an optional storage backend.
    """

    # Lock to prevent race conditions when checking and modifying flow state
    # during pause/stop operations.
    _flow_state_lock = asyncio.Lock()

    @staticmethod
    async def run(
        execution_graph: ExecutionGraph,
        input_data: InputData,
        flow_id: str,
        flow_metadata: Dict[str, Any] = None,
        storage: Optional[Any] = None,
        resume_from: Optional[Dict[str, Any]] = None,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        checkpoint: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        services: Optional[Dict[str, Any]] = None,
        max_concurrency: int = 10,
    ) -> OutputData:
        """
        Execute a complete flow execution graph.

        Args:
            execution_graph: List of execution nodes to process
            input_data: Initial input data
            flow_id: Unique identifier for the flow execution
            flow_metadata: Optional metadata for the flow
            storage: Optional storage backend for persistence and pause/resume
            resume_from: Optional dict with resume state (execution_id, node_index, data, context_state)
            dlq: Optional dead letter queue for capturing failed task executions

        Returns:
            Final output data after all nodes are executed

        Raises:
            FlowPausedError: If the flow was paused during execution
            FlowStoppedError: If the flow was stopped during execution
        """
        concurrency_semaphore = asyncio.Semaphore(max_concurrency)

        if resume_from:
            context = ExecutionContext(
                flow_id=flow_id,
                execution_id=resume_from["execution_id"],
                flow_metadata=flow_metadata or {},
                input_data=input_data,
            )
            # Restore context state
            ctx_state = resume_from.get("context_state", {})
            context._task_outputs = ctx_state.get("task_outputs", {})
            context._step_history = ctx_state.get("step_history", [])
            context.step_number = ctx_state.get("step_number", 0)

            data: OutputData = resume_from["data"]
            start_index = resume_from["node_index"]

            # Register injected services on resumed context
            if services:
                for name, service in services.items():
                    context.register_service(name, service)
        else:
            context = ExecutionContext(
                flow_id=flow_id,
                flow_metadata=flow_metadata or {},
                input_data=input_data
            )
            data = input_data
            start_index = 0

            # Register injected services on the context
            if services:
                for name, service in services.items():
                    context.register_service(name, service)

            # Try to recover from a checkpoint (crash recovery)
            if checkpoint is not None:
                saved = await checkpoint.load(flow_id, context.execution_id)
                if saved is not None:
                    start_index = saved["node_index"]
                    data = saved["data"]

        # Save initial session state if storage is provided
        if storage:
            from water.storage import FlowSession, FlowStatus
            session = await storage.get_session(context.execution_id)
            if not session:
                session = FlowSession(
                    flow_id=flow_id,
                    input_data=input_data,
                    execution_id=context.execution_id,
                    status=FlowStatus.RUNNING,
                )
            else:
                session.status = FlowStatus.RUNNING
            await storage.save_session(session)

        try:
            for node_index in range(start_index, len(execution_graph)):
                # Check for pause/stop signals before each node
                if storage:
                    async with ExecutionEngine._flow_state_lock:
                        session = await storage.get_session(context.execution_id)
                        if session and session.status == FlowStatus.PAUSED:
                            # Save current state for resume
                            session.current_node_index = node_index
                            session.current_data = data
                            session.context_state = {
                                "task_outputs": context._task_outputs,
                                "step_history": context._step_history,
                                "step_number": context.step_number,
                                "flow_version": context.flow_metadata.get("_flow_version"),
                            }
                            await storage.save_session(session)
                            raise FlowPausedError(
                                f"Flow {flow_id} paused at node {node_index} "
                                f"(execution: {context.execution_id})"
                            )
                        elif session and session.status == FlowStatus.STOPPED:
                            session.current_node_index = node_index
                            session.current_data = data
                            session.context_state = {
                                "task_outputs": context._task_outputs,
                                "step_history": context._step_history,
                                "step_number": context.step_number,
                                "flow_version": context.flow_metadata.get("_flow_version"),
                            }
                            await storage.save_session(session)
                            raise FlowStoppedError(
                                f"Flow {flow_id} stopped at node {node_index} "
                                f"(execution: {context.execution_id})"
                            )

                node = execution_graph[node_index]
                data = await ExecutionEngine._execute_node(
                    node, data, context, storage, node_index, hooks, event_emitter, telemetry, middleware, dlq,
                    concurrency_semaphore=concurrency_semaphore,
                )

                # Save checkpoint after each successful node
                if checkpoint is not None:
                    await checkpoint.save(
                        flow_id, context.execution_id, node_index + 1, data
                    )

            # Mark as completed
            if storage:
                session = await storage.get_session(context.execution_id)
                if session:
                    session.status = FlowStatus.COMPLETED
                    session.result = data
                    session.current_data = data
                    session.current_node_index = len(execution_graph)
                    await storage.save_session(session)

            # Clear checkpoint on successful completion
            if checkpoint is not None:
                try:
                    await checkpoint.clear(flow_id, context.execution_id)
                except Exception as clear_err:
                    logger.error(
                        f"Failed to clear checkpoint for flow {flow_id} "
                        f"(execution: {context.execution_id}): {clear_err}"
                    )

        except (FlowPausedError, FlowStoppedError):
            raise
        except Exception as e:
            if storage:
                session = await storage.get_session(context.execution_id)
                if session:
                    session.status = FlowStatus.FAILED
                    session.error = str(e)
                    await storage.save_session(session)
            raise

        return data

    @staticmethod
    async def _execute_node(
        node: ExecutionNode,
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        concurrency_semaphore: Optional[asyncio.Semaphore] = None,
    ) -> OutputData:
        """
        Route execution to the appropriate node type handler.
        """
        try:
            node_type = NodeType(node["type"])
        except ValueError:
            raise ValueError(f"ExecutionEngine: unknown node type {node['type']}")

        handlers = {
            NodeType.SEQUENTIAL: ExecutionEngine._execute_sequential,
            NodeType.PARALLEL: ExecutionEngine._execute_parallel,
            NodeType.BRANCH: ExecutionEngine._execute_branch,
            NodeType.LOOP: ExecutionEngine._execute_loop,
            NodeType.MAP: ExecutionEngine._execute_map,
            NodeType.DAG: ExecutionEngine._execute_dag,
            NodeType.TRY_CATCH: ExecutionEngine._execute_try_catch,
            NodeType.AGENTIC_LOOP: ExecutionEngine._execute_agentic_loop,
        }

        handler = handlers.get(node_type)
        if not handler:
            raise ValueError(f"ExecutionEngine: unhandled node type {node_type}")

        return await handler(node, data, context, storage, node_index, hooks, event_emitter, telemetry, middleware, dlq, concurrency_semaphore=concurrency_semaphore)

    @staticmethod
    async def _execute_task(
        task: Any,
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
    ) -> OutputData:
        """
        Execute a single task, handling both sync and async functions.
        Supports retry with backoff, per-task timeouts, hooks, events, storage recording, and telemetry.
        """
        pass

    @staticmethod
    async def _execute_sequential(
        node: SequentialNode,
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        concurrency_semaphore: Optional[asyncio.Semaphore] = None,
    ) -> OutputData:
        # Support conditional skip via 'when' key
        pass

    @staticmethod
    async def _execute_parallel(
        node: ParallelNode,
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        concurrency_semaphore: Optional[asyncio.Semaphore] = None,
    ) -> OutputData:
        pass

    @staticmethod
    async def _execute_branch(
        node: BranchNode,
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        concurrency_semaphore: Optional[asyncio.Semaphore] = None,
    ) -> OutputData:
        pass

    @staticmethod
    async def _execute_loop(
        node: LoopNode,
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        concurrency_semaphore: Optional[asyncio.Semaphore] = None,
    ) -> OutputData:
        pass

    @staticmethod
    async def _execute_map(
        node: Dict[str, Any],
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        concurrency_semaphore: Optional[asyncio.Semaphore] = None,
    ) -> OutputData:
        """
        Execute a task once per item in a list field, in parallel.

        The node must have 'task' and 'over' keys. 'over' is the key in
        the input data containing the list to iterate over.
        """
        pass

    @staticmethod
    async def _execute_dag(
        node: Dict[str, Any],
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        concurrency_semaphore: Optional[asyncio.Semaphore] = None,
    ) -> OutputData:
        """
        Execute tasks as a DAG with automatic parallelization.

        The node must have a 'tasks' key (list of tasks) and a 'dependencies'
        key (dict mapping task_id -> list of dependency task_ids).
        Tasks with no dependencies run first, in parallel. As dependencies
        complete, downstream tasks are unlocked and run.

        Each task receives the original input data merged with all upstream
        task outputs available via context.get_task_output(task_id).

        Returns a dict of {task_id: result} for all tasks in the DAG.
        """
        pass

    @staticmethod
    async def _execute_try_catch(
        node: Dict[str, Any],
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        concurrency_semaphore: Optional[asyncio.Semaphore] = None,
    ) -> OutputData:
        """
        Execute a try-catch-finally block.

        The node must have a 'tasks' key (list of tasks for the try block),
        and optionally 'catch_handler' and 'finally_handler' in the 'config' dict.

        - Executes all try tasks sequentially.
        - If any try task raises, the catch_handler is invoked (if provided)
          with the error info injected into data as '_error' and '_error_type'.
        - The finally_handler always runs regardless of success or failure.
        - Returns the try result on success, or the catch result on failure.
        """
        pass

    @staticmethod
    async def _execute_agentic_loop(
        node,
        data: InputData,
        context: ExecutionContext,
        storage: Optional[Any] = None,
        node_index: int = 0,
        hooks: Optional[Any] = None,
        event_emitter: Optional[Any] = None,
        telemetry: Optional[Any] = None,
        middleware: Optional[List[Any]] = None,
        dlq: Optional[Any] = None,
        concurrency_semaphore: Optional[asyncio.Semaphore] = None,
    ) -> OutputData:
        """Execute a model-controlled agentic loop (ReAct pattern).

        The LLM decides when to stop by either:
        1. Returning a response with no tool calls
        2. Calling the special __done__ tool
        """
        pass
