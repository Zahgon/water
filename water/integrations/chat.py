"""
Chat integration module for Water flows.

Connects Water flows to messaging platforms (Slack, Discord, Telegram)
via a pluggable adapter pattern. Includes an InMemoryAdapter for testing.
"""

import asyncio
import logging
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from water.core.flow import Flow

logger = logging.getLogger(__name__)


@dataclass
class ChatMessage:
    """Represents an incoming chat message."""

    text: str
    channel: str
    user: str
    timestamp: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


class ChatAdapter(ABC):
    """Abstract base class for chat platform adapters."""

    @abstractmethod
    async def send_message(self, channel: str, text: str, **kwargs) -> None:
        """Send a message to a channel."""
        ...

    @abstractmethod
    async def start(self) -> None:
        """Start listening for messages."""
        ...

    @abstractmethod
    async def stop(self) -> None:
        """Stop the adapter."""
        ...


class InMemoryAdapter(ChatAdapter):
    """
    In-memory adapter for testing. Stores sent messages in a list
    and allows injecting messages to simulate incoming traffic.
    """

    def __init__(self) -> None:
        self.sent_messages: List[Dict[str, Any]] = []
        self._message_handler: Optional[Callable] = None
        self._running: bool = False

    async def send_message(self, channel: str, text: str, **kwargs) -> None:
        pass

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass

    def set_message_handler(self, handler: Callable) -> None:
        """Set the callback invoked when a message is injected."""
        pass

    async def inject_message(self, message: ChatMessage) -> Optional[str]:
        """Simulate an incoming message. Returns the handler's response."""
        pass


class ChatBot:
    """
    Main bot that connects Water flows to a chat adapter.

    Register flows as chat commands via ``register_flow``, add custom
    handlers with the ``@on_message`` decorator, then call ``start``.
    """

    def __init__(self, adapter: ChatAdapter, flows: Optional[Dict[str, Flow]] = None):
        self.adapter = adapter
        self.flows: Dict[str, Dict[str, Any]] = {}
        self._handlers: Dict[str, Callable] = {}

        if flows:
            for trigger, flow in flows.items():
                self.register_flow(trigger, flow)

        # Wire up the adapter so injected messages reach handle_message
        if hasattr(adapter, "set_message_handler"):
            adapter.set_message_handler(self.handle_message)

    def register_flow(self, trigger: str, flow: Flow, description: str = "") -> None:
        """Register a flow to be triggered by a command/keyword."""
        pass

    def on_message(self, pattern: str):
        """Decorator to register a custom message handler for a regex pattern."""
        pass

    async def handle_message(self, message: ChatMessage) -> Optional[str]:
        """
        Process an incoming message.

        1. Check for the built-in ``help`` command.
        2. Check registered flow triggers.
        3. Check custom pattern handlers.
        4. Reply with an unknown-command message if nothing matches.
        """
        pass

    async def _handle_help(self, message: ChatMessage) -> str:
        """Build and send a help response listing available commands."""
        pass

    async def _run_flow(
        self, trigger: str, entry: Dict[str, Any], message: ChatMessage
    ) -> Optional[str]:
        """Parse args from the message, run the flow, and send the result."""
        pass

    async def start(self) -> None:
        """Start listening for messages."""
        pass

    async def stop(self) -> None:
        """Stop the bot."""
        pass


class FlowNotification:
    """Sends flow lifecycle notifications to a chat channel."""

    def __init__(self, adapter: ChatAdapter, channel: str) -> None:
        self.adapter = adapter
        self.channel = channel

    async def notify_start(self, flow_id: str, execution_id: str) -> None:
        pass

    async def notify_complete(
        self, flow_id: str, execution_id: str, result: Any
    ) -> None:
        pass

    async def notify_error(
        self, flow_id: str, execution_id: str, error: Any
    ) -> None:
        pass


# ---------------------------------------------------------------------------
# Platform adapters (lazy imports)
# ---------------------------------------------------------------------------


class SlackAdapter(ChatAdapter):
    """
    Slack adapter using ``slack_sdk``.

    Sends messages via a webhook URL and receives them through socket mode.
    """

    def __init__(self, token: str, webhook_url: str = "", app_token: str = "") -> None:
        self.token = token
        self.webhook_url = webhook_url
        self.app_token = app_token
        self._client = None
        self._socket_client = None

    async def send_message(self, channel: str, text: str, **kwargs) -> None:
        pass

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass


class DiscordAdapter(ChatAdapter):
    """
    Discord adapter using ``discord.py``.
    """

    def __init__(self, token: str) -> None:
        self.token = token
        self._client = None

    async def send_message(self, channel: str, text: str, **kwargs) -> None:
        pass

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass


class TelegramAdapter(ChatAdapter):
    """
    Telegram adapter using ``python-telegram-bot``.
    """

    def __init__(self, token: str) -> None:
        self.token = token
        self._app = None

    async def send_message(self, channel: str, text: str, **kwargs) -> None:
        pass

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass
