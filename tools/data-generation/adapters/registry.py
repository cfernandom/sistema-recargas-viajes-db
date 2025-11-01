"""
Adapter registry and factory

This module manages the registration and creation of database adapters.
"""

from typing import Dict, Type, Optional
from .base import DatabaseAdapter


class AdapterRegistry:
    """Registry for database adapters"""

    def __init__(self):
        self._adapters: Dict[str, Type[DatabaseAdapter]] = {}

    def register(self, name: str, adapter_class: Type[DatabaseAdapter]) -> None:
        """
        Register a database adapter

        Args:
            name: Name of the adapter (e.g., 'postgresql', 'sqlserver')
            adapter_class: Adapter class that inherits from DatabaseAdapter
        """
        if not issubclass(adapter_class, DatabaseAdapter):
            raise TypeError(f"{adapter_class} must inherit from DatabaseAdapter")

        self._adapters[name.lower()] = adapter_class

    def get(self, name: str, config: Optional[Dict] = None) -> DatabaseAdapter:
        """
        Get an adapter instance

        Args:
            name: Name of the adapter
            config: Optional configuration dictionary

        Returns:
            Instance of the requested adapter

        Raises:
            ValueError: If adapter is not registered
        """
        name_lower = name.lower()
        if name_lower not in self._adapters:
            available = ', '.join(self._adapters.keys())
            raise ValueError(
                f"Adapter '{name}' not found. Available adapters: {available}"
            )

        adapter_class = self._adapters[name_lower]

        # If no config provided, try to load from config module
        if config is None:
            config = self._load_config_for_adapter(name_lower)

        return adapter_class(config)

    def _load_config_for_adapter(self, name: str) -> Dict:
        """
        Load configuration for a specific adapter

        Args:
            name: Name of the adapter

        Returns:
            Configuration dictionary

        Raises:
            ValueError: If no configuration module exists for the adapter
            ImportError: If configuration dependencies are missing
        """
        try:
            if name == 'postgresql':
                from config.databases.postgresql import DB_CONFIG
                return DB_CONFIG
            elif name == 'sqlserver':
                from config.databases.sqlserver import DB_CONFIG
                return DB_CONFIG
            else:
                raise ValueError(
                    f"No configuration module found for adapter '{name}'. "
                    f"Create config/databases/{name}.py with DB_CONFIG."
                )
        except ImportError as e:
            raise ImportError(
                f"Failed to load configuration for '{name}'. "
                f"Error: {e}\n"
                f"Make sure the config module exists and all dependencies are installed "
                f"(e.g., python-dotenv)."
            ) from e

    def list(self) -> list:
        """
        List all registered adapters

        Returns:
            List of adapter names
        """
        return list(self._adapters.keys())

    def is_registered(self, name: str) -> bool:
        """
        Check if an adapter is registered

        Args:
            name: Name of the adapter

        Returns:
            True if registered, False otherwise
        """
        return name.lower() in self._adapters


# Global registry instance
_registry = AdapterRegistry()


# Public API
def register_adapter(name: str, adapter_class: Type[DatabaseAdapter]) -> None:
    """Register a database adapter"""
    _registry.register(name, adapter_class)


def get_adapter(name: str, config: Optional[Dict] = None) -> DatabaseAdapter:
    """Get an adapter instance"""
    return _registry.get(name, config)


def list_adapters() -> list:
    """List all registered adapters"""
    return _registry.list()


def is_adapter_registered(name: str) -> bool:
    """Check if an adapter is registered"""
    return _registry.is_registered(name)