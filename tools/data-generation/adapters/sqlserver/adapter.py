"""
SQL Server database adapter implementation using pymssql

Note: Requires pymssql to be installed: pip install pymssql
This is simpler than pyodbc on Linux as it doesn't require ODBC configuration.
"""

from contextlib import contextmanager
from typing import List, Dict, Any, Tuple, Optional
import re

from ..base import DatabaseAdapter


class SQLServerAdapter(DatabaseAdapter):
    """SQL Server implementation using pymssql (simpler for Linux)"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize SQL Server adapter with pymssql

        Args:
            config: Database configuration dictionary
        """
        super().__init__(config)

        # Try pymssql first (easier on Linux), fallback to pyodbc
        self.use_pymssql = False
        self.pymssql = None
        self.pyodbc = None

        try:
            import pymssql
            self.pymssql = pymssql
            self.use_pymssql = True
        except ImportError:
            try:
                import pyodbc
                self.pyodbc = pyodbc
                self.use_pymssql = False
            except ImportError:
                raise ImportError(
                    "Either pymssql or pyodbc is required for SQL Server adapter.\n"
                    "Install with: pip install pymssql (recommended for Linux)\n"
                    "or: pip install pyodbc"
                )

    @staticmethod
    def _quote_identifier(identifier: str) -> str:
        """
        Quote SQL Server identifier using square brackets

        Args:
            identifier: Column or table name

        Returns:
            Quoted identifier safe for SQL Server queries
        """
        # Remove any existing brackets and escape internal brackets
        clean_id = identifier.replace('[', '').replace(']', '')
        # SQL Server uses doubled brackets for escaping
        escaped = clean_id.replace(']', ']]')
        return f"[{escaped}]"

    @contextmanager
    def get_connection(self):
        """Get SQL Server connection with context manager"""
        conn = None
        try:
            if self.use_pymssql:
                # pymssql connection (simpler)
                conn = self.pymssql.connect(
                    server=self.config.get('server', 'localhost'),
                    port=self.config.get('port', 1433),
                    user=self.config.get('user', 'sa'),
                    password=self.config.get('password', ''),
                    database=self.config.get('database', 'master')
                )
            else:
                # pyodbc connection
                conn_str = self._get_connection_string()
                conn = self.pyodbc.connect(conn_str)

            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()

    def _get_connection_string(self) -> str:
        """Build ODBC connection string (for pyodbc)"""
        # Try to use FreeTDS driver if available
        driver = self.config.get('driver', 'FreeTDS')

        return (
            f"DRIVER={{{driver}}};"
            f"SERVER={self.config['server']},{self.config['port']};"
            f"DATABASE={self.config['database']};"
            f"UID={self.config['user']};"
            f"PWD={self.config['password']};"
            f"TDS_Version=7.4;"
        )

    def test_connection(self) -> Tuple[bool, str]:
        """Test SQL Server database connection"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT @@VERSION")
                result = cursor.fetchone()
                version = result[0] if result else "Unknown version"
                driver_info = "pymssql" if self.use_pymssql else "pyodbc"
                return True, f"Connected to SQL Server using {driver_info}: {version[:100]}..."
        except Exception as e:
            return False, str(e)

    def insert_batch(
        self,
        table_name: str,
        records: List[Dict[str, Any]],
        return_ids: bool = False
    ) -> Any:
        """Insert multiple records into a SQL Server table"""
        if not records:
            return [] if return_ids else 0

        # Get field names from first record
        fields = list(records[0].keys())
        field_names = ', '.join(self._quote_identifier(f) for f in fields)

        if self.use_pymssql:
            placeholders = ', '.join(['%s'] * len(fields))
        else:
            placeholders = ', '.join(['?'] * len(fields))

        # Determine the ID column name
        id_column = self.get_primary_key_column(table_name)
        if not id_column:
            id_column = f"{table_name.lower().rstrip('s')}_id"

        # Create INSERT query with OUTPUT for SQL Server using safe identifiers
        quoted_table = self._quote_identifier(table_name)
        quoted_id = self._quote_identifier(id_column)

        if return_ids:
            query = f"""
            INSERT INTO {quoted_table} ({field_names})
            OUTPUT INSERTED.{quoted_id}
            VALUES ({placeholders})
            """
        else:
            query = f"""
            INSERT INTO {quoted_table} ({field_names})
            VALUES ({placeholders})
            """

        # Prepare values
        values = [
            tuple(record[field] for field in fields)
            for record in records
        ]

        with self.get_connection() as conn:
            cursor = conn.cursor()

            if return_ids:
                inserted_ids = []
                for value_tuple in values:
                    cursor.execute(query, value_tuple)
                    result = cursor.fetchone()
                    if result:
                        inserted_ids.append(result[0])
                conn.commit()
                return inserted_ids
            else:
                cursor.executemany(query, values)
                conn.commit()
                return len(values)

    def clear_table(self, table_name: str) -> None:
        """Clear all data from a SQL Server table"""
        quoted_table = self._quote_identifier(table_name)
        query = f"DELETE FROM {quoted_table}"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            conn.commit()

    def count_records(self, table_name: str) -> int:
        """Count records in a SQL Server table"""
        quoted_table = self._quote_identifier(table_name)
        query = f"SELECT COUNT(*) FROM {quoted_table}"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            result = cursor.fetchone()
            return result[0]

    def truncate_table(self, table_name: str, cascade: bool = False) -> None:
        """Truncate a SQL Server table"""
        quoted_table = self._quote_identifier(table_name)
        query = f"TRUNCATE TABLE {quoted_table}"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            conn.commit()

    def table_exists(self, table_name: str) -> bool:
        """Check if a table exists in SQL Server"""
        query = """
        SELECT CASE WHEN EXISTS (
            SELECT * FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_NAME = ?
        ) THEN 1 ELSE 0 END
        """

        with self.get_connection() as conn:
            cursor = conn.cursor()
            if self.use_pymssql:
                cursor.execute(query.replace('?', '%s'), (table_name,))
            else:
                cursor.execute(query, (table_name,))
            result = cursor.fetchone()
            return bool(result[0])

    def get_primary_key_column(self, table_name: str) -> Optional[str]:
        """Get the primary key column name for a SQL Server table"""
        query = """
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
        WHERE OBJECTPROPERTY(OBJECT_ID(CONSTRAINT_SCHEMA + '.' + CONSTRAINT_NAME), 'IsPrimaryKey') = 1
        AND TABLE_NAME = ?
        """

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                if self.use_pymssql:
                    cursor.execute(query.replace('?', '%s'), (table_name,))
                else:
                    cursor.execute(query, (table_name,))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception:
            return None

    def execute_raw(self, query: str, params: Optional[Tuple] = None) -> Any:
        """Execute a raw SQL query in SQL Server"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params or ())

            # Try to fetch results first (for SELECT queries)
            try:
                results = cursor.fetchall()
                # Only commit if it's not a SELECT query or if we need to
                # (most SELECT queries don't need commit)
                if not query.strip().upper().startswith('SELECT'):
                    conn.commit()
                return results
            except Exception:
                # Query didn't return results (e.g., INSERT, UPDATE, DELETE)
                conn.commit()
                return None
