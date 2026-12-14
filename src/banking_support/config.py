"""Application configuration."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

APP_NAME = "Banking Customer Support AI Agent"
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("BANKING_DATA_DIR", PROJECT_ROOT / "data"))
DB_PATH = Path(os.getenv("BANKING_DB_PATH", DATA_DIR / "banking_support.db"))


def ensure_data_directory() -> None:
    """Create the local data directory when it does not already exist."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
