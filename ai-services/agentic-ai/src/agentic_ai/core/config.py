from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Intelligent Rewards AI - Rewards Agent"
    app_version: str = "0.1.0"
    environment: str = "local"

    host: str = "0.0.0.0"
    port: int = 8004
    log_level: str = "INFO"

    rag_service_url: str = "http://localhost:8003"
    openai_api_key: str
    llm_model: str = "gpt-4.1-mini"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="REWARDS_AGENT_",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
