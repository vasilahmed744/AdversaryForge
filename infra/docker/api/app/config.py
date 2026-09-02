"""Runtime configuration for the Phase 1 API."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Settings read from the environment without committing live secrets."""

    database_url: str = os.getenv(
        "AF_DATABASE_URL",
        "postgresql+psycopg://af_app:af_dev_only_change_me@db:5432/adversaryforge",
    )
    log_level: str = os.getenv("AF_API_LOG_LEVEL", "info")


settings = Settings()
