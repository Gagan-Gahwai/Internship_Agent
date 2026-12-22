from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="INTERN_", extra="ignore"
    )

    # LLM
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "qwen2.5:1.5b-instruct"
    llm_temperature: float = 0.0

    # JSearch (RapidAPI)
    rapidapi_key: SecretStr = SecretStr("")
    request_timeout_seconds: float = 20.0
    max_pages: int = 3  # pages per search. Each page costs 1 API request
    # Cache
    cache_dir: Path = Path(".cache")
    cache_ttl_seconds: int = 6 * 60 * 60  # 6 hours
    monthly_request_limit: int = 190

    # Storage
    data_dir: Path = Path("data")

    # Logging
    log_level: str = "INFO"

    # LLM context
    llm_num_ctx: int = 4096
    max_description_chars: int = 3500
    extraction_cache_ttl_seconds: int = 7 * 24 * 60 * 60  # 7 days

    output_filename: str = "internships.xlsx"



@lru_cache
def get_settings() -> Settings:
    return Settings()