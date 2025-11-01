"""
PostgreSQL database configuration

Loads configuration from environment variables in the main project .env file.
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

# Load environment variables from the main project .env file
load_dotenv(dotenv_path=env_file)

# PostgreSQL configuration
DB_CONFIG = {
    'host': os.getenv('POSTGRES_HOST', 'localhost'),
    'port': int(os.getenv('POSTGRES_LISTEN_PORT', 5555)),
    'database': os.getenv('POSTGRES_DB', 'viajes'),
    'user': os.getenv('POSTGRES_USER', 'postgres'),
    'password': os.getenv('POSTGRES_PASSWORD', '123')
}

# Connection string (for reference)
CONNECTION_STRING = (
    f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)
