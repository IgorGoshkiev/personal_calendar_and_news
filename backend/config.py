import json
from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Настройки приложения. Загружаются из .env.
    Имена переменных чувствительны к регистру.
    """

    # ==================== APP ====================
    APP_NAME: str = "Personal Calendar & News"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = Field(default=False)

    # ==================== DATABASE ====================
    DATABASE_URL: str = Field(...)
    # Дублируются в .env для сервиса postgres в docker-compose.
    # Приложению не нужны, но пусть будут опциональны.
    POSTGRES_USER: str | None = None
    POSTGRES_PASSWORD: str | None = None
    POSTGRES_DB: str | None = None

    # ==================== CORS ====================
    CORS_ORIGINS: List[str] = Field(default_factory=list)

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v) -> List[str]:
        """Парсит CORS_ORIGINS из строки в список."""
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("[") and v.endswith("]"):
                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    pass
            if not v or v in ('""', "''"):
                return []
            if v == "*":
                return ["*"]
            return [url.strip().strip('"').strip("'") for url in v.split(",") if url.strip()]
        return v

    # ==================== NEWS ====================
    GNEWS_API_KEY: str = ""
    NEWS_PROVIDER: str = "auto"          # auto | gnews | rss | sample
    NEWS_CACHE_TTL_SECONDS: int = 900

    # ==================== PYDANTIC ====================
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",   # лишние переменные не роняют валидацию
        enable_decoding=False, # не парсить  значения как JSON
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()