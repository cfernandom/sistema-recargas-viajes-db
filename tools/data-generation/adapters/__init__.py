"""
Database adapters for multi-database support

This module provides a unified interface for different database engines.
"""

from .base import DatabaseAdapter
from .registry import get_adapter, register_adapter, list_adapters

# Auto-register available adapters
def _register_adapters():
    """Automatically register all available database adapters"""

    # Register PostgreSQL adapter
    try:
        from .postgresql import PostgreSQLAdapter
        register_adapter('postgresql', PostgreSQLAdapter)
    except ImportError:
        pass  # PostgreSQL adapter not available

    # Register SQL Server adapter
    try:
        from .sqlserver import SQLServerAdapter
        register_adapter('sqlserver', SQLServerAdapter)
    except ImportError:
        pass  # SQL Server adapter not available

# Register adapters on module import
_register_adapters()

__all__ = ['DatabaseAdapter', 'get_adapter', 'register_adapter', 'list_adapters']
