from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Intelligent Rewards AI - RAG Service"
    app_version: str = "0.1.0"
    environment: str = "local"

    host: str = "0.0.0.0"
    port: int = 8003

    log_level: str = "INFO"

    database_url: str
    
    openai_api_key: str
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536
    
    llm_model: str = "gpt-4.1-mini"
    llm_max_output_tokens: int = 1000
    
    similarity_threshold: float = Field(
        default=0.50,
        ge=0.0,
        le=1.0,
        description="Minimum cosine similarity score for RAG context retrieval",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="RAG_",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
