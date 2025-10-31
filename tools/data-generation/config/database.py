import os
from pathlib import Path
from dotenv import load_dotenv

# Get the project root directory (2 levels up from this file)
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent.parent.parent
env_file = project_root / '.env'

# Load environment variables from the main project .env file
load_dotenv(dotenv_path=env_file)

# Database configuration
DB_CONFIG = {
    'host': os.getenv('POSTGRES_HOST', 'localhost'),
    'port': int(os.getenv('POSTGRES_LISTEN_PORT', 5555)),
    'database': os.getenv('POSTGRES_DB', 'viajes'),
    'user': os.getenv('POSTGRES_USER', 'postgres'),
    'password': os.getenv('POSTGRES_PASSWORD', '123')
}

# Connection string
CONNECTION_STRING = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"