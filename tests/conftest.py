"""Test configuration for the self-contained Phase 1 API suite."""

import os
import secrets

# Standalone API tests use SQLite. The Compose workflow deliberately retains
# the component database settings so it validates the running PostgreSQL service.
if os.environ.get("AF_RUN_STACK_TESTS") != "true":
    os.environ.setdefault("AF_DATABASE_URL", "sqlite+pysqlite:///:memory:")
if not os.environ.get("AF_SEED_PASSWORD"):
    os.environ["AF_SEED_PASSWORD"] = secrets.token_urlsafe(24)
os.environ.setdefault("AF_COOKIE_SECURE", "false")
os.environ["AF_RESET_SEED_PASSWORDS"] = "true"
