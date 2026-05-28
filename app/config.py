"""
Purpose:
    Central configuration for the banking AI system.

Flow:
    The app loads values from .env, validates them with Pydantic, and shares one
    Settings object with the rest of the codebase.

OOP note:
    Settings is a class because configuration has related fields and helper
    behavior. Encapsulation keeps environment parsing in one place instead of
    scattering os.getenv calls across the project.
"""

from functools import lru_cache
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings


# BASE_DIR points to the project root folder: enterprise-banking-ai/
# Path(__file__) is the current file path. parents[1] moves up from app/config.py
# to the project folder.
BASE_DIR = Path(__file__).resolve().parents[1]

# Load environment variables from .env before Settings reads them.
load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    """Validated application settings loaded from environment variables."""

    # Field(..., alias="ENV_NAME") tells Pydantic which environment variable to
    # read for each setting.
    app_name: str = "Enterprise Banking AI Advisory System"
    app_env: str = Field(default="local", alias="APP_ENV")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    openai_base_url: str = Field(default="https://api.openai.com/v1", alias="OPENAI_BASE_URL")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    embedding_model: str = Field(default="all-MiniLM-L6-v2", alias="EMBEDDING_MODEL")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    session_timeout_minutes: int = Field(default=30, alias="SESSION_TIMEOUT_MINUTES")

    data_dir: Path = BASE_DIR / "data" / "banking_policies"
    logs_dir: Path = BASE_DIR / "logs"
    vector_index_path: Path = BASE_DIR / "data" / "faiss.index"
    vector_metadata_path: Path = BASE_DIR / "data" / "faiss_metadata.json"
    feedback_path: Path = BASE_DIR / "data" / "feedback.json"

    class Config:
        # Pydantic also knows to read .env. load_dotenv above keeps behavior
        # explicit for beginners.
        env_file = ".env"

        # extra="ignore" means unknown .env variables will not crash the app.
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings object so every module reads the same config."""

    # lru_cache means this function creates Settings once and reuses it. Without
    # caching, every module could repeatedly parse .env.
    settings = Settings()

    # Create folders if missing so logs/data writes do not fail.
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.feedback_path.parent.mkdir(parents=True, exist_ok=True)
    return settings
