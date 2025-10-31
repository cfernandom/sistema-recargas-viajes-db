import os
from dotenv import load_dotenv

# Load environment variables from the main project .env file
load_dotenv(dotenv_path="../../.env")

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