import os
from pathlib import Path
from dotenv import load_dotenv
# Resolve project root directory (sentinelflow/)
BASE_DIR = Path(__file__).resolve().parents[3]
ENV_PATH = BASE_DIR / ".env"
# Load environment variables from .env if present
load_dotenv(dotenv_path=ENV_PATH)
class Config:
    """Centralized application configuration loaded from environment variables."""
    APP_NAME = "SentinelFlow"
    VERSION = "0.1.0-alpha"
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = FLASK_ENV == "development"
    PORT = int(os.getenv("FLASK_PORT", 5000))
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-fallback-secret-key")
    DATABASE_PATH = str(BASE_DIR / os.getenv("DATABASE_PATH", "sentinelflow.db"))
