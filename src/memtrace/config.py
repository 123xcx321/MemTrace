"""Application settings (loaded from environment variables / .env)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed settings; see .env.example for the full list of variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "local"
    log_level: str = "INFO"

    database_url: str = "postgresql+asyncpg://memtrace:memtrace@localhost:5432/memtrace"
    redis_url: str = "redis://localhost:6379/0"

    # OpenAI-compatible LLM endpoints (used from W3 onward)
    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model_extract: str = ""
    llm_model_judge: str = ""

    # Embedding endpoint (used from W2/W4 onward; model/dimension TBD in ADR)
    embedding_base_url: str = ""
    embedding_api_key: str = ""
    embedding_model: str = ""
    embedding_dim: int = 1024


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
