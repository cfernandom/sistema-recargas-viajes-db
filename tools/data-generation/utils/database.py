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
    def insert_batch(table_name, records, connection=None, return_ids=True):
        """
        Insert multiple records into a table

        Args:
            table_name: Name of the table
            records: List of dictionaries with record data
            connection: Optional existing connection
            return_ids: Whether to return inserted IDs

        Returns:
            Number of inserted records or list of IDs if return_ids=True
        """
        if not records:
            return [] if return_ids else 0

        # Get field names from first record
        fields = list(records[0].keys())

        # Create placeholders for prepared statement
        placeholders = ', '.join(['%s'] * len(fields))
        field_names = ', '.join(fields)

        # Determine the ID column name
        id_column = f"{table_name.lower().rstrip('s')}_id"

        # Create INSERT query
        if return_ids:
            query = f"""
            INSERT INTO {table_name} ({field_names})
            VALUES ({placeholders})
            RETURNING {id_column}
            """
        else:
            query = f"""
            INSERT INTO {table_name} ({field_names})
            VALUES ({placeholders})
            """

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

        if connection:
            with DatabaseConnection.get_cursor(connection) as cursor:
                return execute_insert(cursor)
        else:
            with DatabaseConnection.get_connection() as conn:
                with DatabaseConnection.get_cursor(conn) as cursor:
                    result = execute_insert(cursor)
                    conn.commit()
                    return result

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