"""
MCP (Model Context Protocol) integration for Water.

Provides MCPServer to expose Water flows as MCP-compatible tools,
and MCPClient to consume external MCP servers as Water tasks.
"""

import asyncio
import json
import logging
import sys
from typing import Any, Callable, Dict, List, Optional, Type

logger = logging.getLogger(__name__)

from pydantic import BaseModel

from water.core.flow import Flow
from water.core.task import Task, create_task


class MCPServer:
    """
    Exposes registered Water flows as MCP-compatible tools.

    Each flow becomes a tool whose name is the flow's id, description is
    the flow's description, and inputSchema is derived from the first
    task's input_schema via Pydantic's model_json_schema().

    Handles JSON-RPC 2.0 requests for the MCP protocol methods:
    initialize, ping, tools/list, tools/call.
    """

    def __init__(
        self,
        flows: List[Flow],
        name: str = "water",
        version: str = "1.0.0",
    ) -> None:
        self.flows = flows
        self.name = name
        self.version = version
        self._flow_map: Dict[str, Flow] = {f.id: f for f in flows}

    def get_tool_definitions(self) -> List[dict]:
        """Return MCP tool definitions for all registered flows."""
        pass

    def handle_request(self, request: dict) -> dict:
        """
        Process an incoming MCP JSON-RPC 2.0 request synchronously.

        For tools/call, the flow is executed using asyncio.
        """
        pass

    async def handle_request_async(self, request: dict) -> dict:
        """
        Process an incoming MCP JSON-RPC 2.0 request asynchronously.

        Preferred over handle_request when running inside an async context.
        """
        pass

    async def serve_stdio(self) -> None:
        """
        Serve MCP over stdin/stdout (standard MCP transport).

        Reads newline-delimited JSON-RPC messages from stdin
        and writes responses to stdout.
        """
        pass

    async def serve_sse(self, host: str = "0.0.0.0", port: int = 8080) -> None:
        """
        Serve MCP over HTTP Server-Sent Events.

        Starts an HTTP server that accepts POST requests with JSON-RPC
        payloads and streams responses as SSE events.
        """
        pass


class MCPClient:
    """
    Client for connecting to external MCP servers.

    Makes remote MCP tools available as Water tasks. Supports both
    URL-based and stdio subprocess transports. For testing, a
    mock transport can be injected via _tool_handlers.
    """

    def __init__(
        self,
        server_url: Optional[str] = None,
        command: Optional[List[str]] = None,
    ) -> None:
        self.server_url = server_url
        self.command = command
        # Internal store for mock / injected tool handlers.
        # Maps tool name -> callable(arguments) -> result dict
        self._tool_handlers: Dict[str, Callable] = {}
        # Cached tool definitions for mock mode
        self._tool_definitions: List[dict] = []

    def register_mock_tool(
        self,
        name: str,
        handler: Callable[[dict], dict],
        description: str = "",
        input_schema: Optional[dict] = None,
    ) -> None:
        """
        Register a mock tool handler for testing without a real server.

        Args:
            name: Tool name.
            handler: Callable that takes arguments dict and returns result dict.
            description: Tool description.
            input_schema: JSON Schema for the tool's input.
        """
        pass

    async def list_tools(self) -> List[dict]:
        """Discover available tools on the connected MCP server."""
        pass

    async def call_tool(self, name: str, arguments: dict) -> dict:
        """
        Call a tool on the connected MCP server.

        Args:
            name: The tool name.
            arguments: Arguments to pass to the tool.

        Returns:
            The tool's result as a dict.
        """
        if name in self._tool_handlers:
            handler = self._tool_handlers[name]
            result = handler(arguments)
            if asyncio.iscoroutine(result):
                result = await result
            return result

        if self.server_url:
            try:
                import aiohttp
                async with aiohttp.ClientSession() as session:
                    payload = {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "tools/call",
                        "params": {"name": name, "arguments": arguments},
                    }
                    async with session.post(
                        self.server_url, json=payload
                    ) as resp:
                        data = await resp.json()
                        if "error" in data:
                            raise RuntimeError(data["error"]["message"])
                        content = data.get("result", {}).get("content", [])
                        if content and content[0].get("type") == "text":
                            return json.loads(content[0]["text"])
                        return data.get("result", {})
            except ImportError:
                raise ImportError(
                    "aiohttp is required for URL-based MCP client. "
                    "Install it with: pip install aiohttp"
                )

        raise RuntimeError(f"No handler available for tool: {name}")

    def as_task(
        self,
        tool_name: str,
        input_schema: Type[BaseModel],
        output_schema: Type[BaseModel],
    ) -> Task:
        """
        Convert an MCP tool into a Water Task.

        Args:
            tool_name: Name of the MCP tool to wrap.
            input_schema: Pydantic model for task input.
            output_schema: Pydantic model for task output.

        Returns:
            A Task instance that calls the MCP tool when executed.
        """
        return create_mcp_task(
            tool_name=tool_name,
            mcp_client=self,
            input_schema=input_schema,
            output_schema=output_schema,
        )


def create_mcp_task(
    tool_name: str,
    mcp_client: MCPClient,
    input_schema: Type[BaseModel],
    output_schema: Type[BaseModel],
) -> Task:
    """
    Factory function to create a Water Task backed by an MCP tool call.

    Args:
        tool_name: Name of the MCP tool.
        mcp_client: MCPClient instance connected to the server.
        input_schema: Pydantic model for task input.
        output_schema: Pydantic model for task output.

    Returns:
        A Task that forwards execution to the MCP tool.
    """
    client = mcp_client

    async def execute(params: dict, context: Any) -> dict:
        input_data = params.get("input_data", {})
        return await client.call_tool(tool_name, input_data)

    return create_task(
        id=f"mcp_{tool_name}",
        description=f"MCP tool: {tool_name}",
        input_schema=input_schema,
        output_schema=output_schema,
        execute=execute,
    )
