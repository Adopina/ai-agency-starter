from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env."""

    SUPABASE_URL: str = ""
    SUPABASE_JWT_SECRET: str = ""
    DATABASE_URL: str = ""
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    ENVIRONMENT: str = "development"
    ALLOW_DEV_AUTH_BYPASS: bool = False
    DEV_AUTH_TOKEN: str = ""
    DEV_AUTH_ORG_ID: str = ""
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]
    LANGFUSE_PUBLIC_KEY: str = ""
    LANGFUSE_SECRET_KEY: str = ""
    LANGFUSE_HOST: str = "https://cloud.langfuse.com"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def has_configured_database(self) -> bool:
        """Return True when DATABASE_URL points to a non-placeholder database."""
        url = self.DATABASE_URL.strip()
        return bool(url) and "your-project-id" not in url


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()


settings = get_settings()
