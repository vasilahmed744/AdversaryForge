"""Runtime configuration for the Phase 1 API."""

from dataclasses import dataclass, field
import os
from urllib.parse import quote_plus


def build_database_url() -> str:
    """Use an explicit URL override or derive one from local service settings."""

    configured_url = os.getenv("AF_DATABASE_URL")
    if configured_url:
        return configured_url

    username = quote_plus(os.getenv("AF_POSTGRES_USER", "af_app"))
    password = quote_plus(os.getenv("AF_POSTGRES_PASSWORD", "af_dev_only_change_me"))
    hostname = os.getenv("AF_DATABASE_HOST", "db")
    port = os.getenv("AF_DATABASE_PORT", "5432")
    database = quote_plus(os.getenv("AF_POSTGRES_DB", "adversaryforge"))
    return f"postgresql+psycopg://{username}:{password}@{hostname}:{port}/{database}"


def environment_flag(name: str, default: bool = False) -> bool:
    """Interpret a conventional environment boolean without accepting ambiguity."""

    value = os.getenv(name, str(default)).strip().lower()
    return value in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Settings read from the environment without committing live secrets."""

    database_url: str = field(default_factory=build_database_url)
    log_level: str = os.getenv("AF_API_LOG_LEVEL", "info")
    seed_password: str = os.getenv("AF_SEED_PASSWORD", "")
    session_ttl_minutes: int = int(os.getenv("AF_SESSION_TTL_MINUTES", "480"))
    cookie_secure: bool = field(default_factory=lambda: environment_flag("AF_COOKIE_SECURE"))
    reset_seed_passwords: bool = field(
        default_factory=lambda: environment_flag("AF_RESET_SEED_PASSWORDS")
    )


settings = Settings()
