"""Structured, non-sensitive application telemetry for the Phase 1 API."""

import json
import logging
from datetime import datetime, timezone

from app.config import settings


logger = logging.getLogger("adversaryforge.api")


def configure_logging() -> logging.Logger:
    """Configure JSON logs without duplicating handlers during test imports."""

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    logger.propagate = False
    logger.setLevel(getattr(logging, settings.log_level.upper(), logging.INFO))
    return logger


def log_event(event: str, **fields: object) -> None:
    """Emit a compact JSON event suitable for later SIEM collection."""

    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "adversaryforge-api",
        "event": event,
        **fields,
    }
    logger.info(json.dumps(payload, sort_keys=True, default=str))
