"""
SQL Server database configuration

Loads configuration from environment variables.
Note: Requires pymssql (recommended for Linux) or pyodbc to be installed.
      pip install pymssql
"""

import os
from pathlib import Path
from dotenv import load_dotenv


def _find_project_root() -> Path:
    """
    Find project root by searching for .env file in parent directories

    Returns:
        Path to project root directory
    """
    current = Path(__file__).resolve()

    # Search up to 10 levels for .env file
    for parent in [current] + list(current.parents)[:10]:
        env_file = parent / '.env'
        if env_file.exists():
            return parent

    # Fallback to fixed relative path if .env not found
    return current.parent.parent.parent.parent.parent


# Get the project root directory and load .env
project_root = _find_project_root()
env_file = project_root / '.env'

# Load environment variables
load_dotenv(dotenv_path=env_file)

# SQL Server configuration
DB_CONFIG = {
    'server': os.getenv('MSSQL_SERVER', 'localhost'),
    'port': int(os.getenv('MSSQL_PORT', 1433)),
    'database': os.getenv('MSSQL_DATABASE', 'viajes'),
    'user': os.getenv('MSSQL_USER', 'sa'),
    'password': os.getenv('MSSQL_PASSWORD', ''),
    'driver': os.getenv('MSSQL_DRIVER', 'ODBC Driver 17 for SQL Server'),
    'trusted_connection': os.getenv('MSSQL_TRUSTED_CONNECTION', 'no')
}

# Connection string (for reference)
if DB_CONFIG['trusted_connection'].lower() == 'yes':
    CONNECTION_STRING = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']},{DB_CONFIG['port']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"Trusted_Connection=yes;"
    )
else:
    CONNECTION_STRING = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']},{DB_CONFIG['port']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"UID={DB_CONFIG['user']};"
        f"PWD={DB_CONFIG['password']};"
    )
