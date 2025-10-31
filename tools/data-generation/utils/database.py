import psycopg2
import psycopg2.extras
from contextlib import contextmanager
from config.database import DB_CONFIG


class DatabaseConnection:
    """Database connection utilities"""

    @staticmethod
    @contextmanager
    def get_connection():
        """Get database connection with context manager"""
        conn = None
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            yield conn
        except psycopg2.Error as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()

    @staticmethod
    @contextmanager
    def get_cursor(connection=None):
        """Get database cursor with context manager"""
        if connection:
            cursor = connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            try:
                yield cursor
            finally:
                cursor.close()
        else:
            with DatabaseConnection.get_connection() as conn:
                cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
                try:
                    yield cursor
                finally:
                    cursor.close()

    @staticmethod
    def test_connection():
        """Test database connection"""
        try:
            with DatabaseConnection.get_connection() as conn:
                with DatabaseConnection.get_cursor(conn) as cursor:
                    cursor.execute("SELECT version();")
                    result = cursor.fetchone()
                    return True, f"Connected to: {result['version']}"
        except Exception as e:
            return False, str(e)

    @staticmethod
    def insert_batch(table_name, records, connection=None):
        """
        Insert multiple records into a table

        Args:
            table_name: Name of the table
            records: List of dictionaries with record data
            connection: Optional existing connection

        Returns:
            List of inserted record IDs
        """
        if not records:
            return []

        # Get field names from first record
        fields = list(records[0].keys())

        # Create placeholders for prepared statement
        placeholders = ', '.join(['%s'] * len(fields))
        field_names = ', '.join(fields)

        # Create INSERT query
        query = f"""
        INSERT INTO {table_name} ({field_names})
        VALUES ({placeholders})
        RETURNING {table_name.lower().rstrip('s')}_id
        """

        # Prepare values
        values = [
            [record[field] for field in fields]
            for record in records
        ]

        if connection:
            with DatabaseConnection.get_cursor(connection) as cursor:
                cursor.executemany(query, values)
                return [row[0] for row in cursor.fetchall()]
        else:
            with DatabaseConnection.get_connection() as conn:
                with DatabaseConnection.get_cursor(conn) as cursor:
                    cursor.executemany(query, values)
                    conn.commit()
                    return [row[0] for row in cursor.fetchall()]

    @staticmethod
    def clear_table(table_name, connection=None):
        """Clear all data from a table"""
        query = f"DELETE FROM {table_name}"

        if connection:
            with DatabaseConnection.get_cursor(connection) as cursor:
                cursor.execute(query)
        else:
            with DatabaseConnection.get_connection() as conn:
                with DatabaseConnection.get_cursor(conn) as cursor:
                    cursor.execute(query)
                    conn.commit()

    @staticmethod
    def count_records(table_name, connection=None):
        """Count records in a table"""
        query = f"SELECT COUNT(*) as count FROM {table_name}"

        if connection:
            with DatabaseConnection.get_cursor(connection) as cursor:
                cursor.execute(query)
                return cursor.fetchone()['count']
        else:
            with DatabaseConnection.get_connection() as conn:
                with DatabaseConnection.get_cursor(conn) as cursor:
                    cursor.execute(query)
                    return cursor.fetchone()['count']