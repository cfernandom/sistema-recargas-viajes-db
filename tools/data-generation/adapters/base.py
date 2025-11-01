"""
Base adapter class for database operations

This module defines the abstract interface that all database adapters must implement.
"""

from abc import ABC, abstractmethod
from contextlib import contextmanager
from typing import List, Dict, Any, Tuple, Optional


class DatabaseAdapter(ABC):
    """Abstract base class for database adapters"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the adapter with configuration

        Args:
            config: Database-specific configuration dictionary
        """
        self.config = config

    @abstractmethod
    @contextmanager
    def get_connection(self):
        """
        Get a database connection as a context manager

        Yields:
            Connection object specific to the database engine
        """
        pass

    @abstractmethod
    def test_connection(self) -> Tuple[bool, str]:
        """
        Test the database connection

        Returns:
            Tuple of (success: bool, message: str)
        """
        pass

    @abstractmethod
    def insert_batch(
        self,
        table_name: str,
        records: List[Dict[str, Any]],
        return_ids: bool = False
    ) -> Any:
        """
        Insert multiple records into a table

        Args:
            table_name: Name of the table
            records: List of dictionaries with record data
            return_ids: Whether to return the inserted record IDs

        Returns:
            List of IDs if return_ids=True, otherwise number of inserted records
        """
        pass

    @abstractmethod
    def clear_table(self, table_name: str) -> None:
        """
        Clear all data from a table

        Args:
            table_name: Name of the table to clear
        """
        pass

    @abstractmethod
    def count_records(self, table_name: str) -> int:
        """
        Count records in a table

        Args:
            table_name: Name of the table

        Returns:
            Number of records in the table
        """
        pass

    @abstractmethod
    def truncate_table(self, table_name: str, cascade: bool = False) -> None:
        """
        Truncate a table (faster than DELETE)

        Args:
            table_name: Name of the table
            cascade: Whether to cascade truncate to dependent tables
        """
        pass

    @abstractmethod
    def table_exists(self, table_name: str) -> bool:
        """
        Check if a table exists

        Args:
            table_name: Name of the table

        Returns:
            True if table exists, False otherwise
        """
        pass

    @abstractmethod
    def get_primary_key_column(self, table_name: str) -> Optional[str]:
        """
        Get the primary key column name for a table

        Args:
            table_name: Name of the table

        Returns:
            Name of the primary key column, or None if not found
        """
        pass

    def insert_single(
        self,
        table_name: str,
        record: Dict[str, Any],
        return_id: bool = False
    ) -> Any:
        """
        Insert a single record into a table

        Args:
            table_name: Name of the table
            record: Dictionary with record data
            return_id: Whether to return the inserted record ID

        Returns:
            ID if return_id=True, otherwise 1
        """
        result = self.insert_batch(table_name, [record], return_ids=return_id)
        if return_id:
            return result[0] if result else None
        return result

    def execute_raw(self, query: str, params: Optional[Tuple] = None) -> Any:
        """
        Execute a raw SQL query (optional implementation)

        Args:
            query: SQL query string
            params: Optional query parameters

        Returns:
            Query result
        """
        raise NotImplementedError("Raw query execution not implemented for this adapter")
