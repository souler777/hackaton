from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All settings come from env / backend/.env. Names match docs/architecture.md."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "sqlite+aiosqlite:///./hackaton.db"
    AUTO_CREATE_TABLES: bool = True
    SEED_DEMO: bool = True
    SQL_ECHO: bool = False

    JWT_SECRET: str = "dev-only-secret-change-me-in-production-000"
    JWT_ACCESS_TTL_MINUTES: int = 60
    JWT_REFRESH_TTL_DAYS: int = 30

    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Magic link sign-in (passwordless registration and login)
    MAGIC_LINK_URL: str = "http://localhost:3000/auth/magic"  # frontend page that receives ?token=
    MAGIC_LINK_TTL_MINUTES: int = 15
    MAGIC_LINK_PER_HOUR: int = 5
    # Without SMTP the link is returned in the response as devLink (testing only).
    MAGIC_LINK_DEV_RETURN: bool = True
    SMTP_HOST: str = ""
    SMTP_PORT: int = 465
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""
    SMTP_SSL: bool = True  # True: implicit TLS (465); False: STARTTLS (587)

    AI_PROVIDER: Literal["mock", "infron"] = "mock"
    INFRON_API_KEY: str = ""
    INFRON_BASE_URL: str = "https://api.infron.ai/v1"
    INFRON_MODEL: str = "deepseek/deepseek-v4.1-flash-1017:free"
    INFRON_TIMEOUT_SECONDS: float = 40.0

    # Product rules (docs/domain.md, docs/integration.md)
    KEY_TTL_DAYS: int = 14
    KEY_AFK_DAYS: int = 5
    KEY_AFK_GRACE_DAYS: int = 1
    TASK_TTL_DAYS: int = 21
    TASK_EXPIRING_WARN_DAYS: int = 3
    TASK_SILENCE_HOURS: int = 72
    TASK_SILENCE_PENALTY_DAYS: int = 3
    TASK_FREEZE_EDIT_THRESHOLD: int = 8
    UPLOAD_MAX_BYTES: int = 2 * 1024 * 1024

    @field_validator("DATABASE_URL")
    @classmethod
    def _async_driver(cls, v: str) -> str:
        # Accept plain postgres URLs from hosting providers and switch to the async driver.
        if v.startswith("postgres://"):
            v = "postgresql://" + v[len("postgres://"):]
        if v.startswith("postgresql://"):
            v = "postgresql+asyncpg://" + v[len("postgresql://"):]
        return v

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
