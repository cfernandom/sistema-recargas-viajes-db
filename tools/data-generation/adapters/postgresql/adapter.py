"""
PostgreSQL database adapter implementation
"""

import psycopg2
import psycopg2.extras
from psycopg2 import sql
from contextlib import contextmanager
from typing import List, Dict, Any, Tuple, Optional

from ..base import DatabaseAdapter


class PostgreSQLAdapter(DatabaseAdapter):
    """PostgreSQL implementation of DatabaseAdapter"""

    @staticmethod
    def _normalize_identifier(identifier: str) -> str:
        """
        Normalize identifier to lowercase for PostgreSQL

        PostgreSQL converts unquoted identifiers to lowercase, so we normalize
        all identifiers to lowercase before using them with sql.Identifier()
        to ensure consistency.

        Args:
            identifier: Table or column name

        Returns:
            Lowercase identifier
        """
        return identifier.lower()

    @contextmanager
    def get_connection(self):
        """Get PostgreSQL connection with context manager"""
        conn = None
        try:
            conn = psycopg2.connect(**self.config)
            yield conn
        except psycopg2.Error as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()

    @contextmanager
    def _get_cursor(self, connection=None):
        """Get database cursor with context manager"""
        if connection:
            cursor = connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            try:
                yield cursor
            finally:
                cursor.close()
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
                try:
                    yield cursor
                finally:
                    cursor.close()

    def test_connection(self) -> Tuple[bool, str]:
        """Test PostgreSQL database connection"""
        try:
            with self.get_connection() as conn:
                with self._get_cursor(conn) as cursor:
                    cursor.execute("SELECT version();")
                    result = cursor.fetchone()
                    return True, f"Connected to: {result['version']}"
        except Exception as e:
            return False, str(e)

    def insert_batch(
        self,
        table_name: str,
        records: List[Dict[str, Any]],
        return_ids: bool = False
    ) -> Any:
        """
        Insert multiple records into a PostgreSQL table

        Args:
            table_name: Name of the table
            records: List of dictionaries with record data
            return_ids: Whether to return inserted IDs

        Returns:
            List of IDs if return_ids=True, otherwise number of inserted records
        """
        if not records:
            return [] if return_ids else 0

        # Get field names from first record
        fields = list(records[0].keys())

        # Normalize table name to lowercase for PostgreSQL
        normalized_table = self._normalize_identifier(table_name)

        # Determine the ID column name
        id_column = self.get_primary_key_column(normalized_table)
        if not id_column:
            # Fallback to convention
            id_column = f"{normalized_table.rstrip('s')}_id"

        # Create INSERT query using safe identifiers
        if return_ids:
            query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING {}").format(
                sql.Identifier(normalized_table),
                sql.SQL(', ').join(sql.Identifier(f.lower()) for f in fields),
                sql.SQL(', ').join(sql.Placeholder() * len(fields)),
                sql.Identifier(id_column)
            )
        else:
            query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
                sql.Identifier(normalized_table),
                sql.SQL(', ').join(sql.Identifier(f.lower()) for f in fields),
                sql.SQL(', ').join(sql.Placeholder() * len(fields))
            )

        # Prepare values
        values = [
            tuple(record[field] for field in fields)
            for record in records
        ]

        inserted_ids = []

        def execute_insert(cursor):
            if return_ids:
                # Execute one by one to get all IDs
                for value_tuple in values:
                    cursor.execute(query, value_tuple)
                    result = cursor.fetchone()
                    if result:
                        inserted_ids.append(result[id_column])
                return inserted_ids
            else:
                # Use execute_batch for better performance
                psycopg2.extras.execute_batch(cursor, query, values)
                return len(values)

        with self.get_connection() as conn:
            with self._get_cursor(conn) as cursor:
                result = execute_insert(cursor)
                conn.commit()
                return result

    def clear_table(self, table_name: str) -> None:
        """Clear all data from a PostgreSQL table"""
        normalized_table = self._normalize_identifier(table_name)
        query = sql.SQL("DELETE FROM {}").format(sql.Identifier(normalized_table))

        with self.get_connection() as conn:
            with self._get_cursor(conn) as cursor:
                cursor.execute(query)
                conn.commit()

    def count_records(self, table_name: str) -> int:
        """Count records in a PostgreSQL table"""
        normalized_table = self._normalize_identifier(table_name)
        query = sql.SQL("SELECT COUNT(*) as count FROM {}").format(
            sql.Identifier(normalized_table)
        )

        with self.get_connection() as conn:
            with self._get_cursor(conn) as cursor:
                cursor.execute(query)
                return cursor.fetchone()['count']

    def truncate_table(self, table_name: str, cascade: bool = False) -> None:
        """
        Truncate a PostgreSQL table

        Args:
            table_name: Name of the table
            cascade: Whether to cascade truncate to dependent tables
        """
        normalized_table = self._normalize_identifier(table_name)

        if cascade:
            query = sql.SQL("TRUNCATE TABLE {} CASCADE").format(
                sql.Identifier(normalized_table)
            )
        else:
            query = sql.SQL("TRUNCATE TABLE {}").format(
                sql.Identifier(normalized_table)
            )

        with self.get_connection() as conn:
            with self._get_cursor(conn) as cursor:
                cursor.execute(query)
                conn.commit()

    def table_exists(self, table_name: str) -> bool:
        """
        Check if a table exists in PostgreSQL

        Args:
            table_name: Name of the table

        Returns:
            True if table exists, False otherwise
        """
        query = """
        SELECT EXISTS (
            SELECT FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_name = %s
        )
        """

        with self.get_connection() as conn:
            with self._get_cursor(conn) as cursor:
                cursor.execute(query, (table_name.lower(),))
                result = cursor.fetchone()
                return result['exists']

    def get_primary_key_column(self, table_name: str) -> Optional[str]:
        """
        Get the primary key column name for a PostgreSQL table

        Args:
            table_name: Name of the table

        Returns:
            Name of the primary key column, or None if not found
        """
        query = """
        SELECT a.attname
        FROM pg_index i
        JOIN pg_attribute a ON a.attrelid = i.indrelid
            AND a.attnum = ANY(i.indkey)
        WHERE i.indrelid = %s::regclass
        AND i.indisprimary
        """

        try:
            with self.get_connection() as conn:
                with self._get_cursor(conn) as cursor:
                    cursor.execute(query, (table_name,))
                    result = cursor.fetchone()
                    return result['attname'] if result else None
        except Exception:
            return None

    def execute_raw(self, query: str, params: Optional[Tuple] = None) -> Any:
        """
        Execute a raw SQL query in PostgreSQL

        Args:
            query: SQL query string
            params: Optional query parameters

        Returns:
            Query result
        """
        with self.get_connection() as conn:
            with self._get_cursor(conn) as cursor:
                cursor.execute(query, params)
                conn.commit()
                try:
                    return cursor.fetchall()
                except psycopg2.ProgrammingError:
                    # Query didn't return results (e.g., INSERT without RETURNING)
                    return None
