import logging
from typing import List, Dict, Any, Optional, Type
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

from water.core.flow import Flow
from water.observability.dashboard import FlowDashboard


class RunFlowRequest(BaseModel):
    """Request model for flow execution."""
    input_data: Dict[str, Any]

class RunFlowResponse(BaseModel):
    """Response model for flow execution results."""
    flow_id: str
    status: str
    result: Dict[str, Any]
    execution_time_ms: float
    timestamp: datetime

class TaskInfo(BaseModel):
    """Information about a task within a flow."""
    id: str
    description: str
    type: str  # "sequential", "parallel", "branch", "loop"
    input_schema: Optional[Dict[str, str]] = None
    output_schema: Optional[Dict[str, str]] = None

class FlowSummary(BaseModel):
    """Summary information about a flow."""
    id: str
    description: str
    tasks: List[TaskInfo]

class FlowDetail(BaseModel):
    """Detailed information about a flow."""
    id: str
    description: str
    metadata: Dict[str, Any]
    tasks: List[TaskInfo]

class FlowsListResponse(BaseModel):
    """Response model for listing flows."""
    flows: List[FlowSummary]

class FlowServer:
    """
    FastAPI server for hosting Water flows.

    Provides REST endpoints for discovering and executing flows.

    Example:
        flows = [flow1, flow2, flow3]
        app = FlowServer(flows=flows).get_app()

        if __name__ == "__main__":
            import uvicorn
            uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
    """

    def __init__(
        self,
        flows: List[Flow],
        storage: Optional[Any] = None,
        api_key: Optional[str] = None,
        allow_origins: Optional[List[str]] = None,
        allow_credentials: bool = False,
        allow_methods: Optional[List[str]] = None,
        allow_headers: Optional[List[str]] = None,
    ) -> None:
        """
        Initialize FlowServer with a list of flows.

        Args:
            flows: List of registered Flow instances
            storage: Optional storage backend for dashboard functionality
            api_key: Optional API key for authentication. When set, requests
                must include Authorization: Bearer <key> or X-API-Key: <key>.
            allow_origins: CORS allowed origins. Defaults to [] (no CORS).
            allow_credentials: CORS allow credentials. Defaults to False.
            allow_methods: CORS allowed methods. Defaults to ["GET", "POST"].
            allow_headers: CORS allowed headers. Defaults to [].

        Raises:
            ValueError: If flows contain duplicates or unregistered flows
        """
        self.flows: Dict[str, Flow] = {}
        for flow in flows:
            if flow.id in self.flows:
                raise ValueError(f"Duplicate flow ID: {flow.id}")
            if not flow._registered:
                raise ValueError(f"Flow {flow.id} must be registered before adding to server")
            self.flows[flow.id] = flow

        self.dashboard = FlowDashboard(storage) if storage else None
        self.api_key = api_key
        self.allow_origins = allow_origins if allow_origins is not None else []
        self.allow_credentials = allow_credentials
        self.allow_methods = allow_methods if allow_methods is not None else ["GET", "POST"]
        self.allow_headers = allow_headers if allow_headers is not None else []

    def _serialize_schema(self, schema_class: Type[BaseModel]) -> Optional[Dict[str, str]]:
        """
        Convert Pydantic model to a simple field:type mapping.

        Args:
            schema_class: Pydantic BaseModel class

        Returns:
            Dictionary mapping field names to simplified type strings, or None
        """
        pass

    def _extract_task_info(self, execution_nodes: List[Dict[str, Any]]) -> List[TaskInfo]:
        """
        Extract task information from execution nodes.

        Args:
            execution_nodes: List of execution node dictionaries

        Returns:
            List of TaskInfo objects
        """
        pass

    # Paths excluded from API key authentication
    _AUTH_EXCLUDED_PATHS = {"/health", "/docs", "/openapi.json", "/redoc"}

    def get_app(self) -> FastAPI:
        """
        Create and configure the FastAPI application.

        Returns:
            Configured FastAPI application instance
        """
        pass
