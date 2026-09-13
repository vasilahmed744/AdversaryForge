"""LIN01 internal engineering catalogue; never publish this service to the host."""

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from fastapi import FastAPI, Request


logger = logging.getLogger("adversaryforge.lin01")


def log_event(event: str, **fields: object) -> None:
    """Emit safe structured telemetry for future SIEM ingestion."""

    logger.info(
        json.dumps(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "service": "ferrow-engineering-internal",
                "host": "LIN01",
                "event": event,
                **fields,
            },
            sort_keys=True,
            default=str,
        )
    )


if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
logger.propagate = False
logger.setLevel(getattr(logging, os.getenv("AF_LIN01_LOG_LEVEL", "info").upper(), logging.INFO))

app = FastAPI(
    title="Ferrow Engineering Internal Service",
    version="0.4.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

ASSET_PATH = Path("/srv/ferrow/documents/Project_Aurora_Prototype.pdf")


@app.middleware("http")
async def log_request(request: Request, call_next):
    """Log route metadata only; no request bodies, credentials, or asset contents."""

    started_at = perf_counter()
    response = await call_next(request)
    log_event(
        "request_completed",
        source=request.client.host if request.client else "unknown",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=round((perf_counter() - started_at) * 1000, 2),
    )
    return response


@app.get("/health")
def health() -> dict[str, str]:
    return {"service": "ferrow-engineering-internal", "host": "LIN01", "status": "ok"}


@app.get("/v1/catalogue")
def catalogue(request: Request) -> dict[str, object]:
    """Return synthetic catalogue metadata, not document content or an asset download."""

    source = request.client.host if request.client else "unknown"
    log_event(
        "engineering_catalogue_access",
        source=source,
        actor="network_service",
        resource="engineering_catalogue",
        result="success",
    )
    return {
        "system": "engineering-internal.ferrow.local",
        "classification": "internal",
        "projects": ["Project Aurora", "Atlas Robotics", "Helios Automation"],
        "documents": [
            {
                "title": "Project Aurora Prototype",
                "classification": "restricted",
                "asset_available": ASSET_PATH.is_file(),
                "download_available": False,
            }
        ],
    }
