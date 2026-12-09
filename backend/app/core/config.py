"""Application configuration via environment variables and sensible local defaults."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed configuration for CAUSAL backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="CAUSAL_",
        extra="ignore",
    )

    app_name: str = "CAUSAL"
    version: str = "0.1.0"
    env: str = "development"
    host: str = "127.0.0.1"
    port: int = 8765

    db_url: str = Field(
        default_factory=lambda: f"sqlite+aiosqlite:///{(Path(__file__).resolve().parents[2] / 'causal.db').as_posix()}"
    )

    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    rate_limit_per_min: int = 600
    retention_days: int = 30
    max_events: int = 50000
    max_batch_size: int = 100
    ai_provider: str = "rule_based"

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
