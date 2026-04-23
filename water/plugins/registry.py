"""
Plugin registry for Water.

Discovers, loads, and manages plugins from Python entry points
and manual registration.
"""

import logging
from typing import Any, Dict, List, Optional, Type

from water.plugins.base import WaterPlugin, PluginType

logger = logging.getLogger(__name__)


class PluginRegistry:
    """
    Central registry for discovering and loading plugins.

    Plugins can be:
    1. Discovered from entry points (``water.plugins`` group)
    2. Registered manually via ``register()``

    Example::

        registry = PluginRegistry()
        registry.discover()  # scans entry points
        print(registry.list_plugins())
    """

    def __init__(self):
        self._plugins: Dict[str, WaterPlugin] = {}
        self._storage: Dict[str, Any] = {}
        self._providers: Dict[str, Any] = {}
        self._middleware: Dict[str, Any] = {}
        self._guardrails: Dict[str, Any] = {}
        self._integrations: Dict[str, Any] = {}

    def discover(self) -> List[WaterPlugin]:
        """
        Scan Python entry points for installed plugins.

        Looks for the ``water.plugins`` entry point group.
        Returns list of discovered and loaded plugins.
        """
        pass

    def register(self, plugin: WaterPlugin) -> None:
        """
        Register a plugin manually.

        Args:
            plugin: A WaterPlugin instance.

        Raises:
            ValueError: If a plugin with the same name is already registered.
        """
        if plugin.name in self._plugins:
            raise ValueError(f"Plugin already registered: {plugin.name}")

        plugin.on_load()
        plugin.register(self)
        self._plugins[plugin.name] = plugin
        logger.info(f"Registered plugin: {plugin.name} ({plugin.plugin_type.value})")

    def unregister(self, name: str) -> None:
        """Unregister and unload a plugin by name."""
        pass

    def get_plugin(self, name: str) -> Optional[WaterPlugin]:
        """Get a registered plugin by name."""
        pass

    def list_plugins(self, plugin_type: Optional[PluginType] = None) -> List[WaterPlugin]:
        """
        List all registered plugins, optionally filtered by type.

        Args:
            plugin_type: Filter by plugin type (storage, provider, etc.).

        Returns:
            List of registered WaterPlugin instances.
        """
        pass

    # --- Registration hooks for plugins ---

    def register_storage(self, name: str, backend: Any) -> None:
        """Register a storage backend (called by storage plugins)."""
        self._storage[name] = backend

    def register_provider(self, name: str, provider: Any) -> None:
        """Register an LLM provider (called by provider plugins)."""
        self._providers[name] = provider

    def register_middleware(self, name: str, middleware: Any) -> None:
        """Register a middleware (called by middleware plugins)."""
        self._middleware[name] = middleware

    def register_guardrail(self, name: str, guardrail: Any) -> None:
        """Register a guardrail (called by guardrail plugins)."""
        pass

    def register_integration(self, name: str, integration: Any) -> None:
        """Register an integration (called by integration plugins)."""
        pass

    def get_storage(self, name: str) -> Optional[Any]:
        """Get a registered storage backend."""
        pass

    def get_provider(self, name: str) -> Optional[Any]:
        """Get a registered LLM provider."""
        pass
